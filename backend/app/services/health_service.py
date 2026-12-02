from datetime import datetime, timezone

from app.core.config import Settings
from app.schemas.health import HealthResponse


def get_application_health(settings: Settings) -> HealthResponse:
    """Build the actual application health status from active runtime configuration."""
    if not settings.app_name.strip():
        raise ValueError("Application name configuration is missing.")

    return HealthResponse(
        status="healthy",
        application=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        timestamp=datetime.now(timezone.utc),
    )
