from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.db.session import check_database_connectivity
from app.models.audit_log import AuditEventType
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository
from app.services.audit_service import record_audit_event


def _login_token(client: TestClient, username: str, password: str) -> str:
    res = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    )
    assert res.status_code == 200
    return res.json()["access_token"]


# ---------------------------------------------------------------------------
# Database & Password Tests
# ---------------------------------------------------------------------------

def test_database_connectivity_and_user_uniqueness(db_session: Session) -> None:
    assert check_database_connectivity(db_session) is True

    UserRepository.create(
        db_session,
        username="unique_user",
        email="unique@example.com",
        password_hash=hash_password("ValidPassword123!"),
        role=UserRole.ANALYST,
    )
    db_session.commit()

    with pytest.raises(IntegrityError):
        UserRepository.create(
            db_session,
            username="unique_user",
            email="other@example.com",
            password_hash=hash_password("ValidPassword123!"),
            role=UserRole.ANALYST,
        )
        db_session.commit()
    db_session.rollback()

    with pytest.raises(IntegrityError):
        UserRepository.create(
            db_session,
            username="other_user",
            email="unique@example.com",
            password_hash=hash_password("ValidPassword123!"),
            role=UserRole.ANALYST,
        )
        db_session.commit()
    db_session.rollback()


def test_argon2_password_hashing_and_verification() -> None:
    plaintext = "SuperSecurePass123!"
    hashed = hash_password(plaintext)

    assert hashed != plaintext
    assert hashed.startswith("$argon2")
    assert verify_password(plaintext, hashed) is True
    assert verify_password("WrongPassword123!", hashed) is False
    assert verify_password("", hashed) is False


# ---------------------------------------------------------------------------
# Authentication & JWT Tests
# ---------------------------------------------------------------------------

def test_login_success_and_me_excludes_password_hash(
    client: TestClient,
    analyst_user: User,
) -> None:
    token = _login_token(client, analyst_user.username, "AnalystStrongPass123!")

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    body = me_res.json()
    assert body["username"] == analyst_user.username
    assert body["role"] == "ANALYST"
    assert "password_hash" not in body


def test_login_failures_and_audit_logging(
    client: TestClient,
    db_session: Session,
    analyst_user: User,
) -> None:
    bad_pw = client.post(
        "/api/v1/auth/login",
        json={"username": analyst_user.username, "password": "WrongPassword123!"},
    )
    assert bad_pw.status_code == 401
    assert bad_pw.json()["detail"] == "Invalid authentication credentials."

    unknown = client.post(
        "/api/v1/auth/login",
        json={"username": "nonexistent_user", "password": "SomePassword123!"},
    )
    assert unknown.status_code == 401
    assert unknown.json()["detail"] == "Invalid authentication credentials."

    analyst_user.is_active = False
    db_session.commit()
    inactive = client.post(
        "/api/v1/auth/login",
        json={"username": analyst_user.username, "password": "AnalystStrongPass123!"},
    )
    assert inactive.status_code == 401

    logs, total = AuditRepository.list_paginated(db_session, page=1, page_size=20)
    assert total == 3
    assert all(log.event_type == AuditEventType.LOGIN_FAILURE for log in logs)


def test_jwt_validation_rejects_missing_malformed_tampered_expired_and_nonexistent(
    client: TestClient,
    analyst_user: User,
) -> None:
    assert client.get("/api/v1/auth/me").status_code == 401

    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer not.a.valid.jwt"},
        ).status_code
        == 401
    )

    valid_token = create_access_token(subject=analyst_user.id)
    tampered = f"{valid_token[:-2]}xx"
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {tampered}"},
        ).status_code
        == 401
    )

    expired = create_access_token(
        subject=analyst_user.id,
        expires_delta=timedelta(seconds=-10),
    )
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {expired}"},
        ).status_code
        == 401
    )

    ghost_token = create_access_token(subject=999999)
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {ghost_token}"},
        ).status_code
        == 401
    )

    decoded = decode_access_token(valid_token)
    assert decoded["sub"] == str(analyst_user.id)


def test_logout_endpoint_requires_auth(client: TestClient, analyst_user: User) -> None:
    assert client.post("/api/v1/auth/logout").status_code == 401
    token = _login_token(client, analyst_user.username, "AnalystStrongPass123!")
    res = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert "Discard the access token" in res.json()["message"]


# ---------------------------------------------------------------------------
# RBAC, User Management & Audit Tests
# ---------------------------------------------------------------------------

def test_rbac_blocks_analyst_from_admin_endpoints(
    client: TestClient,
    analyst_user: User,
) -> None:
    token = _login_token(client, analyst_user.username, "AnalystStrongPass123!")
    headers = {"Authorization": f"Bearer {token}"}

    assert client.get("/api/v1/users/", headers=headers).status_code == 403
    assert (
        client.post(
            "/api/v1/users/",
            headers=headers,
            json={
                "username": "newanalyst",
                "email": "new@example.com",
                "password": "ValidPassword123!",
            },
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/users/{analyst_user.id}/status",
            headers=headers,
            json={"is_active": False},
        ).status_code
        == 403
    )
    assert client.get("/api/v1/admin/audit-logs", headers=headers).status_code == 403


