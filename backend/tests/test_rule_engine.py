import socket
from email.message import EmailMessage

import pytest

from app.detection.rule_engine import RuleEngine
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.services.email_ingestion_service import parse_eml_bytes
from app.services.preprocessing_service import preprocess_email_content


def test_rule_engine_benign_email_returns_zero_indicators() -> None:
    meta = EmailMetadata(sender="sam@personal-mail.test", subject="Weekend dinner")
    features = preprocess_email_content(
        sender=meta.sender,
        subject=meta.subject,
        plain_text="Hope your week is going well! Are we still on for Saturday?",
    )
    result = RuleEngine().evaluate(meta, features)

    assert result.total_indicators == 0
    assert result.indicators == []
    assert result.categories_triggered == []


def test_rule_engine_integration_with_milestone_4_1_and_no_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _forbid_network(*_args, **_kwargs):
        raise AssertionError("Outbound network call attempted during detection!")

    monkeypatch.setattr(socket, "getaddrinfo", _forbid_network)
    monkeypatch.setattr(socket, "create_connection", _forbid_network)

    msg = EmailMessage()
    msg["From"] = "Helpdesk <help@corp.test>"
    msg["Reply-To"] = "collect@drop.test"
    msg["Subject"] = "Urgent: Verify your password"
    msg.set_content("Verify your credentials within 2 hours at http://192.0.2.5/login")

    ingested = parse_eml_bytes(msg.as_bytes())
    result = RuleEngine().evaluate(ingested.email_metadata, ingested.features)

    rule_ids = {ind.rule_id for ind in result.indicators}
    assert "URL_001" in rule_ids
    assert "CNT_001" in rule_ids
    assert "HDR_001" in rule_ids
    assert len(rule_ids) == result.total_indicators


def test_rule_engine_handles_empty_optional_fields() -> None:
    meta = EmailMetadata(sender="a@b.test", subject="Empty")
    features = PreprocessedFeatures(normalized_text="", urls=[], url_count=0)
    result = RuleEngine().evaluate(meta, features)
    assert result.total_indicators == 0
