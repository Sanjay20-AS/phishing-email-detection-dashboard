from typing import Literal

from pydantic import BaseModel, Field

SeverityLevel = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
RuleCategory = Literal["SENDER", "URL", "CONTENT", "HEADER"]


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
