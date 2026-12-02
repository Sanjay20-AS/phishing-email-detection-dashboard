from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.user import User, UserRole


class UserRepository:
    """Database access methods for User records."""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        return db.get(User, user_id)

    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        stmt = select(User).where(User.username == username)
        return db.scalar(stmt)

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return db.scalar(stmt)

    @staticmethod
    def count_admins(db: Session, *, active_only: bool = False) -> int:
        stmt = select(func.count()).select_from(User).where(User.role == UserRole.ADMIN)
        if active_only:
            stmt = stmt.where(User.is_active.is_(True))
        return int(db.scalar(stmt) or 0)

    @staticmethod
    def list_paginated(db: Session, *, page: int, page_size: int) -> tuple[list[User], int]:
        total = int(db.scalar(select(func.count()).select_from(User)) or 0)
        offset = (page - 1) * page_size
        stmt = select(User).order_by(User.id.asc()).offset(offset).limit(page_size)
        items = list(db.scalars(stmt).all())
        return items, total

    @staticmethod
    def create(
        db: Session,
        *,
        username: str,
        email: str,
        password_hash: str,
        role: UserRole,
        is_active: bool = True,
    ) -> User:
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            is_active=is_active,
        )
        db.add(user)
        db.flush()
        db.refresh(user)
        return user
