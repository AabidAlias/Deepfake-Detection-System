"""
Main FastAPI application entry point.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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

    app.include_router(detection.router, prefix="/api/v1", tags=["Detection"])



    from app.routes import whatsapp
    app.include_router(whatsapp.router, prefix="/whatsapp", tags=["WhatsApp"])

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