def test_admin_user_management_and_safety_protections(
    client: TestClient,
    db_session: Session,
    admin_user: User,
) -> None:
    admin_token = _login_token(client, admin_user.username, "AdminStrongPass123!")
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_res = client.post(
        "/api/v1/users/",
        headers=headers,
        json={
            "username": "analyst_one",
            "email": "analyst1@example.com",
            "password": "AnalystOnePass123!",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["role"] == "ANALYST"
    assert "password_hash" not in created

    # Duplicate username and email rejected
    assert (
        client.post(
            "/api/v1/users/",
            headers=headers,
            json={
                "username": "analyst_one",
                "email": "other@example.com",
                "password": "AnalystOnePass123!",
            },
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/v1/users/",
            headers=headers,
            json={
                "username": "analyst_two",
                "email": "analyst1@example.com",
                "password": "AnalystOnePass123!",
            },
        ).status_code
        == 409
    )

    # Pagination & retrieval
    list_res = client.get("/api/v1/users/?page=1&page_size=10", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 2

    get_res = client.get(f"/api/v1/users/{created['id']}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["username"] == "analyst_one"
    assert client.get("/api/v1/users/999999", headers=headers).status_code == 404

    # Deactivate and reactivate analyst
    deact_res = client.patch(
        f"/api/v1/users/{created['id']}/status",
        headers=headers,
        json={"is_active": False},
    )
    assert deact_res.status_code == 200
    assert deact_res.json()["is_active"] is False

    react_res = client.patch(
        f"/api/v1/users/{created['id']}/status",
        headers=headers,
        json={"is_active": True},
    )
    assert react_res.status_code == 200
    assert react_res.json()["is_active"] is True

    # Self-deactivation protection
    self_deact = client.patch(
        f"/api/v1/users/{admin_user.id}/status",
        headers=headers,
        json={"is_active": False},
    )
    assert self_deact.status_code == 400

    # Last-active-Admin protection (using a second admin to attempt deactivating the first)
    second_admin = UserRepository.create(
        db_session,
        username="admin_two",
        email="admin2@example.com",
        password_hash=hash_password("SecondAdminPass123!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.commit()
    second_token = _login_token(client, second_admin.username, "SecondAdminPass123!")
    second_headers = {"Authorization": f"Bearer {second_token}"}

    # Deactivating admin_user succeeds while second_admin is active
    assert (
        client.patch(
            f"/api/v1/users/{admin_user.id}/status",
            headers=second_headers,
            json={"is_active": False},
        ).status_code
        == 200
    )

    # Audit logs endpoint returns recorded events and strips sensitive metadata
    record_audit_event(
        db_session,
        event_type=AuditEventType.LOGIN_FAILURE,
        metadata={"password": "leak", "token": "leak", "reason": "test"},
        commit=True,
    )
    audit_res = client.get("/api/v1/admin/audit-logs?page=1&page_size=20", headers=second_headers)
    assert audit_res.status_code == 200
    audit_data = audit_res.json()
    assert audit_data["total"] >= 5
    event_types = {item["event_type"] for item in audit_data["items"]}
    assert "LOGIN_SUCCESS" in event_types
    assert "ANALYST_CREATED" in event_types
    assert "ACCOUNT_DEACTIVATED" in event_types
    assert "ACCOUNT_ACTIVATED" in event_types
    for item in audit_data["items"]:
        if item["metadata"]:
            assert "password" not in item["metadata"]
            assert "token" not in item["metadata"]


def test_pagination_limits_and_multi_page_slicing(
    client: TestClient,
    db_session: Session,
    admin_user: User,
) -> None:
    admin_token = _login_token(client, admin_user.username, "AdminStrongPass123!")
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Reject invalid page and page_size bounds
    assert client.get("/api/v1/users/?page=0", headers=headers).status_code == 422
    assert client.get("/api/v1/users/?page_size=0", headers=headers).status_code == 422
    assert client.get("/api/v1/users/?page_size=101", headers=headers).status_code == 422
    assert client.get("/api/v1/admin/audit-logs?page=0", headers=headers).status_code == 422
    assert client.get("/api/v1/admin/audit-logs?page_size=101", headers=headers).status_code == 422

    # Create 2 analysts so total users = 3 (admin + 2 analysts)
    for idx in range(1, 3):
        UserRepository.create(
            db_session,
            username=f"paged_analyst_{idx}",
            email=f"paged{idx}@example.com",
            password_hash=hash_password("PagedAnalystPass123!"),
            role=UserRole.ANALYST,
            is_active=True,
        )
    db_session.commit()

    page1 = client.get("/api/v1/users/?page=1&page_size=2", headers=headers)
    page2 = client.get("/api/v1/users/?page=2&page_size=2", headers=headers)
    assert page1.status_code == 200
    assert page2.status_code == 200
    assert page1.json()["total"] == 3
    assert len(page1.json()["items"]) == 2
    assert len(page2.json()["items"]) == 1


def test_last_active_admin_protection_blocks_deactivation(
    client: TestClient,
    db_session: Session,
    admin_user: User,
) -> None:
    assert UserRepository.count_admins(db_session, active_only=True) == 1

    admin_token = _login_token(client, admin_user.username, "AdminStrongPass123!")
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = client.patch(
        f"/api/v1/users/{admin_user.id}/status",
        headers=headers,
        json={"is_active": False},
    )

    assert response.status_code == 400
    db_session.refresh(admin_user)
    assert admin_user.is_active is True
    assert UserRepository.count_admins(db_session, active_only=True) == 1
