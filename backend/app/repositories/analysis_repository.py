from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.analysis import AnalysisResult, DetectionIndicator, EmailAnalysis
from app.schemas.analysis import EmailMetadata
from app.schemas.detection import CombinedRiskAssessmentResult


class AnalysisRepository:
    """Database access methods for metadata-only email analysis records."""

    @staticmethod
    def create_analysis(
        db: Session,
        *,
        user_id: int,
        email_metadata: EmailMetadata,
        submission_method: str,
        combined: CombinedRiskAssessmentResult,
    ) -> EmailAnalysis:
        analysis = EmailAnalysis(
            user_id=user_id,
            sender_email=email_metadata.sender,
            sender_display_name=email_metadata.sender_display_name,
            subject=email_metadata.subject,
            submission_method=submission_method,
            rule_risk_score=combined.rule_risk_score,
            rule_risk_level=combined.rule_risk_level,
            ml_predicted_label=combined.ml_prediction.predicted_label,
            ml_phishing_probability=combined.ml_prediction.phishing_probability,
            final_risk_score=combined.final_risk_score,
            final_risk_level=combined.final_risk_level,
            agreement_status=combined.agreement_status,
            model_version=combined.ml_prediction.model_version,
        )
        db.add(analysis)
        db.flush()

        for ind in combined.rule_indicators:
            db.add(
                DetectionIndicator(
                    analysis_id=analysis.id,
                    rule_id=ind.rule_id,
                    indicator_type=ind.category,
                    title=ind.title,
                    description=ind.description,
                    severity=ind.severity,
                    evidence=ind.evidence,
                )
            )

        db.add(
            AnalysisResult(
                analysis_id=analysis.id,
                rule_engine_result={
                    "rule_risk_score": combined.rule_risk_score,
                    "rule_risk_level": combined.rule_risk_level,
                    "category_breakdown": combined.rule_category_breakdown,
                    "indicator_count": len(combined.rule_indicators),
                },
                ml_result=combined.ml_prediction.model_dump(),
                combined_decision={
                    "final_risk_score": combined.final_risk_score,
                    "final_risk_level": combined.final_risk_level,
                    "agreement_status": combined.agreement_status,
                    "explanation": combined.explanation,
                },
                model_version=combined.ml_prediction.model_version,
            )
        )
        db.flush()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def list_paginated(
        db: Session,
        *,
        user_id: int | None,
        page: int,
        page_size: int,
    ) -> tuple[list[EmailAnalysis], int]:
        base_stmt = select(EmailAnalysis)
        count_stmt = select(func.count()).select_from(EmailAnalysis)
        if user_id is not None:
            base_stmt = base_stmt.where(EmailAnalysis.user_id == user_id)
            count_stmt = count_stmt.where(EmailAnalysis.user_id == user_id)

        total = int(db.scalar(count_stmt) or 0)
        offset = (page - 1) * page_size
        stmt = (
            base_stmt.order_by(EmailAnalysis.created_at.desc(), EmailAnalysis.id.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.scalars(stmt).all())
        return items, total

    @staticmethod
    def get_by_id(db: Session, analysis_id: int) -> EmailAnalysis | None:
        stmt = (
            select(EmailAnalysis)
            .options(
                joinedload(EmailAnalysis.indicators),
                joinedload(EmailAnalysis.result_detail),
            )
            .where(EmailAnalysis.id == analysis_id)
        )
        return db.execute(stmt).unique().scalar_one_or_none()

    @staticmethod
    def get_stats(db: Session, *, user_id: int | None) -> dict[str, object]:
        base_filter = (
            [EmailAnalysis.user_id == user_id] if user_id is not None else []
        )
        total = int(
            db.scalar(select(func.count()).select_from(EmailAnalysis).where(*base_filter)) or 0
        )
        avg_score = db.scalar(
            select(func.avg(EmailAnalysis.final_risk_score)).where(*base_filter)
        )
        level_rows = db.execute(
            select(EmailAnalysis.final_risk_level, func.count())
            .where(*base_filter)
            .group_by(EmailAnalysis.final_risk_level)
        ).all()
        ml_phishing = int(
            db.scalar(
                select(func.count())
                .select_from(EmailAnalysis)
                .where(*base_filter, EmailAnalysis.ml_predicted_label == 1)
            )
            or 0
        )

        return {
            "total_analyses": total,
            "average_risk_score": round(float(avg_score), 2) if avg_score is not None else 0.0,
            "risk_level_counts": {str(level): int(cnt) for level, cnt in level_rows},
            "ml_phishing_count": ml_phishing,
        }
