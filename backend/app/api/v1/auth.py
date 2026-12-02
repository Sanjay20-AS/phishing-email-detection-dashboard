from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_client_ip, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LogoutResponse, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import authenticate_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate user and issue JWT access token",
)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate with username and password and return a stateless HS256 JWT."""
    return authenticate_user(
        db,
        username=payload.username,
        password=payload.password,
        ip_address=get_client_ip(request),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user profile",
)
def read_current_user(current_user: User = Depends(get_current_user)) -> User:
    """Return the authenticated active user's profile."""
    return current_user


@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Stateless logout acknowledgment",
)
def logout(_current_user: User = Depends(get_current_user)) -> LogoutResponse:
    """Acknowledge logout; the client must discard its stateless JWT."""
    return LogoutResponse(
        message="Logged out successfully. Discard the access token on the client."
    )
