# Phishing Email Detection & Awareness Dashboard

## 1. Project Overview

The **Phishing Email Detection & Awareness Dashboard** is a local-first cybersecurity platform designed to inspect suspicious emails, detect phishing indicators through rule-based heuristics and machine learning models, and surface actionable security awareness insights for analysts and end users.

Phase 1 establishes the foundational full-stack architecture, local Windows 11 development environment, versioned backend API, frontend application shell, and verified frontend-to-backend health communication.

---

## 2. Project Objective

- Provide a clean, modular separation between the **FastAPI** backend, **React + TypeScript** frontend, **data** assets, and **ML** pipelines.
- Enforce environment-driven configuration and strict repository hygiene from day one.
- Validate end-to-end local connectivity between the dashboard UI and the backend API before introducing database persistence, authentication, and phishing detection engines.

---

## 3. Technology Stack

| Layer | Technology |
| --- | --- |
| Operating System | Windows 11 |
| Backend Runtime | Python 3.12+ (verified on Python 3.13.2) |
| Backend Framework | FastAPI, Uvicorn, Pydantic Settings |
| Backend Testing | pytest, httpx |
| Frontend Framework | React 19, TypeScript |
| Frontend Build Tool | Vite 6 |
| Styling | Tailwind CSS v4 (`@tailwindcss/vite`) |
| Version Control | Git |

---

## 4. Project Directory Structure

```text
phishing-email-detection-and-awareness-dashboard/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── health.py
│   │   │       └── router.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── models/
│   │   ├── schemas/
│   │   │   └── health.py
│   │   ├── services/
│   │   │   └── health_service.py
│   │   └── main.py
│   ├── tests/
│   │   └── test_health.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── BackendStatusCard.tsx
│   │   │   └── Header.tsx
│   │   ├── hooks/
│   │   │   └── useBackendHealth.ts
│   │   ├── pages/
│   │   │   └── LandingPage.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── health.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   ├── main.tsx
│   │   └── vite-env.d.ts
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.app.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── vite.config.ts
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
├── ml/
│   ├── training/
│   ├── evaluation/
│   └── models/
├── docs/
├── .env.example
├── .gitignore
└── README.md
```

---

## 5. Prerequisites

- **Windows 11** with PowerShell
- **Python 3.12+** (if multiple Python versions are installed, ensure Python 3.12+ is used when creating `.venv`)
- **Node.js 20+** and **npm 10+**
- **Git 2.40+**

---

## 6. Windows 11 Setup Instructions

1. Open PowerShell in the project root directory.
2. (Optional) Create a local `.env` file from `.env.example` if you want to customize ports, CORS origins, or API URLs:

```powershell
Copy-Item .env.example .env
```

> Both the backend and frontend include safe local development defaults even if `.env` is not present. Never commit `.env` files to Git.

---

## 7. Backend Installation and Startup

Run the following PowerShell commands from the project root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

> **Note for multi-Python Windows environments:** If `python --version` reports an older version (such as Python 3.11), replace `python -m venv .venv` with the full path to your Python 3.12+ executable, for example:
> `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m venv .venv`

Once running, the backend listens at `http://127.0.0.1:8000` by default:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

To run the backend test suite (inside `backend` with `.venv` activated):

```powershell
pytest
```

---

## 8. Frontend Installation and Startup

In a second PowerShell terminal, run from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Once running, Vite serves the dashboard at `http://localhost:5173` (or `http://127.0.0.1:5173`).

To verify TypeScript compilation and build the production bundle:

```powershell
npm run typecheck
npm run build
```

---

## 9. API Health-Check Instructions

With the backend running, query the health endpoint in PowerShell:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" -Method Get
```

Expected JSON response (`200 OK`):

```json
{
  "status": "healthy",
  "application": "Phishing Email Detection Dashboard",
  "version": "0.1.0",
  "environment": "development",
  "timestamp": "2026-12-02T07:30:00.000000Z"
}
```

With both backend and frontend running, open `http://localhost:5173` (or `http://127.0.0.1:5173`) in your browser. The header badge and **FastAPI Service Health** panel will automatically query `/api/v1/health` and display live connectivity status, or display a structured connection error when the backend is stopped.

---

## 10. Phase 2: PostgreSQL, Authentication, RBAC & Audit Logging

Phase 2 extends the backend with:
- **PostgreSQL 16** via Docker Compose (`backend/docker-compose.yml`) with named volume persistence (`phishing_dashboard_pg_data`).
- **SQLAlchemy 2.x** synchronous ORM models (`users`, `audit_logs`) and **Alembic** migrations (`backend/alembic/`).
- **Argon2** password hashing (minimum 12 characters) and **PyJWT** (`HS256`, 30-minute default expiration) stateless authentication.
- **Role-Based Access Control (RBAC)** with `ADMIN` and `ANALYST` roles.
- **Immutable security audit logging** (`LOGIN_SUCCESS`, `LOGIN_FAILURE`, `ANALYST_CREATED`, `ACCOUNT_ACTIVATED`, `ACCOUNT_DEACTIVATED`).

