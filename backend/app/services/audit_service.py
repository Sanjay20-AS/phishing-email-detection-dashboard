from typing import Any

from sqlalchemy.orm import Session

from app.models.audit_log import AuditEventType, AuditLog
from app.repositories.audit_repository import AuditRepository

_SENSITIVE_METADATA_KEYS = frozenset(
    {"password", "password_hash", "token", "access_token", "secret", "jwt", "authorization"}
)


def _sanitize_metadata(metadata: dict[str, Any] | None) -> dict[str, Any] | None:
    if metadata is None:
        return None
    return {
        k: v
        for k, v in metadata.items()
        if k.lower() not in _SENSITIVE_METADATA_KEYS
    }


def record_audit_event(
    db: Session,
    *,
    event_type: AuditEventType,
    user_id: int | None = None,
    ip_address: str | None = None,
    metadata: dict[str, Any] | None = None,
    commit: bool = False,
) -> AuditLog:
    """Persist an immutable security audit event."""
    entry = AuditRepository.create(
        db,
        event_type=event_type,
        user_id=user_id,
        ip_address=ip_address,
        metadata=_sanitize_metadata(metadata),
    )
    if commit:
        db.commit()
        db.refresh(entry)
    return entry


def list_audit_logs(
    db: Session,
    *,
    page: int,
    page_size: int,
) -> tuple[list[AuditLog], int]:
    """Return paginated audit log entries ordered newest first."""
    return AuditRepository.list_paginated(db, page=page, page_size=page_size)
