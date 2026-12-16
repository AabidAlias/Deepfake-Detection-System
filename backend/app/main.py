"""
Main FastAPI application entry point.
"""

import logging
import tempfile
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.formparsers import MultiPartParser
import uvicorn

from app.config import settings
from app.routes import detection


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# Starlette uses a 1 MiB spooling threshold by default.  In this Windows
# environment, rollover to the OS temporary file fails and FastAPI surfaces the
# opaque ``There was an error parsing the body`` response.  The detection
# endpoint already has a 100 MiB application limit and reads the upload for
# validation, so keep uploads in the managed request buffer up to that limit.
MultiPartParser.max_file_size = settings.MAX_FILE_SIZE
# Keep any multipart spill files out of the Windows user temp directory.  The
# configured directory is created in ``app.config`` and is controllable through
# TEMP_DIR, which makes uploads reliable when the default OS temp directory is
# unavailable (for example in a restricted or synced profile).
tempfile.tempdir = settings.TEMP_DIR


# ---------------------------------------------------------------------------
# Lifespan — runs on startup / shutdown
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load heavy resources (model) once at startup."""
    logger.info("Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    from app.services.model_service import ModelNotReadyError, get_model
    try:
        get_model()  # warm-up: loads model into memory
        logger.info("Model loaded successfully")
    except ModelNotReadyError as exc:
        logger.warning("Model not ready on startup: %s", exc)
    yield
    logger.info("Shutting down")


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Multi-Modal Deepfake Detection and Explainable AI-Based Misinformation Warning System",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        lifespan=lifespan,
    )

    # CORS — uses the parsed list from config
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def enforce_upload_limit(request, call_next):
        """Reject oversized uploads before multipart parsing."""
        if request.url.path == "/api/v1/detect":
            content_length = request.headers.get("content-length")
            if content_length:
                try:
                    is_too_large = int(content_length) > settings.MAX_FILE_SIZE
                except ValueError:
                    is_too_large = False
                if is_too_large:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "detail": (
                                "File too large. Maximum allowed size is "
                                f"{settings.MAX_FILE_SIZE // (1024 * 1024)} MB."
                            )
                        },
                    )
        return await call_next(request)

    app.include_router(detection.router, prefix="/api/v1", tags=["Detection"])

    @app.get("/health", tags=["Health"])
    async def health():
        from app.services.model_service import get_model_status

        model = get_model_status()
        status_text = "ok" if model["ready"] else "degraded"
        return {
            "status": status_text,
            "version": settings.APP_VERSION,
            "model": model,
        }

    return app


app = create_app()


# ---------------------------------------------------------------------------
# Local dev entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
