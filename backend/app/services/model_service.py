"""
Model service – loads the XceptionNet model once and exposes inference helpers.

The model is loaded lazily on first call and cached as a module-level singleton.
"""

import logging
from pathlib import Path
from typing import Optional

import torch
import torch.nn.functional as F

from app.config import settings
from app.models.xception import XceptionNet, build_model

logger = logging.getLogger(__name__)

# Module-level singletons
_model: Optional[XceptionNet] = None
_device: Optional[torch.device] = None


def get_device() -> torch.device:
    """Select CUDA if available, else CPU."""
    global _device
    if _device is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info("Inference device: %s", _device)
    return _device


def get_model() -> XceptionNet:
    """
    Return the cached model, loading from disk if necessary.

    # ========================
    # 🔴 CHANGE THIS
    # ========================
    # Make sure settings.MODEL_PATH (or the MODEL_PATH env var) points to
    # your trained weights file, e.g. models/model.pth
    # TODO: Replace with your trained model path
    """
    global _model
    if _model is not None:
        return _model

    device = get_device()
    model_path = Path(settings.MODEL_PATH)

    model = build_model(num_classes=2)

    # Check file exists AND is not empty
    if model_path.exists() and model_path.stat().st_size > 0:
        try:
            logger.info("Loading model weights from %s", model_path)
            state = torch.load(model_path, map_location=device)

            # Handle both raw state_dict and checkpoint dicts
            if isinstance(state, dict) and "model_state_dict" in state:
                state = state["model_state_dict"]
            elif isinstance(state, dict) and "state_dict" in state:
                state = state["state_dict"]

            model.load_state_dict(state, strict=False)
            logger.info("✅ Model weights loaded successfully")

        except Exception as e:
            logger.warning(
                "⚠️  Could not load model weights from '%s': %s. "
                "Running with random weights — predictions will be meaningless!",
                model_path, e,
            )
    else:
        logger.warning(
            "⚠️  Model weights file NOT FOUND or empty at '%s'. "
            "Running with random weights — predictions will be meaningless! "
            "Place your trained model.pth in the models/ folder inside backend/.",
            model_path,
        )

    model.to(device)
    model.eval()
    _model = model
    return _model


def run_inference(input_tensor: torch.Tensor) -> tuple[float, float]:
    """
    Run a single forward pass through the model.

    Parameters
    ----------
    input_tensor : torch.Tensor
        Pre-processed tensor, shape (1, 3, 299, 299).

    Returns
    -------
    (confidence_fake, confidence_real)
        Both in [0, 1], summing to 1.
    """
    device = get_device()
    model = get_model()

    with torch.no_grad():
        input_tensor = input_tensor.to(device)
        logits = model(input_tensor)           # (1, 2)
        probs = F.softmax(logits, dim=1)       # (1, 2)
        confidence_real = probs[0, 0].item()
        confidence_fake = probs[0, 1].item()

    return confidence_fake, confidence_real