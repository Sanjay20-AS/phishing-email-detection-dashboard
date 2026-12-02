from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.dependencies import get_client_ip, get_current_user
from app.db.session import get_db
from app.models.audit_log import AuditEventType
from app.models.user import User, UserRole
from app.repositories.analysis_repository import AnalysisRepository
from app.schemas.analysis import (
    AnalysisDetailResponse,
    AnalysisStatsResponse,
    AnalysisSummaryItem,
    EmailAnalysisIngestionResponse,
    IndicatorDetailItem,
    ManualEmailRequest,
    PaginatedAnalysisHistoryResponse,
)
from app.services.audit_service import record_audit_event
from app.services.email_ingestion_service import parse_eml_bytes, process_manual_email
from app.services.ml_prediction_service import get_ml_prediction_service
from app.services.risk_assessment_service import (
    analyze_email_rules,
    combine_risk_assessment,
)

router = APIRouter(prefix="/analysis", tags=["Email Analysis"])

_ALLOWED_MIME_TYPES = frozenset(
    {"", "message/rfc822", "application/octet-stream", "text/plain"}
)


def _execute_and_persist_analysis(
    *,
    db: Session,
    current_user: User,
    ingested: EmailAnalysisIngestionResponse,
    submission_method: str,
    ip_address: str | None,
) -> EmailAnalysisIngestionResponse:
    rule_assessment = analyze_email_rules(ingested.email_metadata, ingested.features)
    ml_prediction = get_ml_prediction_service().predict(ingested.features.normalized_text)
    combined = combine_risk_assessment(rule_assessment, ml_prediction)

    try:
        record = AnalysisRepository.create_analysis(
            db,
            user_id=current_user.id,
            email_metadata=ingested.email_metadata,
            submission_method=submission_method,
            combined=combined,
        )
        record_audit_event(
            db,
            event_type=AuditEventType.EMAIL_ANALYZED,
            user_id=current_user.id,
            ip_address=ip_address,
            metadata={
                "analysis_id": record.id,
                "submission_method": submission_method,
                "final_risk_level": combined.final_risk_level,
            },
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist email analysis.",
        ) from exc

    ingested.analysis_id = record.id
    ingested.risk_assessment = combined
    return ingested


@router.post(
    "/upload",
    response_model=EmailAnalysisIngestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload, analyze, and persist metadata for a .eml email file",
)
async def upload_eml_file(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> EmailAnalysisIngestionResponse:
    """Validate, parse, analyze, and persist metadata for an uploaded .eml file."""
    filename = (file.filename or "").strip().lower()
    if not filename.endswith(".eml"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .eml email files are supported.",
        )

    content_type = (file.content_type or "").split(";")[0].strip().lower()
    if content_type not in _ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file MIME type for .eml upload.",
        )

    max_bytes = settings.max_upload_size_bytes
    raw_bytes = await file.read(max_bytes + 1)
    if len(raw_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Uploaded file exceeds maximum allowed size of {max_bytes} bytes.",
        )

    ingested = parse_eml_bytes(raw_bytes)
    return _execute_and_persist_analysis(
        db=db,
        current_user=current_user,
        ingested=ingested,
        submission_method="upload",
        ip_address=get_client_ip(request),
    )


@router.post(
    "/text",
    response_model=EmailAnalysisIngestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit, analyze, and persist metadata for manual email text",
)
def submit_manual_email(
    payload: ManualEmailRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> EmailAnalysisIngestionResponse:
    """Validate, analyze, and persist metadata for manually submitted email fields."""
    if len(payload.subject) > settings.max_email_subject_length:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Subject exceeds maximum allowed length.",
        )
    if len(payload.body) > settings.max_email_body_length:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Body exceeds maximum allowed length.",
        )

    ingested = process_manual_email(payload)
    return _execute_and_persist_analysis(
        db=db,
        current_user=current_user,
        ingested=ingested,
        submission_method="text",
        ip_address=get_client_ip(request),
    )


@router.get(
    "/",
    response_model=PaginatedAnalysisHistoryResponse,
    status_code=status.HTTP_200_OK,
    summary="List paginated email analysis history",
)
def list_analysis_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedAnalysisHistoryResponse:
    """Return analysis history scoped to the current Analyst, or all records for Admin."""
    scoped_user_id = None if current_user.role == UserRole.ADMIN else current_user.id
    items, total = AnalysisRepository.list_paginated(
        db,
        user_id=scoped_user_id,
        page=page,
        page_size=page_size,
    )
    return PaginatedAnalysisHistoryResponse(
        items=[AnalysisSummaryItem.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/stats",
    response_model=AnalysisStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get aggregated email analysis statistics",
)
def get_analysis_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisStatsResponse:
    """Return aggregated statistics scoped to Analyst's own data or Admin's full view."""
    scoped_user_id = None if current_user.role == UserRole.ADMIN else current_user.id
    stats = AnalysisRepository.get_stats(db, user_id=scoped_user_id)
    return AnalysisStatsResponse(**stats)


@router.get(
    "/{analysis_id}",
    response_model=AnalysisDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get detailed email analysis record",
)
def get_analysis_detail(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisDetailResponse:
    """Return detailed analysis record, enforcing Analyst ownership."""
    record = AnalysisRepository.get_by_id(db, analysis_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found.",
        )

    if current_user.role != UserRole.ADMIN and record.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this analysis record.",
        )

    detail = record.result_detail
    return AnalysisDetailResponse(
        id=record.id,
        user_id=record.user_id,
        sender_email=record.sender_email,
        sender_display_name=record.sender_display_name,
        subject=record.subject,
        submission_method=record.submission_method,
        rule_risk_score=record.rule_risk_score,
        rule_risk_level=record.rule_risk_level,
        ml_predicted_label=record.ml_predicted_label,
        ml_phishing_probability=record.ml_phishing_probability,
        final_risk_score=record.final_risk_score,
        final_risk_level=record.final_risk_level,
        agreement_status=record.agreement_status,
        model_version=record.model_version,
        created_at=record.created_at,
        indicators=[IndicatorDetailItem.model_validate(i) for i in record.indicators],
        rule_engine_result=detail.rule_engine_result if detail else None,
        ml_result=detail.ml_result if detail else None,
        combined_decision=detail.combined_decision if detail else None,
    )
