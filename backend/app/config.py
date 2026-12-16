"""
Application configuration — reads from environment variables (.env).
"""

import os
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ========================
    # 🔴 CHANGE THIS
    # ========================
    # Set MODEL_PATH to the actual path of your trained XceptionNet weights.
    # Relative paths are relative to the backend/ directory.
    # TODO: Replace with your trained model path
    MODEL_PATH: str = "models/model.pth"

    # CORS origins allowed to call the API.
    # For local dev, localhost:5173 (Vite) is already included.
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    APP_NAME: str = "Deepfake Detection API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug_mode(cls, value: object) -> object:
        """Accept common deployment labels supplied by hosting environments."""
        if isinstance(value, str):
            normalized = value.strip().lower()
            # Some hosting environments reserve DEBUG for a logging level
            # (for example, DEBUG=WARN).  Those values should not prevent the
            # application from starting; logging is configured separately via
            # LOG_LEVEL.
            if normalized in {
                "release", "production", "prod", "warn", "warning",
                "info", "error", "critical", "fatal",
            }:
                return False
            if normalized in {"development", "dev", "debug"}:
                return True
        return value

    # Maximum upload file size in bytes (default 100 MB)
    MAX_FILE_SIZE: int = 100 * 1024 * 1024

    # Number of frames to sample from a video for analysis
    VIDEO_FRAME_SAMPLE_COUNT: int = 16

    # Confidence threshold above which media is considered FAKE
    FAKE_THRESHOLD: float = 0.5

    # Temporary directory for processing uploads
    # Windows: change to something like C:/Temp/deepfake_uploads
    TEMP_DIR: str = "/tmp/deepfake_uploads"

    # Logging level
    LOG_LEVEL: str = "INFO"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS_ORIGINS string into a list."""
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Ensure temp directory exists
Path(settings.TEMP_DIR).mkdir(parents=True, exist_ok=True)
