# Project Delivery, Manual QA & Screenshot Checklist

## 1. Documentation Index
- [README.md](../README.md) — Project overview, Windows 11 setup, commands, and troubleshooting.
- [ARCHITECTURE_AND_DATABASE.md](ARCHITECTURE_AND_DATABASE.md) — System architecture, ER diagram, and Alembic migrations.
- [DETECTION_AND_API.md](DETECTION_AND_API.md) — Parsing, rules, ML pipeline, risk scoring, and API summary.
- [AUTHENTICATION_AND_SECURITY.md](AUTHENTICATION_AND_SECURITY.md) — Argon2, PyJWT, RBAC, audit logging, and stateless logout.
- [DATASET_CARD.md](DATASET_CARD.md) — Synthetic 4,000-sample dataset specification and limitations.

## 2. Manual QA Checklist (Project Owner)
1. **Admin Login:** Sign in at `/login` with your CLI-created Admin account; verify 6 sidebar links.
2. **Analyst Login:** Sign in with an Analyst account; verify 4 sidebar links (no User Management or Audit Logs).
3. **Role Restrictions:** As Analyst, navigate to `/users` and `/audit-logs` and confirm `/unauthorized` (403) is shown.
4. **Manual Email Analysis:** Submit a synthetic `.test` phishing email and a benign email at `/analysis`; verify distinct Rule Score, ML Probability, Combined Score, and Indicators.
5. **`.eml` Upload Analysis:** Upload a `.eml` file; verify metadata-only processing and result rendering.
6. **Invalid/Oversized Upload:** Attempt a `.txt` file or >2 MB file and confirm graceful error handling.
7. **History & Detail:** Verify `/history` pagination/filters and `/history/{id}` detail view; confirm Analyst cannot view another user's ID.
8. **Dashboard:** Verify `/dashboard` stats and Recharts visualizations match recorded analyses.
9. **User Management:** As Admin, create an Analyst account and toggle active/inactive status.
10. **Audit Logs:** As Admin, verify `LOGIN_SUCCESS`, `EMAIL_ANALYZED`, and `ANALYST_CREATED` appear in `/audit-logs`.
11. **Awareness Center:** Verify `/awareness` renders synthetic `.test` examples and guidance.

## 3. Screenshot Checklist
Capture local screenshots (using synthetic `.test` data only) for:
- [ ] Login page (`/login`)
- [ ] Admin dashboard (`/dashboard`)
- [ ] Analyst dashboard (`/dashboard`)
- [ ] Email analysis result (`/analysis`)
- [ ] Analysis history (`/history`)
- [ ] Admin user management (`/users`)
- [ ] Security audit logs (`/audit-logs`)
- [ ] Awareness Center (`/awareness`)

## 4. Known Limitations & Future Enhancements
- **Limitations:** Synthetic training data (`1.00` test metrics do not guarantee real-world accuracy); provisional `0.55/0.45` heuristic weights; stateless JWT logout (tokens remain valid until `exp`); current-page client-side filtering on `/history` and `/audit-logs`.
- **Future Enhancements:** Real-world labeled corpus evaluation, probability calibration, refresh-token/blacklist support, and server-side search/date filtering.
