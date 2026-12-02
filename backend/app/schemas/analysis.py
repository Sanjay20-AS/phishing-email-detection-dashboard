from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.detection import CombinedRiskAssessmentResult


class ManualEmailRequest(BaseModel):
    """Schema for manual email text submission."""

    sender: str = Field(min_length=3, max_length=320)
    recipient: str | None = Field(default=None, max_length=320)
    subject: str = Field(min_length=1, max_length=500)
    body: str = Field(min_length=1, max_length=200_000)
    html_body: str | None = Field(default=None, max_length=200_000)


class ExtractedUrlFeature(BaseModel):
    """Offline-extracted URL metadata without any network or DNS calls."""

    url: str
    scheme: str
    hostname: str | None = None
    domain: str | None = None
    is_ip_address: bool = False
    has_suspicious_structure: bool = False
    suspicious_reasons: list[str] = Field(default_factory=list)


class EmailMetadata(BaseModel):
    """Metadata extracted from an uploaded or manually submitted email."""

    sender: str
    sender_display_name: str | None = None
    recipient: str | None = None
    reply_to: str | None = None
    return_path: str | None = None
    subject: str
    has_html: bool = False
    attachment_count: int = 0
    content_type: str = "text/plain"


class PreprocessedFeatures(BaseModel):
    """Normalized text and offline-extracted features for downstream analysis."""

    normalized_text: str
    urls: list[ExtractedUrlFeature] = Field(default_factory=list)
    url_count: int = 0
    sender_domain: str | None = None


class EmailAnalysisIngestionResponse(BaseModel):
    """Response returned after email ingestion, preprocessing, detection, and persistence."""

    status: Literal["processed"] = "processed"
    analysis_id: int | None = None
    email_metadata: EmailMetadata
    features: PreprocessedFeatures
    risk_assessment: CombinedRiskAssessmentResult | None = None
    message: str = "Email parsed successfully"


class AnalysisSummaryItem(BaseModel):
    """Summary item for paginated analysis history."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    sender_email: str
    sender_display_name: str | None = None
    subject: str
    submission_method: str
    rule_risk_score: int
    rule_risk_level: str
    ml_predicted_label: int | None = None
    ml_phishing_probability: float | None = None
    final_risk_score: int
    final_risk_level: str
    agreement_status: str
    model_version: str
    created_at: datetime


class PaginatedAnalysisHistoryResponse(BaseModel):
    """Paginated analysis history response."""

    items: list[AnalysisSummaryItem]
    total: int
    page: int
    page_size: int


class IndicatorDetailItem(BaseModel):
    """Persisted indicator detail."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_id: str
    indicator_type: str
    title: str
    description: str
    severity: str
    evidence: str


class AnalysisDetailResponse(AnalysisSummaryItem):
    """Detailed analysis record including persisted indicators and JSON results."""

    indicators: list[IndicatorDetailItem] = Field(default_factory=list)
    rule_engine_result: dict[str, Any] | None = None
    ml_result: dict[str, Any] | None = None
    combined_decision: dict[str, Any] | None = None


class AnalysisStatsResponse(BaseModel):
    """Aggregated analysis statistics scoped by user role."""

    total_analyses: int
    average_risk_score: float
    risk_level_counts: dict[str, int]
    ml_phishing_count: int
