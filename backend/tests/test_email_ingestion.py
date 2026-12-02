from email.message import EmailMessage

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.models.user import User


def _analyst_headers(client: TestClient, analyst_user: User) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/login",
        json={"username": analyst_user.username, "password": "AnalystStrongPass123!"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_unauthenticated_access_rejected(client: TestClient) -> None:
    assert (
        client.post(
            "/api/v1/analysis/text",
            json={
                "sender": "a@example.test",
                "subject": "Hello",
                "body": "Body",
            },
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/analysis/upload",
            files={"file": ("sample.eml", b"From: a@example.test\r\n\r\nHi", "message/rfc822")},
        ).status_code
        == 401
    )


def test_manual_email_submission_and_metadata_only_response(
    client: TestClient,
    analyst_user: User,
) -> None:
    headers = _analyst_headers(client, analyst_user)
    res = client.post(
        "/api/v1/analysis/text",
        headers=headers,
        json={
            "sender": "notifications@example.test",
            "recipient": "analyst@example.test",
            "subject": "Example notification",
            "body": "Please review https://portal.example.test/doc",
            "html_body": "<p>HTML ignored when plain text exists</p>",
        },
    )

    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "processed"
    assert data["email_metadata"]["sender"] == "notifications@example.test"
    assert data["email_metadata"]["recipient"] == "analyst@example.test"
    assert data["email_metadata"]["has_html"] is True
    assert "html_body" not in data["email_metadata"]
    assert data["features"]["url_count"] == 1
    assert data["features"]["urls"][0]["domain"] == "example.test"


def test_valid_eml_upload_multipart_encoded_headers_and_missing_optional_headers(
    client: TestClient,
    analyst_user: User,
) -> None:
    headers = _analyst_headers(client, analyst_user)

    msg = EmailMessage()
    msg["From"] = "Security Team <security@corp.example.test>"
    # Intentionally omit To header to test missing optional headers
    msg["Subject"] = "=?utf-8?b?VXJnZW50OiBWZXJpZnkgYWNjb3VudA==?="
    msg.set_content("Plain body with https://verify.example.test/step1")
    msg.add_alternative(
        "<html><body><p>HTML body <a href='http://203.0.113.9/auth'>click</a></p></body></html>",
        subtype="html",
    )
    msg.add_attachment(b"dummy-attachment", maintype="application", subtype="octet-stream", filename="note.txt")

    res = client.post(
        "/api/v1/analysis/upload",
        headers=headers,
        files={"file": ("phish.eml", msg.as_bytes(), "message/rfc822")},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["email_metadata"]["sender"] == "security@corp.example.test"
    assert data["email_metadata"]["recipient"] is None
    assert data["email_metadata"]["subject"] == "Urgent: Verify account"
    assert data["email_metadata"]["attachment_count"] == 1
    assert data["features"]["url_count"] == 2
    assert any(u["is_ip_address"] for u in data["features"]["urls"])


def test_invalid_file_type_malformed_and_oversized_upload(
    client: TestClient,
    analyst_user: User,
    monkeypatch,
) -> None:
    headers = _analyst_headers(client, analyst_user)

    # Invalid extension
    bad_ext = client.post(
        "/api/v1/analysis/upload",
        headers=headers,
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert bad_ext.status_code == 400

    # Empty/malformed .eml
    empty_eml = client.post(
        "/api/v1/analysis/upload",
        headers=headers,
        files={"file": ("empty.eml", b"   ", "message/rfc822")},
    )
    assert empty_eml.status_code == 400

    # Oversized upload
    monkeypatch.setenv("MAX_UPLOAD_SIZE_BYTES", "64")
    get_settings.cache_clear()
    oversized = client.post(
        "/api/v1/analysis/upload",
        headers=headers,
        files={"file": ("big.eml", b"A" * 128, "message/rfc822")},
    )
    assert oversized.status_code == 413


def test_nested_mime_and_unknown_charset_resilience(
    client: TestClient,
    analyst_user: User,
) -> None:
    headers = _analyst_headers(client, analyst_user)
    raw_eml = (
        b"From: sender@nested.example.test\r\n"
        b"Subject: Nested MIME Test\r\n"
        b"MIME-Version: 1.0\r\n"
        b"Content-Type: multipart/mixed; boundary=\"outer\"\r\n\r\n"
        b"--outer\r\n"
        b"Content-Type: multipart/alternative; boundary=\"inner\"\r\n\r\n"
        b"--inner\r\n"
        b"Content-Type: text/plain; charset=\"x-unknown-999\"\r\n\r\n"
        b"Nested plain body https://nested.example.test/ok\r\n"
        b"--inner--\r\n"
        b"--outer\r\n"
        b"Content-Type: application/octet-stream\r\n"
        b"Content-Disposition: attachment; filename=\"payload.exe\"\r\n\r\n"
        b"MZ-fake-binary\r\n"
        b"--outer--\r\n"
    )

    res = client.post(
        "/api/v1/analysis/upload",
        headers=headers,
        files={"file": ("nested.eml", raw_eml, "message/rfc822")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["email_metadata"]["attachment_count"] == 1
    assert "Nested plain body" in data["features"]["normalized_text"]
    assert data["features"]["urls"][0]["domain"] == "example.test"
