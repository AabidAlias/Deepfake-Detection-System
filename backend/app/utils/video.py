"""
Video frame extraction utilities using OpenCV.
"""

import logging
from pathlib import Path
from typing import List

import cv2
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)


def extract_frames(video_path: str, n_frames: int = None) -> List[np.ndarray]:
    """
    Extract evenly-spaced frames from a video file.

    Parameters
    ----------
    video_path : str
        Path to the video file.
    n_frames : int, optional
        Number of frames to extract.  Defaults to
        settings.VIDEO_FRAME_SAMPLE_COUNT.

    Returns
    -------
    List[np.ndarray]
        List of BGR frames as uint8 numpy arrays.

    Raises
    ------
    ValueError
        If the video cannot be opened or has no readable frames.
    """
    if n_frames is None:
        n_frames = settings.VIDEO_FRAME_SAMPLE_COUNT

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames == 0:
        cap.release()
        raise ValueError("Video contains no frames")

    # Choose evenly-spaced frame indices
    indices = np.linspace(0, total_frames - 1, min(n_frames, total_frames), dtype=int)
    frames: List[np.ndarray] = []

    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
        ret, frame = cap.read()
        if ret and frame is not None:
            frames.append(frame)
        else:
            logger.warning("Could not read frame %d from %s", idx, video_path)

    cap.release()

    if not frames:
        raise ValueError("No frames could be extracted from the video")

    logger.info("Extracted %d frames from %s (total frames: %d)", len(frames), video_path, total_frames)
    return frames


def get_video_metadata(video_path: str) -> dict:
    """Return basic metadata dict for a video file."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {}
    meta = {
        "total_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        "duration_seconds": (
            int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / max(cap.get(cv2.CAP_PROP_FPS), 1)
        ),
    }
    cap.release()
    return meta
