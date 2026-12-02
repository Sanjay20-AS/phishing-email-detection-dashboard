from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditEventType, AuditLog


class AuditRepository:
    """Database access methods for immutable AuditLog records."""

    @staticmethod
    def create(
        db: Session,
        *,
        event_type: AuditEventType,
        user_id: int | None = None,
        ip_address: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> AuditLog:
        entry = AuditLog(
            user_id=user_id,
            event_type=event_type,
            ip_address=ip_address,
            event_metadata=metadata,
        )
        db.add(entry)
        db.flush()
        db.refresh(entry)
        return entry

    @staticmethod
    def list_paginated(db: Session, *, page: int, page_size: int) -> tuple[list[AuditLog], int]:
        total = int(db.scalar(select(func.count()).select_from(AuditLog)) or 0)
        offset = (page - 1) * page_size
        stmt = (
            select(AuditLog)
            .order_by(AuditLog.timestamp.desc(), AuditLog.id.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.scalars(stmt).all())
        return items, total
