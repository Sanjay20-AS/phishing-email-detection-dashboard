from app.schemas.analysis import EmailMetadata
from app.schemas.detection import RuleDetectionResult, RuleIndicator
from app.services.preprocessing_service import preprocess_email_content
from app.services.risk_assessment_service import (
    analyze_email_rules,
    assess_risk,
    classify_risk_score,
)


def test_risk_assessment_zero_indicators() -> None:
    result = assess_risk(RuleDetectionResult())
    assert result.risk_score == 0
    assert result.risk_level == "LOW"
    assert result.indicator_count == 0
    assert "No rule-based phishing indicators" in result.explanation


def test_risk_assessment_category_capping_and_bounds() -> None:
    # 6 LOW indicators in URL (6 * 8 = 48) should be capped at URL cap (45)
    indicators = [
        RuleIndicator(
            rule_id=f"URL_TEST_{i}",
            category="URL",
            title=f"Low URL {i}",
            description="Test",
            severity="LOW",
            evidence="test",
            confidence=0.5,
        )
        for i in range(6)
    ]
    result = assess_risk(
        RuleDetectionResult(
            indicators=indicators,
            total_indicators=6,
            categories_triggered=["URL"],
        )
    )
    assert result.category_breakdown["URL"] == 45
    assert result.risk_score == 45
    assert result.risk_level == "HIGH"
    assert result.indicator_count == 6


def test_risk_classification_thresholds() -> None:
    assert classify_risk_score(-5) == "LOW"
    assert classify_risk_score(19) == "LOW"
    assert classify_risk_score(20) == "MEDIUM"
    assert classify_risk_score(44) == "MEDIUM"
    assert classify_risk_score(45) == "HIGH"
    assert classify_risk_score(74) == "HIGH"
    assert classify_risk_score(75) == "CRITICAL"
    assert classify_risk_score(150) == "CRITICAL"


def test_analyze_email_rules_end_to_end() -> None:
    meta = EmailMetadata(
        sender="billing@ap-invoices.test",
        reply_to="remit@external-drop.test",
        subject="Overdue Invoice REF-901",
    )
    features = preprocess_email_content(
        sender=meta.sender,
        subject=meta.subject,
        plain_text="Your invoice is past-due. Settle immediately at http://192.0.2.20/pay",
    )
    assessment = analyze_email_rules(meta, features)
    assert assessment.risk_score == 66
    assert assessment.risk_level == "HIGH"
    assert assessment.indicator_count == 3
    assert "Assigned HIGH risk (score 66/100)" in assessment.explanation

    # Deterministic scoring: repeated evaluation produces identical output
    assessment_repeat = analyze_email_rules(meta, features)
    assert assessment_repeat == assessment
