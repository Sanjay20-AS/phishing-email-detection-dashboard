# System Architecture & Database Design

## 1. System Architecture

```mermaid
flowchart LR
  UI["React + TypeScript + Vite<br/>(Port 5173)"] -->|HTTPS / Bearer JWT| API["FastAPI Backend<br/>(Port 8000)"]
  API --> Auth["Auth & RBAC<br/>(Argon2 + HS256 PyJWT)"]
  API --> Ingest["Email Ingestion & Preprocessing<br/>(email, HTMLParser, tldextract)"]
  Ingest --> Rules["Rule Engine<br/>(12 Offline Rules)"]
  Ingest --> ML["ML Prediction Service<br/>(TF-IDF + LogisticRegression)"]
  Rules --> Risk["Combined Risk Assessment<br/>(55% Rule / 45% ML)"]
  ML --> Risk
  Risk --> DB[("PostgreSQL 16<br/>Metadata-Only")]
  Auth --> DB
```

### Component Responsibilities
- **Frontend (`frontend/`):** React 19 + TypeScript + Tailwind CSS v4 SOC interface with `sessionStorage` JWT handling, role-aware navigation (`ADMIN` vs `ANALYST`), Recharts dashboard, `.eml`/text submission, history, user management, audit logs, and awareness center.
- **Backend (`backend/app/`):** FastAPI REST API (`/api/v1`) with `pydantic-settings` configuration, `CORSMiddleware`, Argon2 password hashing, HS256 JWT authentication, and synchronous SQLAlchemy 2.x sessions.
- **Analysis Pipeline:** Parses `.eml` or manual text **in memory**, extracts normalized text and offline URLs (`tldextract` with `suffix_list_urls=()`), evaluates 12 rules + ML probability, and persists **metadata only**.

## 2. Database Schema & Entity Relationships

```mermaid
erDiagram
  users ||--o{ audit_logs : "actor (nullable)"
  users ||--o{ email_analyses : "owns"
  email_analyses ||--o{ detection_indicators : "has"
  email_analyses ||--|| analysis_results : "has"

  users {
    int id PK
    string username UK
    string email UK
    string password_hash
    string role "ADMIN | ANALYST"
    bool is_active
    datetime created_at
    datetime updated_at
  }

  audit_logs {
    int id PK
    int user_id FK
    string event_type
    string ip_address
    datetime timestamp
    json metadata
  }

  email_analyses {
    int id PK
    int user_id FK
    string sender_email
    string sender_display_name
    string subject
    string submission_method "upload | text"
    int rule_risk_score
    string rule_risk_level
    int ml_predicted_label
    float ml_phishing_probability
    int final_risk_score
    string final_risk_level
    string agreement_status
    string model_version
    datetime created_at
  }

  detection_indicators {
    int id PK
    int analysis_id FK
    string rule_id
    string indicator_type
    string title
    text description
    string severity
    text evidence
  }

  analysis_results {
    int id PK
    int analysis_id FK
    json rule_engine_result
    json ml_result
    json combined_decision
    string model_version
    datetime created_at
  }
```

### Ownership & Migration History
- **Ownership:** `ANALYST` users can only list/view their own `email_analyses` (`403 Forbidden` on cross-user IDs). `ADMIN` users can view all analyses, manage Analyst accounts, and read `audit_logs`.
- **Migrations (`backend/alembic/versions/`):**
  - `0001_initial`: Creates `users` and `audit_logs`.
  - `0002_analysis_persistence`: Creates `email_analyses`, `detection_indicators`, and `analysis_results`.
