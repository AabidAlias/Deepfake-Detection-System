"""
Model service: loads the XceptionNet model once and exposes inference helpers.

Inference is allowed only when trained weights are loaded successfully.
"""

import logging
from pathlib import Path
from typing import Optional

import torch
import torch.nn.functional as F

from app.config import settings
from app.models.xception import XceptionNet, build_model

logger = logging.getLogger(__name__)

_model: Optional[XceptionNet] = None
_device: Optional[torch.device] = None
_model_error: Optional[str] = None
_load_attempted: bool = False


class ModelNotReadyError(RuntimeError):
    """Raised when inference is requested before valid weights are loaded."""


def get_device() -> torch.device:
    """Select CUDA if available, else CPU."""
    global _device
    if _device is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info("Inference device: %s", _device)
    return _device


def _normalize_state_dict_keys(state_dict: dict) -> dict:
    """Remove common training prefixes from checkpoint keys."""
    normalized: dict = {}
    for key, value in state_dict.items():
        normalized[key.replace("module.", "", 1)] = value
    return normalized


def get_model() -> XceptionNet:
    """
    Return the cached model, loading from disk if necessary.
    """
    global _model, _model_error, _load_attempted
    if _model is not None:
        return _model
    if _load_attempted:
        raise ModelNotReadyError(_model_error or "Model weights could not be loaded.")

    _load_attempted = True
    device = get_device()
    model_path = Path(settings.MODEL_PATH)

    if not model_path.exists() or model_path.stat().st_size == 0:
        _model_error = (
            f"Model file is missing or empty at '{model_path}'. "
            "Add a trained .pth weights file and restart the backend."
        )
        logger.error(_model_error)
        raise ModelNotReadyError(_model_error)

    try:
        logger.info("Loading model weights from %s", model_path)
        model = build_model(num_classes=2)
        state = torch.load(model_path, map_location=device)

        if isinstance(state, dict) and "model_state_dict" in state:
            state = state["model_state_dict"]
        elif isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]

        if not isinstance(state, dict):
            raise ValueError("Unsupported checkpoint format. Expected a state_dict.")

        state = _normalize_state_dict_keys(state)
        model.load_state_dict(state, strict=True)
        model.to(device)
        model.eval()

        _model = model
        _model_error = None
        logger.info("Model weights loaded successfully")
        return _model
    except Exception as exc:
        _model_error = f"Failed to load model weights from '{model_path}': {exc}"
        logger.exception(_model_error)
        raise ModelNotReadyError(_model_error) from exc


def get_model_status() -> dict:
    """Return readiness metadata for health checks and diagnostics."""
    return {
        "ready": _model is not None,
        "device": str(get_device()),
        "model_path": str(Path(settings.MODEL_PATH)),
        "error": _model_error,
    }


def run_inference(input_tensor: torch.Tensor) -> tuple[float, float]:
    """
    Run a single forward pass through the model.

    Returns:
        (confidence_fake, confidence_real): both in [0, 1], summing to 1.
    """
    device = get_device()
    model = get_model()

    with torch.no_grad():
        input_tensor = input_tensor.to(device)
        logits = model(input_tensor)
        probs = F.softmax(logits, dim=1)
        confidence_real = probs[0, 0].item()
        confidence_fake = probs[0, 1].item()

    return confidence_fake, confidence_real
