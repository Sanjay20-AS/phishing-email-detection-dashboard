from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.config import Settings, get_settings
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.analysis import EmailAnalysisIngestionResponse, ManualEmailRequest
from app.services.email_ingestion_service import parse_eml_bytes, process_manual_email

router = APIRouter(prefix="/analysis", tags=["Email Analysis"])

_ALLOWED_MIME_TYPES = frozenset(
    {"", "message/rfc822", "application/octet-stream", "text/plain"}
)


@router.post(
    "/upload",
    response_model=EmailAnalysisIngestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload and preprocess a .eml email file",
)
async def upload_eml_file(
    file: UploadFile = File(...),
    _current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> EmailAnalysisIngestionResponse:
    """Validate, parse, and preprocess an uploaded .eml file in memory."""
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

    return parse_eml_bytes(raw_bytes)


@router.post(
    "/text",
    response_model=EmailAnalysisIngestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit and preprocess manual email text",
)
def submit_manual_email(
    payload: ManualEmailRequest,
    _current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> EmailAnalysisIngestionResponse:
    """Validate and preprocess manually submitted email fields."""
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

    return process_manual_email(payload)
