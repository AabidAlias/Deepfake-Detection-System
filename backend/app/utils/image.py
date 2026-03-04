"""
Image pre-processing helpers for the XceptionNet model.
"""

import base64
import io
import logging
from typing import Tuple

import cv2
import numpy as np
import torch
from torchvision import transforms
from PIL import Image

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# XceptionNet expected input size
INPUT_SIZE = 299

# ImageNet-style normalisation (used in most pretrained deepfake detectors)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

# Pre-processing pipeline
TRANSFORM = transforms.Compose([
    transforms.Resize((INPUT_SIZE, INPUT_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
])


def preprocess_frame(frame_bgr: np.ndarray) -> torch.Tensor:
    """
    Convert an OpenCV BGR frame to a normalised model input tensor.

    Parameters
    ----------
    frame_bgr : np.ndarray
        uint8 BGR image from OpenCV.

    Returns
    -------
    torch.Tensor
        Shape (1, 3, 299, 299), float32, normalised.
    """
    # BGR → RGB → PIL
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    tensor = TRANSFORM(pil_img).unsqueeze(0)  # (1, 3, 299, 299)
    return tensor


def tensor_to_numpy(tensor: torch.Tensor) -> np.ndarray:
    """
    Reverse normalisation and convert tensor back to a uint8 BGR image
    (useful for Grad-CAM overlays).
    """
    # Undo normalisation
    mean = torch.tensor(IMAGENET_MEAN).view(3, 1, 1)
    std = torch.tensor(IMAGENET_STD).view(3, 1, 1)
    img = tensor.squeeze(0).cpu() * std + mean
    img = img.clamp(0, 1).permute(1, 2, 0).numpy()  # (H, W, 3), float [0,1]
    img_uint8 = (img * 255).astype(np.uint8)
    bgr = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2BGR)
    return bgr


def numpy_to_base64(image_bgr: np.ndarray, ext: str = ".png") -> str:
    """
    Encode an OpenCV BGR image as a base64 data URI string.

    Parameters
    ----------
    image_bgr : np.ndarray
        BGR uint8 image.
    ext : str
        Image extension ('.png' or '.jpg').

    Returns
    -------
    str
        data:image/png;base64,<data>
    """
    success, buffer = cv2.imencode(ext, image_bgr)
    if not success:
        raise RuntimeError("Failed to encode image to buffer")
    b64 = base64.b64encode(buffer.tobytes()).decode("utf-8")
    mime = "image/png" if ext == ".png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def load_image_bgr(file_bytes: bytes) -> np.ndarray:
    """Decode raw file bytes into a BGR numpy array."""
    arr = np.frombuffer(file_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode image bytes – unsupported format or corrupt file")
    return img
