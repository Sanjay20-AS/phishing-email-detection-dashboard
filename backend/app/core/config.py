import json
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "Phishing Email Detection Dashboard"
    app_version: str = "0.2.0"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    debug: bool = True

    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Database
    database_url: str = ""
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_pre_ping: bool = True

    # JWT Authentication
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Email Ingestion (Milestone 4.1)
    max_upload_size_bytes: int = 2 * 1024 * 1024
    max_email_subject_length: int = 500
    max_email_body_length: int = 200_000

    # ML Inference (Milestone 4.3)
    ml_model_path: str = "../ml/models/phishing_tfidf_logreg.joblib"
    ml_metadata_path: str = "../ml/models/model_metadata.json"

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse CORS_ORIGINS from either a JSON array or comma-separated string."""
        raw = self.cors_origins.strip()
        if not raw:
            return []
        if raw.startswith("["):
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [str(origin).strip() for origin in parsed if str(origin).strip()]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
