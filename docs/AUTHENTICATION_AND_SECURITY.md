# Authentication and Security Architecture (Phase 2)

## 1. Password Hashing

- Passwords are hashed using **Argon2** via `argon2-cffi` (`backend/app/core/security.py`).
- Minimum password length is **12 characters**, enforced at Pydantic schema validation (`AnalystCreateRequest`, CLI `_AdminInput`).
- Plaintext passwords and password hashes are never logged, never stored in audit metadata, and never returned in API responses (`UserResponse` excludes `password_hash`).
- Authentication failures always return a generic `401 Unauthorized` message (`"Invalid authentication credentials."`) to prevent username enumeration.

## 2. JWT Validation

- Access tokens are signed with **PyJWT** using **HS256** and a secret key loaded from `JWT_SECRET_KEY` (no hardcoded fallback secret).
- Default token lifetime is **30 minutes** (`ACCESS_TOKEN_EXPIRE_MINUTES=30`).
- Every token includes `sub` (user ID), `iat` (issued at), and `exp` (expiration) claims.
- `get_current_user` (`backend/app/core/dependencies.py`) verifies:
  1. Bearer scheme presence.
  2. Signature and expiration (`HS256`, required `sub`, `iat`, `exp`).
  3. Subject user exists in the database and `is_active` is `True`.
  4. User's current role is loaded directly from the database (client-supplied role claims are never trusted).

## 3. Role-Based Access Control (RBAC)

Two roles are supported:

- **`ADMIN`**: Can create `ANALYST` accounts, list/view users, activate/deactivate accounts, and read audit logs.
- **`ANALYST`**: Can log in, view their own profile (`/api/v1/auth/me`), and access future analysis/awareness endpoints.

Safeguards enforced in `backend/app/services/user_service.py`:
- No public registration endpoint.
- `POST /api/v1/users/` always assigns `UserRole.ANALYST` server-side.
- Admins cannot deactivate their own account.
- The last active Admin account cannot be deactivated.
- User deletion is not implemented.

## 4. Security Audit Logging

Immutable audit events are recorded in `audit_logs` (`backend/app/services/audit_service.py`):
- `LOGIN_SUCCESS`
- `LOGIN_FAILURE` (including unknown usernames and inactive accounts, committed immediately)
- `ANALYST_CREATED`
- `ACCOUNT_ACTIVATED`
- `ACCOUNT_DEACTIVATED`

Audit metadata is sanitized to strip sensitive keys (`password`, `password_hash`, `token`, `access_token`, `secret`, `jwt`, `authorization`). Only `ADMIN` users can read `/api/v1/admin/audit-logs`.

## 5. Stateless Logout Limitation

- `POST /api/v1/auth/logout` acknowledges logout and instructs the client to discard its JWT.
- Because Phase 2 uses stateless JWT access tokens without a token blacklist, an issued token remains cryptographically valid until its `exp` timestamp expires.

## 6. Local Development Security Considerations

- Never commit `.env` files (`.env` is gitignored; `.env.example` contains placeholders only).
- Generate a strong random `JWT_SECRET_KEY` (32+ bytes) and `POSTGRES_PASSWORD` in `.env` before starting PostgreSQL or FastAPI.
- PostgreSQL is bound to `127.0.0.1:5432` only.
