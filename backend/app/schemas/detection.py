from typing import Literal

from pydantic import BaseModel, Field

SeverityLevel = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
RuleCategory = Literal["SENDER", "URL", "CONTENT", "HEADER"]
AgreementStatus = Literal[
    "AGREE_PHISHING",
    "AGREE_BENIGN",
    "DISAGREE_RULE_HIGHER",
    "DISAGREE_ML_HIGHER",
    "ML_UNAVAILABLE",
]


class RuleIndicator(BaseModel):
    """Structured indicator emitted by a single detection rule."""

    rule_id: str
    category: RuleCategory
    title: str
    description: str
    severity: SeverityLevel
    evidence: str
    confidence: float = Field(ge=0.0, le=1.0)


class RuleDetectionResult(BaseModel):
    """Aggregated output from the rule engine."""

    indicators: list[RuleIndicator] = Field(default_factory=list)
    total_indicators: int = 0
    categories_triggered: list[RuleCategory] = Field(default_factory=list)


class RiskAssessmentResult(BaseModel):
    """Centralized weighted risk assessment derived from rule indicators."""

    risk_score: int = Field(ge=0, le=100)
    risk_level: SeverityLevel
    explanation: str
    indicator_count: int = 0
    category_breakdown: dict[str, int] = Field(default_factory=dict)
    indicators: list[RuleIndicator] = Field(default_factory=list)


class MLPredictionResult(BaseModel):
    """Output from the offline TF-IDF + LogisticRegression inference service."""

    available: bool = True
    predicted_label: Literal[0, 1] | None = None
    predicted_class: Literal["benign", "phishing"] | None = None
    phishing_probability: float | None = Field(default=None, ge=0.0, le=1.0)
    model_version: str = "unavailable"
    error_reason: str | None = None


class CombinedRiskAssessmentResult(BaseModel):
    """Integrated risk assessment combining rule-based findings and ML prediction."""

    rule_risk_score: int = Field(ge=0, le=100)
    rule_risk_level: SeverityLevel
    rule_indicators: list[RuleIndicator] = Field(default_factory=list)
    rule_category_breakdown: dict[str, int] = Field(default_factory=dict)
    ml_prediction: MLPredictionResult
    final_risk_score: int = Field(ge=0, le=100)
    final_risk_level: SeverityLevel
    agreement_status: AgreementStatus
    explanation: str
