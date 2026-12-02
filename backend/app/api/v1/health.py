import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.schemas.health import ErrorResponse, HealthResponse
from app.services.health_service import get_application_health

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Check application health",
    description="Returns the live runtime status of the FastAPI application.",
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": ErrorResponse,
            "description": "Application health check failed.",
        }
    },
)
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return actual FastAPI application health status."""
    try:
        return get_application_health(settings)
    except Exception as exc:
        logger.exception("Health check failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application health check failed.",
        ) from exc
