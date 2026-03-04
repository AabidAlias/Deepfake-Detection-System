"""
Detection service – orchestrates the full deepfake analysis pipeline:
  1. Pre-process input (image or video frames)
  2. Run XceptionNet inference on each frame
  3. Generate Grad-CAM heatmap for the most suspicious frame
  4. Build response payload including explanations
"""

import logging
import os
import tempfile
from pathlib import Path
from typing import List

import cv2
import numpy as np
import torch

from app.config import settings
from app.schemas.detection import DetectionResponse, FrameResult
from app.services.model_service import get_model, get_device, run_inference
from app.utils.gradcam import GradCAM
from app.utils.image import preprocess_frame, numpy_to_base64, load_image_bgr
from app.utils.video import extract_frames
from app.utils.explanation import generate_explanation_items, generate_explanation_text

logger = logging.getLogger(__name__)


def _get_gradcam() -> GradCAM:
    """Build a GradCAM instance attached to the last conv layer of the model."""
    model = get_model()
    # Target: last separable conv (conv4) in XceptionNet's exit flow
    target_layer = model.conv4
    return GradCAM(model, target_layer)


async def analyse_image(file_bytes: bytes) -> DetectionResponse:
    """Full pipeline for a single image upload."""
    logger.info("Analysing image (%d bytes)", len(file_bytes))

    # Decode
    frame_bgr = load_image_bgr(file_bytes)

    # Preprocess
    tensor = preprocess_frame(frame_bgr).to(get_device())

    # Inference
    conf_fake, conf_real = run_inference(tensor)

    # Grad-CAM
    heatmap_b64 = _generate_heatmap_b64(tensor, frame_bgr)

    # Prediction
    prediction = "FAKE" if conf_fake >= settings.FAKE_THRESHOLD else "REAL"

    frame_results = [FrameResult(frame_index=0, confidence_fake=conf_fake, confidence_real=conf_real)]

    explanation_text = generate_explanation_text(conf_fake, prediction)
    explanation_items = generate_explanation_items(conf_fake, "image")

    return DetectionResponse(
        prediction=prediction,
        confidence=conf_fake,
        confidence_real=conf_real,
        media_type="image",
        frame_results=frame_results,
        heatmap_base64=heatmap_b64,
        explanation_text=explanation_text,
        explanation_items=explanation_items,
    )


async def analyse_video(file_bytes: bytes) -> DetectionResponse:
    """Full pipeline for a video upload."""
    logger.info("Analysing video (%d bytes)", len(file_bytes))

    # Write to temp file (OpenCV needs a real path)
    suffix = ".mp4"
    with tempfile.NamedTemporaryFile(
        suffix=suffix, dir=settings.TEMP_DIR, delete=False
    ) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        frames = extract_frames(tmp_path, n_frames=settings.VIDEO_FRAME_SAMPLE_COUNT)
    finally:
        os.unlink(tmp_path)

    if not frames:
        raise ValueError("No frames could be extracted from the video")

    frame_results: List[FrameResult] = []
    tensors: List[torch.Tensor] = []

    for i, frame_bgr in enumerate(frames):
        tensor = preprocess_frame(frame_bgr).to(get_device())
        tensors.append(tensor)
        conf_fake, conf_real = run_inference(tensor)
        frame_results.append(
            FrameResult(frame_index=i, confidence_fake=conf_fake, confidence_real=conf_real)
        )

    # Aggregate: mean fake confidence across frames
    fake_confidences = [fr.confidence_fake for fr in frame_results]
    avg_conf_fake = float(np.mean(fake_confidences))
    avg_conf_real = 1.0 - avg_conf_fake

    prediction = "FAKE" if avg_conf_fake >= settings.FAKE_THRESHOLD else "REAL"

    # Generate Grad-CAM on the frame with highest fake confidence
    most_suspicious_idx = int(np.argmax(fake_confidences))
    heatmap_b64 = _generate_heatmap_b64(tensors[most_suspicious_idx], frames[most_suspicious_idx])

    explanation_text = generate_explanation_text(avg_conf_fake, prediction)
    explanation_items = generate_explanation_items(avg_conf_fake, "video", fake_confidences)

    return DetectionResponse(
        prediction=prediction,
        confidence=avg_conf_fake,
        confidence_real=avg_conf_real,
        media_type="video",
        frame_results=frame_results,
        heatmap_base64=heatmap_b64,
        explanation_text=explanation_text,
        explanation_items=explanation_items,
    )


def _generate_heatmap_b64(
    tensor: torch.Tensor, original_frame_bgr: np.ndarray
) -> str:
    """Run Grad-CAM and return a base64-encoded overlay image."""
    try:
        gcam = _get_gradcam()
        h, w = original_frame_bgr.shape[:2]
        heatmap = gcam.generate(tensor, class_idx=1, size=(h, w))
        overlay = GradCAM.overlay(original_frame_bgr, heatmap)
        return numpy_to_base64(overlay)
    except Exception as exc:
        logger.warning("Grad-CAM generation failed: %s", exc)
        return ""
