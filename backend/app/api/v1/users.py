from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_client_ip, require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import (
    AnalystCreateRequest,
    PaginatedUsersResponse,
    UserResponse,
    UserStatusUpdateRequest,
)
from app.services.user_service import (
    create_analyst_user,
    get_user_or_404,
    list_users,
    update_user_status,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new Analyst account (Admin only)",
)
def create_user(
    payload: AnalystCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> User:
    """Create a new Analyst account. Role is enforced server-side as ANALYST."""
    return create_analyst_user(
        db,
        payload=payload,
        actor=current_admin,
        ip_address=get_client_ip(request),
    )


@router.get(
    "/",
    response_model=PaginatedUsersResponse,
    status_code=status.HTTP_200_OK,
    summary="List users with pagination (Admin only)",
)
def get_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _current_admin: User = Depends(require_admin),
) -> PaginatedUsersResponse:
    """Return paginated users ordered stably by ID."""
    items, total = list_users(db, page=page, page_size=page_size)
    return PaginatedUsersResponse(
        items=[UserResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID (Admin only)",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _current_admin: User = Depends(require_admin),
) -> User:
    """Retrieve a single user by ID."""
    return get_user_or_404(db, user_id=user_id)


@router.patch(
    "/{user_id}/status",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Activate or deactivate a user account (Admin only)",
)
def patch_user_status(
    user_id: int,
    payload: UserStatusUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> User:
    """Activate or deactivate a user account with Admin safety protections."""
    return update_user_status(
        db,
        user_id=user_id,
        is_active=payload.is_active,
        actor=current_admin,
        ip_address=get_client_ip(request),
    )