See [docs/AUTHENTICATION_AND_SECURITY.md](docs/AUTHENTICATION_AND_SECURITY.md) for security design details and stateless logout limitations.

### Start and Stop PostgreSQL (Docker Compose)

```powershell
cd backend
docker compose up -d
docker compose ps
```

To stop PostgreSQL (preserving the named volume):

```powershell
cd backend
docker compose down
```

### Run Alembic Migrations

Ensure `DATABASE_URL` is configured in `.env`, then run from `backend/` with `.venv` activated:

```powershell
alembic upgrade head
alembic current
```

### Create Initial Administrator Account

```powershell
cd backend
.venv\Scripts\Activate.ps1
python -m app.cli create-admin
```

### Phase 2 API Endpoints (`/api/v1`)

| Method | Endpoint | Permission | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and receive HS256 JWT |
| `GET` | `/api/v1/auth/me` | Authenticated | Return current user profile |
| `POST` | `/api/v1/auth/logout` | Authenticated | Stateless logout acknowledgment |
| `POST` | `/api/v1/users/` | Admin | Create `ANALYST` account |
| `GET` | `/api/v1/users/` | Admin | Paginated user listing |
| `GET` | `/api/v1/users/{user_id}` | Admin | Retrieve user by ID |
| `PATCH` | `/api/v1/users/{user_id}/status` | Admin | Activate/deactivate account |
| `GET` | `/api/v1/admin/audit-logs` | Admin | Paginated audit log listing |

---

## 11. Phase 3: Synthetic Dataset Generation & Preparation

Generate the deterministic 4,000-sample synthetic email dataset (`data/synthetic/generated_emails.csv`) from the project root:

```powershell
backend\.venv\Scripts\python.exe -m ml.generate_dataset
```

Prepare group-isolated (`scenario_id`) train/validation/test splits in `data/processed/`:

```powershell
backend\.venv\Scripts\python.exe -m ml.prepare_dataset
```

Run the Phase 3 dataset pipeline tests:

```powershell
backend\.venv\Scripts\pytest.exe ml\tests\test_dataset_pipeline.py -v
```

See [docs/DATASET_CARD.md](docs/DATASET_CARD.md) for dataset composition, fields, splitting methodology, and limitations.

---

## 12. Phase 4: Email Analysis, ML Inference & Persistence

### Train and Evaluate the ML Model

From the project root:

```powershell
backend\.venv\Scripts\python.exe -m ml.train_model
```

This trains a `TfidfVectorizer` + `LogisticRegression` pipeline on `data/processed/train.csv`, tunes `C` on `validation.csv`, evaluates once on `test.csv`, and saves `ml/models/phishing_tfidf_logreg.joblib` and `ml/models/model_metadata.json`.

### Combined Risk Scoring Methodology

- **Rule Engine:** Evaluates 12 offline rules (`SENDER`, `URL`, `CONTENT`, `HEADER`) with per-category caps.
- **ML Inference:** Predicts phishing probability `p` in `[0.0, 1.0]` (`ml_score = round(p * 100)`).
- **Combined Score:** `round(0.55 * rule_risk_score + 0.45 * ml_score)` clamped to `[0, 100]`, mapped to `LOW` (`0–19`), `MEDIUM` (`20–44`), `HIGH` (`45–74`), `CRITICAL` (`75–100`).
- **Disagreement Preservation:** Both rule findings and ML predictions are preserved alongside `agreement_status` (`AGREE_PHISHING`, `AGREE_BENIGN`, `DISAGREE_RULE_HIGHER`, `DISAGREE_ML_HIGHER`, `ML_UNAVAILABLE`).

### Analysis API Endpoints (`/api/v1/analysis`)

| Method | Endpoint | Permission | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/analysis/upload` | Authenticated | Upload `.eml`, run rules + ML, persist metadata |
| `POST` | `/api/v1/analysis/text` | Authenticated | Submit text JSON, run rules + ML, persist metadata |
| `GET` | `/api/v1/analysis/` | Authenticated | Paginated history (Analyst: own; Admin: all) |
| `GET` | `/api/v1/analysis/stats` | Authenticated | Aggregated stats (Analyst: own; Admin: all) |
| `GET` | `/api/v1/analysis/{id}` | Authenticated | Detailed record (Analyst: owner-only; Admin: all) |

### Metadata-Only Storage Policy

Raw email bodies, `.eml` files, and attachments are processed in memory and **never** persisted to PostgreSQL or logs.

---

## 13. Features Intentionally Deferred to Future Phases

- Frontend dashboard visualizations and analysis UI
- Machine-learning model training, evaluation, and inference
- Analysis history, threat intelligence integrations, and analytics reporting
- Full security operations dashboard workflows
