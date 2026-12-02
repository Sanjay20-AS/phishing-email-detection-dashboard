from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.audit_log import AuditEventType


class AuditLogResponse(BaseModel):
    """Read-only audit log entry returned to Admin users."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    user_id: int | None
    event_type: AuditEventType
    ip_address: str | None
    timestamp: datetime
    metadata: dict[str, Any] | None = Field(default=None, validation_alias="event_metadata")


class PaginatedAuditLogsResponse(BaseModel):
    """Paginated list of audit log entries."""

    items: list[AuditLogResponse]
    total: int
    page: int
    page_size: int
