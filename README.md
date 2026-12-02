# Phishing Email Detection & Awareness Dashboard

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React%2019-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%2016-4169E1)
![Status](https://img.shields.io/badge/Status-Completed-success)

## 1. Project Overview

The **Phishing Email Detection & Awareness Dashboard** is a local-first cybersecurity platform designed to help security analysts identify, investigate, and understand potentially malicious emails.

The application combines rule-based detection techniques with a Machine Learning model using TF-IDF and Logistic Regression to analyze suspicious emails and generate explainable risk assessments.

It provides a role-based dashboard for administrators and analysts, email analysis through manual text submission and `.eml` file uploads, analysis history, security audit logs, user management, and a cybersecurity awareness center.

The platform is built using React, TypeScript, FastAPI, PostgreSQL, and Scikit-learn, with an emphasis on modular architecture, secure authentication, metadata-only storage, and safe offline email inspection.

**Project status:** Implementation, automated testing, manual verification, and technical documentation completed.

## 2. Project Objectives

- Develop a full-stack phishing email detection application.
- Combine rule-based detection with Machine Learning classification.
- Provide explainable indicators and risk assessments.
- Implement secure authentication and Role-Based Access Control.
- Allow administrators to manage analyst accounts.
- Maintain analysis history and security audit logs.
- Provide cybersecurity awareness and educational resources.
- Protect sensitive email content through metadata-only persistence.
- Demonstrate practical application of backend development, frontend engineering, database management, and applied Machine Learning.

## 3. Key Features

### Email Analysis
- Manual email text submission.
- `.eml` file upload.
- MIME and multipart email parsing.
- Plain-text and HTML email content extraction.
- Static URL inspection without visiting external links.
- Metadata-only persistence.

### Phishing Detection
- 12 rule-based detection rules.
- TF-IDF feature extraction.
- Logistic Regression classification.
- Combined rule-based and ML risk assessment.
- Explainable detection indicators.
- Rule/ML agreement and disagreement reporting.
- ML-unavailable fallback handling.

### Security Dashboard
- Total analyzed emails.
- Phishing and benign classifications.
- High and critical risk statistics.
- Risk-level visualizations.
- Phishing versus benign distribution charts.

### Authentication and Administration
- Admin and Analyst roles.
- JWT-based authentication.
- Argon2 password hashing.
- Protected frontend routes.
- Role-based access restrictions.
- Admin-managed Analyst accounts.
- Account activation and deactivation.
- Security audit log viewer.

### Analysis History
- Paginated analysis history.
- Analysis detail reports.
- Risk-level and classification filters.
- User-specific analysis access for Analysts.
- Administrative access to all permitted analysis records.

### Awareness Center
- Phishing identification guidance.
- Common phishing indicators.
- Synthetic phishing examples.
- Security awareness recommendations.

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Operating System | Windows 11 |
| Backend Language | Python 3.12+ |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Data Validation | Pydantic v2 |
| Authentication | PyJWT (HS256) |
| Password Hashing | Argon2 |
| Database | PostgreSQL 16 |
| Database ORM | SQLAlchemy 2.x |
| Database Migrations | Alembic |
| Frontend | React 19 |
| Programming Language | TypeScript |
| Build Tool | Vite 6 |
| Styling | Tailwind CSS v4 |
| Charts | Recharts |
| Machine Learning | Scikit-learn |
| Feature Extraction | TF-IDF |
| Classification | Logistic Regression |
| Data Processing | Pandas, NumPy |
| Email Parsing | Python email, BeautifulSoup4 |
| URL Inspection | urllib.parse, tldextract |
| Model Serialization | Joblib |
| Backend Testing | Pytest, HTTPX |
| Frontend Testing | Vitest, Testing Library |
| Version Control | Git and GitHub |
| Database Environment | Docker Desktop |

## 5. System Architecture

The application follows a modular client-server architecture.

```text
                React + TypeScript
                 Frontend Dashboard
                         |
                         | REST API
                         |
                    FastAPI Backend
                         |
             Authentication and RBAC
                         |
                  Email Ingestion
                         |
                Email Preprocessing
                         |
             +-----------+-----------+
             |                       |
       Rule-Based Engine         ML Inference
         12 Rules             TF-IDF + Logistic
             |                   Regression
             |                       |
             +-----------+-----------+
                         |
                  Risk Assessment
                         |
                 Analysis Repository
                         |
                    PostgreSQL
                         |
              Analysis and Audit Data
```

The backend handles authentication, email processing, detection, risk assessment, and persistence. The frontend provides the user interface for analysis, reporting, administration, and security awareness.

## 6. Repository Structure

The repository is organized into the following main areas:

```text
phishing-email-detection-and-awareness-dashboard/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── detection/
│   │   └── main.py
│   ├── alembic/
│   ├── tests/
│   ├── docker-compose.yml
│   ├── alembic.ini
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── data/
│   ├── synthetic/
│   ├── processed/
│   └── fixtures/
│
├── ml/
│   ├── tests/
│   ├── models/
│   ├── generate_dataset.py
│   ├── prepare_dataset.py
│   └── train_model.py
│
├── docs/
│   ├── ARCHITECTURE_AND_DATABASE.md
│   ├── DETECTION_AND_API.md
│   ├── AUTHENTICATION_AND_SECURITY.md
│   ├── DATASET_CARD.md
│   └── DELIVERY_CHECKLIST.md
│
├── .env.example
├── .gitignore
└── README.md
```

This is a high-level structural overview. Refer to the repository for the complete implementation and individual modules.

## 7. Prerequisites

Install the following before setting up the project:

- Windows 11 with PowerShell.
- Python 3.12 or newer.
- Node.js 20 or newer.
- npm 10 or newer.
- Git.
- Docker Desktop with Docker Compose.

Verify the installations:

```powershell
python --version
node --version
npm --version
git --version
docker --version
```

## 8. Installation and Configuration

Clone the repository:

```powershell
git clone https://github.com/Sanjay20-AS/phishing-email-detection-dashboard.git

cd phishing-email-detection-dashboard
```

### Backend environment

Create a Python virtual environment:

```powershell
cd backend

python -m venv .venv

.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

If your default Python installation is older than 3.12, use the full path to an appropriate Python executable when creating the environment.

### Environment configuration

Create the backend environment file using the provided example:

```powershell
Copy-Item .env.example .env
```

Place it in the configuration location expected by the backend application.

Configure the required database connection, JWT secret, and other environment-specific settings.

Never commit `.env` files or share actual credentials.

## 9. PostgreSQL Database Setup

The project uses PostgreSQL 16 through Docker Compose.

Start the database from the `backend/` directory:

```powershell
docker compose up -d
```

Check its status:

```powershell
docker compose ps
```

Ensure the PostgreSQL container is healthy before proceeding.

### Run database migrations

From the `backend/` directory, with the virtual environment activated:

```powershell
alembic upgrade head
```

Verify the current migration:

```powershell
alembic current
```

### Create the initial Admin account

```powershell
python -m app.cli create-admin
```

Follow the interactive prompts to create the initial administrator account.

Passwords are entered through the secure CLI prompt and are stored as Argon2 hashes.

There is no public registration endpoint. Administrators create Analyst accounts through the dashboard.

## 10. Starting the Application

### Start the backend

Open a PowerShell terminal:

```powershell
cd backend

.venv\Scripts\Activate.ps1

uvicorn app.main:app --reload
```

Default backend address:

`http://127.0.0.1:8000`

API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### Start the frontend

Open a second PowerShell terminal:

```powershell
cd frontend

npm install

npm run dev
```

Default frontend address:

`http://localhost:5173`

The frontend communicates with the FastAPI backend using the configured API base URL.

## 11. Authentication and User Roles

The application implements Role-Based Access Control with two roles.

| Feature | Admin | Analyst |
|---|---|---|
| Login | Yes | Yes |
| Dashboard | Yes | Yes |
| Email analysis | Yes | Yes |
| Analysis history | All permitted records | Own records |
| Analysis details | All permitted records | Own records |
| User management | Yes | No |
| Audit log viewer | Yes | No |
| Awareness Center | Yes | Yes |

### Authentication security

- Argon2 password hashing.
- HS256 JWT authentication.
- Database-backed user and role validation.
- Inactive account rejection.
- Protected API endpoints.
- Role-based authorization.
- Admin-controlled Analyst account creation.

JWT access tokens have a configurable expiration, with a 30-minute default.

Logout clears the frontend session, but issued stateless tokens remain valid until expiration.

## 12. Synthetic Dataset Generation

The project includes a deterministic synthetic email dataset containing 4,000 samples.

Dataset composition:

| Category | Samples |
|---|---:|
| Phishing | 2,400 |
| Benign | 1,600 |
| Total | 4,000 |

Phishing scenarios include credential phishing, account impersonation, payment fraud, delivery scams, and urgency-based attacks.

Benign scenarios include business, personal, and notification emails.

### Generate the dataset

Run from the project root:

```powershell
backend\.venv\Scripts\python.exe -m ml.generate_dataset
```

### Prepare the dataset

```powershell
backend\.venv\Scripts\python.exe -m ml.prepare_dataset
```

The preparation pipeline creates grouped train, validation, and test splits to prevent scenario leakage.

Generated processed datasets are excluded from Git.

Refer to `docs/DATASET_CARD.md` for dataset methodology, composition, and limitations.

## 13. Machine Learning Model

The project uses a supervised Machine Learning pipeline.

### Model architecture

- Feature extraction: TF-IDF Vectorizer.
- Classification: Logistic Regression.
- N-gram range: Unigrams and bigrams.
- Maximum features: 15,000.
- Model serialization: Joblib.

The model uses email subject and body text as classification features.

### Train the model

From the project root:

```powershell
backend\.venv\Scripts\python.exe -m ml.train_model
```

The training pipeline:

1. Loads the prepared training dataset.
2. Trains the TF-IDF and Logistic Regression pipeline.
3. Uses validation data for model configuration selection.
4. Evaluates the selected model on the hold-out test dataset.
5. Saves the trained model and metadata.

Model artifacts are stored under `ml/models/`.

### Model evaluation

The synthetic test dataset produced a reported test score of 1.00.

This result reflects the characteristics of the generated synthetic dataset and must not be interpreted as guaranteed real-world phishing detection accuracy.

## 14. Phishing Detection and Risk Assessment

The detection pipeline combines two independent detection approaches.

### Rule-based detection

The rule engine implements 12 detection rules across four categories:

- Sender indicators.
- URL indicators.
- Content indicators.
- Header indicators.

Rules identify suspicious patterns such as sender-domain inconsistencies, suspicious URL structures, urgent language, credential requests, and header anomalies.

### Machine Learning detection

The ML model generates a phishing probability between 0 and 1.

This probability is converted into an ML score between 0 and 100.

### Combined risk score

The final risk score uses the following provisional heuristic:

```text
Final Risk Score =
    (0.55 × Rule Risk Score)
    +
    (0.45 × ML Score)
```

The result is rounded and clamped to the range 0–100.

| Risk Score | Risk Level |
|---|---|
| 0–19 | LOW |
| 20–44 | MEDIUM |
| 45–74 | HIGH |
| 75–100 | CRITICAL |

Both rule-based findings and ML predictions are retained so that disagreement between the detection approaches remains visible.

The combined weights are provisional heuristic values, not statistically calibrated probabilities.

## 15. Email Analysis and Data Protection

The application supports two submission methods:

1. Manual email text submission.
2. `.eml` file upload.

The email ingestion pipeline supports MIME parsing, multipart emails, plain-text content, HTML extraction, encoded headers, and static URL extraction.

### Security precautions

- Email content is processed locally by the backend.
- Raw email bodies are not persisted.
- Complete `.eml` files are not retained.
- Attachments are not executed or persisted.
- URLs are inspected statically.
- External URLs are not visited.
- HTML scripts and styles are stripped during preprocessing.
- Extracted URLs are displayed as non-clickable text.
- Analysis metadata and detection results are stored in PostgreSQL.

The default email upload size limit is 2 MB.

The application is intended for safe local inspection and educational use, not as a production email gateway.

## 16. API Overview

All application endpoints are organized under `/api/v1`.

### Health

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/v1/health` | Public |

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/auth/login` | Public |
| GET | `/api/v1/auth/me` | Authenticated |
| POST | `/api/v1/auth/logout` | Authenticated |

### Email analysis

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/analysis/upload` | Authenticated |
| POST | `/api/v1/analysis/text` | Authenticated |
| GET | `/api/v1/analysis/` | Authenticated |
| GET | `/api/v1/analysis/stats` | Authenticated |
| GET | `/api/v1/analysis/{id}` | Authenticated |

Analysts can access their own analysis records. Administrators can access all permitted records.

### User management

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/users/` | Admin |
| GET | `/api/v1/users/` | Admin |
| GET | `/api/v1/users/{user_id}` | Admin |
| PATCH | `/api/v1/users/{user_id}/status` | Admin |

### Audit logs

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/v1/admin/audit-logs` | Admin |

For detailed request and response information, refer to the automatically generated Swagger documentation and `docs/DETECTION_AND_API.md`.

## 17. Testing and Quality Assurance

### Backend tests

Run from the `backend/` directory:

```powershell
pytest -v
```

### Dataset pipeline tests

Run from the project root:

```powershell
backend\.venv\Scripts\pytest.exe ml\tests\test_dataset_pipeline.py -v
```

### Frontend tests

Run from the `frontend/` directory:

```powershell
npm test
```

### TypeScript verification

```powershell
npm run typecheck
```

### Production build

```powershell
npm run build
```

### Verified project results

| Verification | Result |
|---|---|
| Backend automated tests | 39 passed |
| Frontend automated tests | 15 passed |
| TypeScript typecheck | Passed |
| Vite production build | Passed |
| Admin and Analyst interface verification | Passed |
| Manual email analysis | Passed |
| Security review | Passed |
| Technical documentation | Completed |

The automated database tests use isolated SQLite test databases. PostgreSQL migrations and application functionality were also verified separately during project testing.

## 18. Documentation

Additional technical documentation is available under `docs/`.

| Document | Description |
|---|---|
| `ARCHITECTURE_AND_DATABASE.md` | System architecture, component responsibilities, database design, and migrations |
| `DETECTION_AND_API.md` | Email processing, detection rules, ML methodology, risk assessment, and API overview |
| `AUTHENTICATION_AND_SECURITY.md` | Authentication, RBAC, and security design |
| `DATASET_CARD.md` | Synthetic dataset composition and preparation methodology |
| `DELIVERY_CHECKLIST.md` | Manual QA, screenshot checklist, known limitations, and future enhancements |

## 19. Known Limitations

- The ML model was evaluated on a synthetic dataset and requires further evaluation on representative real-world labeled email data.
- The combined rule and ML risk weights are provisional heuristics.
- Stateless JWT logout does not revoke issued tokens before expiration.
- History search and filters operate on the currently loaded page.
- Audit log event filtering operates on the currently loaded page.
- The application does not send, receive, or monitor live email.
- URLs are inspected offline and are not checked against live threat intelligence services.

These limitations are documented to ensure that the application's capabilities are represented accurately.

## 20. Future Enhancements

Potential future improvements include:

- Evaluation on larger and more diverse labeled email datasets.
- Probability calibration and improved risk-score validation.
- Server-side search and advanced filtering.
- Token revocation and refresh-token support.
- Additional detection rules and explainability features.
- Integration with trusted threat-intelligence sources.
- More comprehensive browser-based frontend integration testing.
- Expanded reporting and analysis export capabilities.

These are future enhancements and are not represented as implemented features.

## 21. Security and Responsible Use

This project is developed for cybersecurity education, defensive security research, and portfolio demonstration.

All testing should be conducted using authorized systems and synthetic or otherwise authorized email samples.

The application does not execute attachments, visit suspicious URLs, send phishing emails, or interact with unauthorized external systems.

Never commit real credentials, environment secrets, passwords, or sensitive email content to the repository.

## 22. Author and Repository

**GitHub Repository:**

[Phishing Email Detection & Awareness Dashboard](https://github.com/Sanjay20-AS/phishing-email-detection-dashboard)

**Project Type:** Full-stack Cybersecurity / Machine Learning Project

**Development Environment:** Windows 11, Python, React, FastAPI, PostgreSQL, and Docker Desktop

---

**Project Status: Completed**

A locally executable phishing email detection and awareness platform featuring authentication, role-based access control, rule-based detection, Machine Learning inference, risk assessment, PostgreSQL persistence, analysis history, administration, and security awareness.