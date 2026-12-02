from typing import Literal

from pydantic import BaseModel, Field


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
    """Response returned after email ingestion and preprocessing."""

    status: Literal["processed"] = "processed"
    email_metadata: EmailMetadata
    features: PreprocessedFeatures
    message: str = "Email parsed successfully"
