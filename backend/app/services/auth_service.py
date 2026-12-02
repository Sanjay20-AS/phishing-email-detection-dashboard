from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, verify_password
from app.models.audit_log import AuditEventType
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
from app.services.audit_service import record_audit_event


def authenticate_user(
    db: Session,
    *,
    username: str,
    password: str,
    ip_address: str | None,
) -> TokenResponse:
    """Authenticate a user with Argon2 and return a signed HS256 JWT."""
    user = UserRepository.get_by_username(db, username.strip())
    password_valid = user is not None and verify_password(password, user.password_hash)

    if user is None or not password_valid:
        record_audit_event(
            db,
            event_type=AuditEventType.LOGIN_FAILURE,
            user_id=user.id if user is not None else None,
            ip_address=ip_address,
            metadata={"reason": "invalid_credentials", "username": username.strip()},
            commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        record_audit_event(
            db,
            event_type=AuditEventType.LOGIN_FAILURE,
            user_id=user.id,
            ip_address=ip_address,
            metadata={"reason": "inactive_account"},
            commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    record_audit_event(
        db,
        event_type=AuditEventType.LOGIN_SUCCESS,
        user_id=user.id,
        ip_address=ip_address,
        commit=True,
    )

    settings = get_settings()
    token = create_access_token(subject=user.id)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
    )
