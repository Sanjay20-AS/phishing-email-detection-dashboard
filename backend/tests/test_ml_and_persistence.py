from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.analysis import AnalysisResult, DetectionIndicator, EmailAnalysis
from app.models.audit_log import AuditEventType, AuditLog
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.detection import MLPredictionResult, RiskAssessmentResult
from app.services.ml_prediction_service import (
    MLPredictionService,
    get_ml_prediction_service,
)
from app.services.risk_assessment_service import combine_risk_assessment


def _login_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_ml_prediction_service_loads_artifact_and_handles_missing(tmp_path: Path) -> None:
    svc = get_ml_prediction_service()
    phish = svc.predict(
        "Urgent: Verify your CorpMail password within 4 hours at https://auth-portal.test/verify"
    )
    assert phish.available is True
    assert phish.predicted_label == 1
    assert phish.predicted_class == "phishing"
    assert phish.phishing_probability is not None and phish.phishing_probability >= 0.5
    assert phish.model_version == "1.0.0"

    # Deterministic repeat
    assert svc.predict(
        "Urgent: Verify your CorpMail password within 4 hours at https://auth-portal.test/verify"
    ) == phish

    # Empty input
    empty = svc.predict("   ")
    assert empty.available is False

    # Missing artifact
    missing_svc = MLPredictionService(
        model_path=tmp_path / "missing.joblib",
        metadata_path=tmp_path / "missing.json",
    )
    res = missing_svc.predict("Some email text")
    assert res.available is False
    assert res.model_version == "unavailable"


def test_combine_risk_assessment_agreement_disagreement_and_unavailable() -> None:
    high_rule = RiskAssessmentResult(
        risk_score=66,
        risk_level="HIGH",
        explanation="Rule flags.",
        indicator_count=3,
        category_breakdown={"URL": 30, "CONTENT": 18, "HEADER": 18},
        indicators=[],
    )
    low_rule = RiskAssessmentResult(
        risk_score=0,
        risk_level="LOW",
        explanation="No rules.",
        indicator_count=0,
        category_breakdown={},
        indicators=[],
    )

    ml_phish = MLPredictionResult(
        available=True,
        predicted_label=1,
        predicted_class="phishing",
        phishing_probability=0.90,
        model_version="1.0.0",
    )
    ml_benign = MLPredictionResult(
        available=True,
        predicted_label=0,
        predicted_class="benign",
        phishing_probability=0.10,
        model_version="1.0.0",
    )
    ml_down = MLPredictionResult(available=False, error_reason="Missing")

    agree_phish = combine_risk_assessment(high_rule, ml_phish)
    assert agree_phish.agreement_status == "AGREE_PHISHING"
    assert 0 <= agree_phish.final_risk_score <= 100

    disagree_rule = combine_risk_assessment(high_rule, ml_benign)
    assert disagree_rule.agreement_status == "DISAGREE_RULE_HIGHER"

    disagree_ml = combine_risk_assessment(low_rule, ml_phish)
    assert disagree_ml.agreement_status == "DISAGREE_ML_HIGHER"

    unavailable = combine_risk_assessment(high_rule, ml_down)
    assert unavailable.agreement_status == "ML_UNAVAILABLE"
    assert unavailable.final_risk_score == 66


def test_full_analysis_persistence_history_stats_and_ownership(
    client: TestClient,
    db_session: Session,
    admin_user: User,
    analyst_user: User,
) -> None:
    other_analyst = UserRepository.create(
        db_session,
        username="analyst_two",
        email="analyst2@example.com",
        password_hash=hash_password("AnalystTwoPass123!"),
        role=UserRole.ANALYST,
        is_active=True,
    )
    db_session.commit()

    analyst_headers = _login_headers(client, analyst_user.username, "AnalystStrongPass123!")
    other_headers = _login_headers(client, other_analyst.username, "AnalystTwoPass123!")
    admin_headers = _login_headers(client, admin_user.username, "AdminStrongPass123!")

    secret_body_marker = "UNIQUE_RAW_BODY_SHOULD_NOT_BE_PERSISTED"
    res = client.post(
        "/api/v1/analysis/text",
        headers=analyst_headers,
        json={
            "sender": "billing@ap-invoices.test",
            "subject": "Overdue Invoice REF-901",
            "body": f"{secret_body_marker} Settle immediately at http://192.0.2.20/pay",
        },
    )
    assert res.status_code == 200
    payload = res.json()
    analysis_id = payload["analysis_id"]
    assert analysis_id is not None
    assert payload["risk_assessment"]["final_risk_score"] >= 45

    # Verify DB persistence & metadata-only storage
    db_record = db_session.get(EmailAnalysis, analysis_id)
    assert db_record is not None
    assert db_record.user_id == analyst_user.id
    assert not hasattr(db_record, "raw_body")
    assert db_session.scalar(
        select(AnalysisResult).where(AnalysisResult.analysis_id == analysis_id)
    ) is not None
    indicators = list(
        db_session.scalars(
            select(DetectionIndicator).where(DetectionIndicator.analysis_id == analysis_id)
        ).all()
    )
    assert len(indicators) >= 2

    # Audit log recorded without raw body
    audit = db_session.scalar(
        select(AuditLog).where(AuditLog.event_type == AuditEventType.EMAIL_ANALYZED)
    )
    assert audit is not None
    assert secret_body_marker not in str(audit.event_metadata)

    # Ownership enforcement (IDOR protection)
    assert client.get(f"/api/v1/analysis/{analysis_id}").status_code == 401
    assert client.get(f"/api/v1/analysis/{analysis_id}", headers=other_headers).status_code == 403
    assert client.get(f"/api/v1/analysis/{analysis_id}", headers=analyst_headers).status_code == 200
    assert client.get(f"/api/v1/analysis/{analysis_id}", headers=admin_headers).status_code == 200

    # History & stats scoping
    assert client.get("/api/v1/analysis/", headers=other_headers).json()["total"] == 0
    assert client.get("/api/v1/analysis/", headers=analyst_headers).json()["total"] == 1
    assert client.get("/api/v1/analysis/", headers=admin_headers).json()["total"] == 1
    assert client.get("/api/v1/analysis/stats", headers=other_headers).json()["total_analyses"] == 0
    assert client.get("/api/v1/analysis/stats", headers=admin_headers).json()["total_analyses"] == 1
