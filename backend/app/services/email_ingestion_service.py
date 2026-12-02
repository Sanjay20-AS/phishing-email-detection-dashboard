from email import policy
from email.header import decode_header
from email.message import Message
from email.parser import BytesParser
from email.utils import parseaddr

from fastapi import HTTPException, status

from app.schemas.analysis import (
    EmailAnalysisIngestionResponse,
    EmailMetadata,
    ManualEmailRequest,
)
from app.services.preprocessing_service import preprocess_email_content


def _decode_mime_header(raw_value: str | None) -> str:
    """Safely decode RFC 2047 encoded email headers."""
    if not raw_value:
        return ""
    parts: list[str] = []
    for chunk, charset in decode_header(raw_value):
        if isinstance(chunk, bytes):
            encoding = charset or "utf-8"
            try:
                parts.append(chunk.decode(encoding, errors="replace"))
            except LookupError:
                parts.append(chunk.decode("utf-8", errors="replace"))
        else:
            parts.append(str(chunk))
    return "".join(parts).strip()


def _decode_part_payload(part: Message) -> str:
    """Safely decode a text MIME part payload using its declared or fallback charset."""
    payload = part.get_payload(decode=True)
    if payload is None:
        raw = part.get_payload()
        return raw if isinstance(raw, str) else ""
    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except LookupError:
        return payload.decode("utf-8", errors="replace")


def parse_eml_bytes(raw_bytes: bytes) -> EmailAnalysisIngestionResponse:
    """Parse raw .eml bytes in memory without writing to disk or making network calls."""
    if not raw_bytes or not raw_bytes.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded email file is empty.",
        )

    try:
        msg = BytesParser(policy=policy.default).parsebytes(raw_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed email file could not be parsed.",
        ) from exc

    raw_from = _decode_mime_header(msg.get("From"))
    display_name, parsed_sender = parseaddr(raw_from)
    sender = (parsed_sender or raw_from).strip()
    sender_display_name = display_name.strip() or None

    raw_to = _decode_mime_header(msg.get("To"))
    _, parsed_recipient = parseaddr(raw_to)
    recipient = (parsed_recipient or raw_to).strip() or None

    raw_reply_to = _decode_mime_header(msg.get("Reply-To"))
    _, parsed_reply_to = parseaddr(raw_reply_to)
    reply_to = (parsed_reply_to or raw_reply_to).strip() or None

    raw_return_path = _decode_mime_header(msg.get("Return-Path"))
    _, parsed_return_path = parseaddr(raw_return_path)
    return_path = (parsed_return_path or raw_return_path).strip() or None

    subject = _decode_mime_header(msg.get("Subject")) or "(no subject)"

    plain_parts: list[str] = []
    html_parts: list[str] = []
    attachment_count = 0

    if msg.is_multipart():
        for part in msg.walk():
            disposition = (part.get_content_disposition() or "").lower()
            if disposition == "attachment":
                attachment_count += 1
                continue
            ctype = part.get_content_type()
            if ctype == "text/plain":
                plain_parts.append(_decode_part_payload(part))
            elif ctype == "text/html":
                html_parts.append(_decode_part_payload(part))
    else:
        ctype = msg.get_content_type()
        if ctype == "text/html":
            html_parts.append(_decode_part_payload(msg))
        else:
            plain_parts.append(_decode_part_payload(msg))

    plain_text = "\n".join(p for p in plain_parts if p.strip())
    html_text = "\n".join(h for h in html_parts if h.strip()) or None

    if not sender and not plain_text and not html_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed email: missing sender and readable content.",
        )

    features = preprocess_email_content(
        sender=sender or "unknown@invalid.test",
        subject=subject,
        plain_text=plain_text,
        html_text=html_text,
    )

    return EmailAnalysisIngestionResponse(
        status="processed",
        email_metadata=EmailMetadata(
            sender=sender or "unknown@invalid.test",
            sender_display_name=sender_display_name,
            recipient=recipient,
            reply_to=reply_to,
            return_path=return_path,
            subject=subject,
            has_html=bool(html_text),
            attachment_count=attachment_count,
            content_type=msg.get_content_type(),
        ),
        features=features,
        message="Email parsed successfully",
    )


def process_manual_email(payload: ManualEmailRequest) -> EmailAnalysisIngestionResponse:
    """Process a manual JSON email submission through the shared preprocessing pipeline."""
    features = preprocess_email_content(
        sender=payload.sender.strip(),
        subject=payload.subject.strip(),
        plain_text=payload.body,
        html_text=payload.html_body,
    )

    return EmailAnalysisIngestionResponse(
        status="processed",
        email_metadata=EmailMetadata(
            sender=payload.sender.strip(),
            recipient=payload.recipient.strip() if payload.recipient else None,
            subject=payload.subject.strip(),
            has_html=bool(payload.html_body and payload.html_body.strip()),
            attachment_count=0,
            content_type="text/html" if payload.html_body else "text/plain",
        ),
        features=features,
        message="Email parsed successfully",
    )
