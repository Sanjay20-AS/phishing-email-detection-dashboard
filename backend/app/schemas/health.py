from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema describing the live application health response."""

    status: Literal["healthy"] = Field(description="Current application runtime status.")
    application: str = Field(description="Application display name.")
    version: str = Field(description="Application semantic version.")
    environment: str = Field(description="Active runtime environment name.")
    timestamp: datetime = Field(description="UTC timestamp when the health check ran.")


class ErrorResponse(BaseModel):
    """Standard error payload returned for handled API errors."""

    detail: str = Field(description="Human-readable error description.")
