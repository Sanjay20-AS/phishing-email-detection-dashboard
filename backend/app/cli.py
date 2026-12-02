import argparse
import getpass
import sys

from pydantic import BaseModel, EmailStr, Field, ValidationError

from app.core.security import hash_password
from app.db.session import get_session_factory
from app.models.user import UserRole
from app.repositories.user_repository import UserRepository


class _AdminInput(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


def create_initial_admin() -> int:
    """Interactively create the initial Admin account."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        if UserRepository.count_admins(db) > 0:
            print("Error: An administrator account already exists.", file=sys.stderr)
            return 1

        username = input("Admin username: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass.getpass("Admin password (min 12 characters): ")
        confirm = getpass.getpass("Confirm admin password: ")

        if password != confirm:
            print("Error: Passwords do not match.", file=sys.stderr)
            return 1

        try:
            validated = _AdminInput(username=username, email=email, password=password)
        except ValidationError as exc:
            print(f"Validation error: {exc.errors()[0]['msg']}", file=sys.stderr)
            return 1

        if UserRepository.get_by_username(db, validated.username) is not None:
            print("Error: Username is already registered.", file=sys.stderr)
            return 1

        if UserRepository.get_by_email(db, str(validated.email)) is not None:
            print("Error: Email address is already registered.", file=sys.stderr)
            return 1

        admin = UserRepository.create(
            db,
            username=validated.username,
            email=str(validated.email),
            password_hash=hash_password(validated.password),
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.commit()
        print(f"Initial administrator '{admin.username}' created successfully (id={admin.id}).")
        return 0
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="Management CLI for Phishing Email Detection Dashboard.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("create-admin", help="Create the initial administrator account.")

    args = parser.parse_args(argv)
    if args.command == "create-admin":
        return create_initial_admin()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
