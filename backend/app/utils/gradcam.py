"""
Gradient-weighted Class Activation Mapping (Grad-CAM) implementation.

Generates a saliency heatmap showing which regions of the image most
influenced the model's prediction.

Reference: Selvaraju et al., "Grad-CAM: Visual Explanations from Deep
Networks via Gradient-based Localization", ICCV 2017.
"""

import logging
from typing import Optional

import cv2
import numpy as np
import torch
import torch.nn.functional as F

logger = logging.getLogger(__name__)


class GradCAM:
    """
    Grad-CAM for any CNN that exposes a `features()` + `logits()` method.

    Usage
    -----
    gcam = GradCAM(model, target_layer=model.conv4)
    heatmap = gcam.generate(input_tensor, class_idx=1)  # class 1 = FAKE
    overlay = gcam.overlay(original_image_bgr, heatmap)
    """

    def __init__(self, model: torch.nn.Module, target_layer: torch.nn.Module):
        self.model = model
        self.target_layer = target_layer

        self._gradients: Optional[torch.Tensor] = None
        self._activations: Optional[torch.Tensor] = None

        self._register_hooks()

    # ------------------------------------------------------------------
    # Hook registration
    # ------------------------------------------------------------------

    def _register_hooks(self) -> None:
        def forward_hook(module, input, output):
            self._activations = output.detach()

        def backward_hook(module, grad_in, grad_out):
            self._gradients = grad_out[0].detach()

        self.target_layer.register_forward_hook(forward_hook)
        self.target_layer.register_full_backward_hook(backward_hook)

    # ------------------------------------------------------------------
    # Heatmap generation
    # ------------------------------------------------------------------

    def generate(
        self,
        input_tensor: torch.Tensor,
        class_idx: int = 1,
        size: tuple[int, int] = (299, 299),
    ) -> np.ndarray:
        """
        Compute the Grad-CAM heatmap.

        Parameters
        ----------
        input_tensor : torch.Tensor
            Pre-processed input (1, 3, H, W) on the same device as model.
        class_idx : int
            Target class index (0 = real, 1 = fake).
        size : tuple[int, int]
            Output heatmap size (H, W) to match the original image.

        Returns
        -------
        np.ndarray
            Float32 heatmap in [0, 1], shape (H, W).
        """
        self.model.eval()
        input_tensor = input_tensor.requires_grad_(True)

        # Forward pass
        features = self.model.features(input_tensor)
        output = self.model.logits(features)

        # Zero grads and backward
        self.model.zero_grad()
        score = output[0, class_idx]
        score.backward()

        # Compute Grad-CAM
        gradients = self._gradients  # (1, C, H, W)
        activations = self._activations  # (1, C, H, W)

        if gradients is None or activations is None:
            logger.warning("Grad-CAM hooks did not fire; returning blank heatmap")
            return np.zeros(size, dtype=np.float32)

        weights = gradients.mean(dim=(2, 3), keepdim=True)  # (1, C, 1, 1)
        cam = (weights * activations).sum(dim=1, keepdim=True)  # (1, 1, H, W)
        cam = F.relu(cam)
        cam = cam.squeeze().cpu().numpy()  # (h, w)

        # Normalise to [0, 1]
        cam_min, cam_max = cam.min(), cam.max()
        if cam_max - cam_min > 1e-8:
            cam = (cam - cam_min) / (cam_max - cam_min)
        else:
            cam = np.zeros_like(cam)

        # Resize to match input image
        cam = cv2.resize(cam, (size[1], size[0]))
        return cam.astype(np.float32)

    # ------------------------------------------------------------------
    # Visualisation helpers
    # ------------------------------------------------------------------

    @staticmethod
    def overlay(
        image_bgr: np.ndarray,
        heatmap: np.ndarray,
        alpha: float = 0.4,
        colormap: int = cv2.COLORMAP_JET,
    ) -> np.ndarray:
        """
        Overlay a heatmap on a BGR image.

        Parameters
        ----------
        image_bgr : np.ndarray
            Original image in BGR format (H, W, 3), uint8.
        heatmap : np.ndarray
            Float32 heatmap in [0, 1], shape (H, W).
        alpha : float
            Blend factor for heatmap (0 = image only, 1 = heatmap only).
        colormap : int
            OpenCV colormap code.

        Returns
        -------
        np.ndarray
            Blended image, uint8 BGR (H, W, 3).
        """
        heatmap_uint8 = np.uint8(255 * heatmap)
        colored = cv2.applyColorMap(heatmap_uint8, colormap)

        # Resize colored map to match image if needed
        if colored.shape[:2] != image_bgr.shape[:2]:
            colored = cv2.resize(colored, (image_bgr.shape[1], image_bgr.shape[0]))

        overlay = cv2.addWeighted(image_bgr, 1 - alpha, colored, alpha, 0)
        return overlay
