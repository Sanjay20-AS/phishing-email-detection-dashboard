from collections import defaultdict

from app.detection.rule_engine import RuleEngine
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import (
    AgreementStatus,
    CombinedRiskAssessmentResult,
    MLPredictionResult,
    RiskAssessmentResult,
    RuleDetectionResult,
    SeverityLevel,
)

SEVERITY_WEIGHTS: dict[SeverityLevel, int] = {
    "LOW": 8,
    "MEDIUM": 18,
    "HIGH": 30,
    "CRITICAL": 45,
}

CATEGORY_SCORE_CAPS: dict[str, int] = {
    "SENDER": 35,
    "URL": 45,
    "CONTENT": 45,
    "HEADER": 30,
}

RISK_THRESHOLDS: tuple[tuple[int, SeverityLevel], ...] = (
    (75, "CRITICAL"),
    (45, "HIGH"),
    (20, "MEDIUM"),
    (0, "LOW"),
)

RULE_WEIGHT = 0.55
ML_WEIGHT = 0.45


def classify_risk_score(score: int) -> SeverityLevel:
    """Map a normalized [0, 100] risk score to a risk classification level."""
    clamped = max(0, min(100, score))
    for threshold, level in RISK_THRESHOLDS:
        if clamped >= threshold:
            return level
    return "LOW"


def assess_risk(detection_result: RuleDetectionResult) -> RiskAssessmentResult:
    """Compute a bounded, explainable risk score from rule indicators."""
    if not detection_result.indicators:
        return RiskAssessmentResult(
            risk_score=0,
            risk_level="LOW",
            explanation="No rule-based phishing indicators were triggered.",
            indicator_count=0,
            category_breakdown={},
            indicators=[],
        )

    raw_by_category: dict[str, int] = defaultdict(int)
    for indicator in detection_result.indicators:
        raw_by_category[indicator.category] += SEVERITY_WEIGHTS[indicator.severity]

    capped_breakdown: dict[str, int] = {}
    for category, raw_score in raw_by_category.items():
        cap = CATEGORY_SCORE_CAPS.get(category, 40)
        capped_breakdown[category] = min(raw_score, cap)

    total_score = min(100, max(0, sum(capped_breakdown.values())))
    risk_level = classify_risk_score(total_score)

    top_titles = ", ".join(ind.title for ind in detection_result.indicators[:3])
    explanation = (
        f"Assigned {risk_level} risk (score {total_score}/100) based on "
        f"{len(detection_result.indicators)} indicator(s) across "
        f"{', '.join(capped_breakdown.keys())}: {top_titles}."
    )

    return RiskAssessmentResult(
        risk_score=total_score,
        risk_level=risk_level,
        explanation=explanation,
        indicator_count=len(detection_result.indicators),
        category_breakdown=capped_breakdown,
        indicators=detection_result.indicators,
    )


def analyze_email_rules(
    email_metadata: EmailMetadata,
    features: PreprocessedFeatures,
    *,
    engine: RuleEngine | None = None,
) -> RiskAssessmentResult:
    """Run rule engine on Milestone 4.1 output and score rule-based risk."""
    active_engine = engine or RuleEngine()
    detection_result = active_engine.evaluate(email_metadata, features)
    return assess_risk(detection_result)


def combine_risk_assessment(
    rule_assessment: RiskAssessmentResult,
    ml_prediction: MLPredictionResult,
) -> CombinedRiskAssessmentResult:
    """Combine rule-based risk and ML prediction deterministically without discarding either."""
    if not ml_prediction.available or ml_prediction.phishing_probability is None:
        return CombinedRiskAssessmentResult(
            rule_risk_score=rule_assessment.risk_score,
            rule_risk_level=rule_assessment.risk_level,
            rule_indicators=rule_assessment.indicators,
            rule_category_breakdown=rule_assessment.category_breakdown,
            ml_prediction=ml_prediction,
            final_risk_score=rule_assessment.risk_score,
            final_risk_level=rule_assessment.risk_level,
            agreement_status="ML_UNAVAILABLE",
            explanation=(
                f"{rule_assessment.explanation} "
                f"ML prediction unavailable ({ml_prediction.error_reason}); "
                f"final risk reflects rule-based assessment."
            ),
        )

    ml_score = round(ml_prediction.phishing_probability * 100)
    final_score = min(
        100,
        max(0, round(RULE_WEIGHT * rule_assessment.risk_score + ML_WEIGHT * ml_score)),
    )
    final_level = classify_risk_score(final_score)

    rule_flagged = rule_assessment.risk_score >= 45
    ml_flagged = ml_prediction.predicted_label == 1

    if rule_flagged and ml_flagged:
        agreement: AgreementStatus = "AGREE_PHISHING"
    elif not rule_flagged and not ml_flagged:
        agreement = "AGREE_BENIGN"
    elif rule_flagged and not ml_flagged:
        agreement = "DISAGREE_RULE_HIGHER"
    else:
        agreement = "DISAGREE_ML_HIGHER"

    explanation = (
        f"Final {final_level} risk (score {final_score}/100) combining "
        f"rule score {rule_assessment.risk_score}/100 ({rule_assessment.risk_level}) "
        f"and ML phishing probability {ml_prediction.phishing_probability:.2f} "
        f"({ml_prediction.predicted_class}). Agreement: {agreement}."
    )

    return CombinedRiskAssessmentResult(
        rule_risk_score=rule_assessment.risk_score,
        rule_risk_level=rule_assessment.risk_level,
        rule_indicators=rule_assessment.indicators,
        rule_category_breakdown=rule_assessment.category_breakdown,
        ml_prediction=ml_prediction,
        final_risk_score=final_score,
        final_risk_level=final_level,
        agreement_status=agreement,
        explanation=explanation,
    )
