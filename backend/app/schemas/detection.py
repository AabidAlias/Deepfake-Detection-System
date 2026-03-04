"""
Pydantic request / response schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class FrameResult(BaseModel):
    """Result for a single analysed frame."""
    frame_index: int
    confidence_fake: float = Field(..., ge=0.0, le=1.0)
    confidence_real: float = Field(..., ge=0.0, le=1.0)


class ExplanationItem(BaseModel):
    """Single rule-based explanation entry."""
    rule: str
    description: str
    severity: str  # "high" | "medium" | "low"


class DetectionResponse(BaseModel):
    """Full response returned to the client after analysis."""
    prediction: str          # "FAKE" | "REAL"
    confidence: float        # 0–1, probability of being FAKE
    confidence_real: float   # 1 - confidence
    media_type: str          # "image" | "video"

    # Per-frame data (for video; single entry for images)
    frame_results: List[FrameResult]

    # Base-64 encoded Grad-CAM heatmap PNG (representative frame)
    heatmap_base64: Optional[str] = None

    # Natural-language explanation
    explanation_text: str

    # Rule-based "Why it might be fake" entries
    explanation_items: List[ExplanationItem]


class ErrorResponse(BaseModel):
    detail: str
