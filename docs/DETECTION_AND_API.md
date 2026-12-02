# Detection Engine, ML Pipeline & API Reference

## 1. Email Parsing & Preprocessing
- **Offline parsing:** Python `email.parser.BytesParser` (`policy.default`) handles plain-text, HTML, multipart MIME, and RFC 2047 encoded headers in memory.
- **Safe HTML & URLs:** `html.parser.HTMLParser` strips `<script>`/`<style>` without executing scripts or loading remote resources. `urllib.parse.urlsplit` + offline `tldextract` (`suffix_list_urls=()`) extract URLs and flag IP hosts, punycode, `@` userinfo, non-standard ports, and excessive subdomains without DNS or HTTP calls.

## 2. Rule-Based Detection (12 Rules)
- **Sender (`SND_001`–`SND_002`):** Display-name domain spoofing; punycode/hyphen/numeric-heavy domain structure.
- **URL (`URL_001`–`URL_004`):** IP-address URLs; structural obfuscation; excessive subdomains; contextual sender-vs-link domain mismatch.
- **Content (`CNT_001`–`CNT_004`):** Contextual combinations of credential/MFA + urgency, suspension threats + immediate action, invoice/wire + pressure, parcel/delivery + fee/address demands.
- **Header (`HDR_001`–`HDR_002`):** `Reply-To` and `Return-Path` domain mismatches (missing optional headers never trigger).

## 3. ML Pipeline & Combined Risk Scoring
- **Model:** `TfidfVectorizer(ngram_range=(1, 2), max_features=15000, sublinear_tf=True, stop_words="english")` + `LogisticRegression(C=0.5, class_weight="balanced")`.
- **Features:** `subject` + `body` only (zero target/scenario leakage).
- **Synthetic Evaluation (`test.csv`, 597 samples):** `1.00` accuracy/precision/recall/F1/ROC-AUC/PR-AUC due to clean synthetic template separation; this does **not** guarantee real-world inbox performance.
- **Combined Formula:** `round(0.55 * rule_risk_score + 0.45 * round(phishing_probability * 100))` clamped to `[0, 100]` (provisional heuristic weights). Thresholds: `0–19 LOW`, `20–44 MEDIUM`, `45–74 HIGH`, `75–100 CRITICAL`.
- **Disagreement & Fallback:** Preserves `agreement_status` (`AGREE_PHISHING`, `AGREE_BENIGN`, `DISAGREE_RULE_HIGHER`, `DISAGREE_ML_HIGHER`, `ML_UNAVAILABLE`).

## 4. API Endpoint Summary (`/api/v1`)

| Group | Endpoint | Permission | Purpose |
| --- | --- | --- | --- |
| Health | `GET /health` | Public | Application runtime health |
| Auth | `POST /auth/login`, `GET /auth/me`, `POST /auth/logout` | Public / Auth | HS256 JWT login, profile, stateless logout |
| Analysis | `POST /analysis/upload`, `POST /analysis/text` | Auth | Run full pipeline & persist metadata |
| History | `GET /analysis/`, `GET /analysis/{id}`, `GET /analysis/stats` | Auth (Scoped) | Paginated history, detail, stats |
| Admin Users | `GET /users/`, `POST /users/`, `GET /users/{id}`, `PATCH /users/{id}/status` | Admin | Analyst provisioning & status |
| Admin Audit | `GET /admin/audit-logs` | Admin | Read-only security audit logs |

Interactive OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs`.
