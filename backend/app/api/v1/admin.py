from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.audit import AuditLogResponse, PaginatedAuditLogsResponse
from app.services.audit_service import list_audit_logs

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get(
    "/audit-logs",
    response_model=PaginatedAuditLogsResponse,
    status_code=status.HTTP_200_OK,
    summary="List security audit logs (Admin only)",
)
def get_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _current_admin: User = Depends(require_admin),
) -> PaginatedAuditLogsResponse:
    """Return paginated immutable security audit log entries."""
    items, total = list_audit_logs(db, page=page, page_size=page_size)
    return PaginatedAuditLogsResponse(
        items=[AuditLogResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
