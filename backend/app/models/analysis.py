from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class EmailAnalysis(Base):
    """Metadata-only record of an analyzed email (no raw body or .eml stored)."""

    __tablename__ = "email_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sender_email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    sender_display_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    submission_method: Mapped[str] = mapped_column(String(16), nullable=False)

    rule_risk_score: Mapped[int] = mapped_column(Integer, nullable=False)
    rule_risk_level: Mapped[str] = mapped_column(String(16), nullable=False)
    ml_predicted_label: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ml_phishing_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_risk_score: Mapped[int] = mapped_column(Integer, nullable=False)
    final_risk_level: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    agreement_status: Mapped[str] = mapped_column(String(32), nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )

    indicators: Mapped[list["DetectionIndicator"]] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
    )
    result_detail: Mapped["AnalysisResult | None"] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
        uselist=False,
    )


class DetectionIndicator(Base):
    """Persisted rule-based detection indicator for an email analysis."""

    __tablename__ = "detection_indicators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("email_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rule_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    indicator_type: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    evidence: Mapped[str] = mapped_column(Text, nullable=False)

    analysis: Mapped[EmailAnalysis] = relationship(back_populates="indicators")


class AnalysisResult(Base):
    """Structured JSON summary of rule engine, ML prediction, and combined decision."""

    __tablename__ = "analysis_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("email_analyses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    rule_engine_result: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    ml_result: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    combined_decision: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    analysis: Mapped[EmailAnalysis] = relationship(back_populates="result_detail")
