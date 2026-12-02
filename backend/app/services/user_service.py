from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.audit_log import AuditEventType
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.user import AnalystCreateRequest
from app.services.audit_service import record_audit_event


def create_analyst_user(
    db: Session,
    *,
    payload: AnalystCreateRequest,
    actor: User,
    ip_address: str | None,
) -> User:
    """Create a new Analyst account and record an audit event."""
    username = payload.username.strip()
    email = payload.email.strip().lower()

    if UserRepository.get_by_username(db, username) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered.",
        )

    if UserRepository.get_by_email(db, email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered.",
        )

    new_user = UserRepository.create(
        db,
        username=username,
        email=email,
        password_hash=hash_password(payload.password),
        role=UserRole.ANALYST,
        is_active=True,
    )

    record_audit_event(
        db,
        event_type=AuditEventType.ANALYST_CREATED,
        user_id=actor.id,
        ip_address=ip_address,
        metadata={
            "target_user_id": new_user.id,
            "target_username": new_user.username,
        },
    )
    db.commit()
    db.refresh(new_user)
    return new_user


def list_users(
    db: Session,
    *,
    page: int,
    page_size: int,
) -> tuple[list[User], int]:
    """Return paginated users ordered by ID."""
    return UserRepository.list_paginated(db, page=page, page_size=page_size)


def get_user_or_404(db: Session, *, user_id: int) -> User:
    """Fetch a user by ID or raise HTTP 404."""
    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    return user


def update_user_status(
    db: Session,
    *,
    user_id: int,
    is_active: bool,
    actor: User,
    ip_address: str | None,
) -> User:
    """Activate or deactivate a user account with Admin safety checks."""
    target = get_user_or_404(db, user_id=user_id)

    if target.id == actor.id and not is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot deactivate their own account.",
        )

    if (
        target.role == UserRole.ADMIN
        and target.is_active
        and not is_active
        and UserRepository.count_admins(db, active_only=True) <= 1
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate the last active administrator.",
        )

    if target.is_active != is_active:
        target.is_active = is_active
        event_type = (
            AuditEventType.ACCOUNT_ACTIVATED
            if is_active
            else AuditEventType.ACCOUNT_DEACTIVATED
        )
        record_audit_event(
            db,
            event_type=event_type,
            user_id=actor.id,
            ip_address=ip_address,
            metadata={
                "target_user_id": target.id,
                "target_username": target.username,
            },
        )
        db.commit()
        db.refresh(target)

    return target
