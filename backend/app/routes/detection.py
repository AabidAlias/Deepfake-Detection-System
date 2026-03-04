"""
Detection API routes.
"""

import logging

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.schemas.detection import DetectionResponse, ErrorResponse
from app.services.detection_service import analyse_image, analyse_video
from app.services.model_service import ModelNotReadyError
from app.utils.validation import validate_upload

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/detect",
    response_model=DetectionResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    summary="Analyse an image or video for deepfake content",
    description=(
        "Upload an image (JPG/PNG/WEBP) or video (MP4/AVI/MOV/WEBM). "
        "The backend will run XceptionNet inference, generate a Grad-CAM heatmap, "
        "and return a detailed analysis response."
    ),
)
async def detect(
    file: UploadFile = File(..., description="Image or video file to analyse"),
) -> DetectionResponse:
    """
    Main detection endpoint.

    1. Validates the uploaded file (type, size).
    2. Dispatches to the appropriate analysis pipeline.
    3. Returns prediction, confidence, heatmap, and explanations.
    """
    logger.info(
        "Received upload: filename=%s content_type=%s",
        file.filename,
        file.content_type,
    )

    # Validate and read file
    try:
        file_bytes, media_type = await validate_upload(file)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("File validation error")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File validation failed: {exc}",
        ) from exc

    # Run analysis
    try:
        if media_type == "image":
            result = await analyse_image(file_bytes)
        else:
            result = await analyse_video(file_bytes)
    except ValueError as exc:
        logger.warning("Analysis value error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except ModelNotReadyError as exc:
        logger.warning("Model not ready: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during analysis")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred during analysis. Please try again.",
        ) from exc

    logger.info(
        "Analysis complete: prediction=%s confidence=%.3f media_type=%s",
        result.prediction,
        result.confidence,
        result.media_type,
    )
    return result
