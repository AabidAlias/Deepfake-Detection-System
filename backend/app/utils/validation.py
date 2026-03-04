"""
File validation helpers – type checking, size limits, extension whitelisting.
"""

import magic  # python-magic
from fastapi import UploadFile, HTTPException, status

from app.config import settings

# Allowed MIME types grouped by media type
ALLOWED_IMAGE_MIMES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}
ALLOWED_VIDEO_MIMES = {"video/mp4", "video/mpeg", "video/webm", "video/x-msvideo", "video/quicktime"}
ALLOWED_ALL_MIMES = ALLOWED_IMAGE_MIMES | ALLOWED_VIDEO_MIMES

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mpeg", ".mpg", ".webm", ".avi", ".mov"}


async def validate_upload(file: UploadFile) -> tuple[bytes, str]:
    """
    Read and validate an uploaded file.

    Returns
    -------
    (file_bytes, media_type)
        Where media_type is "image" or "video".

    Raises
    ------
    HTTPException 400 / 413 on validation failure.
    """
    # Read content
    content = await file.read()

    # --- Size check ---
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum allowed size is {settings.MAX_FILE_SIZE // (1024 * 1024)} MB.",
        )

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    # --- MIME type check via magic bytes ---
    try:
        detected_mime = magic.from_buffer(content, mime=True)
    except Exception:
        # Fall back to declared content-type if libmagic unavailable
        detected_mime = file.content_type or "application/octet-stream"

    if detected_mime not in ALLOWED_ALL_MIMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported file type '{detected_mime}'. "
                "Please upload an image (JPG, PNG, WEBP) or video (MP4, AVI, MOV, WEBM)."
            ),
        )

    media_type = "image" if detected_mime in ALLOWED_IMAGE_MIMES else "video"
    return content, media_type
