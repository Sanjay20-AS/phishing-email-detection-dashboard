from app.detection.rules.content_rules import (
    CredentialUrgencyContentRule,
    DeliveryDeceptionContentRule,
    FinancialPressureContentRule,
    SuspensionThreatContentRule,
)
from app.detection.rules.header_rules import ReplyToMismatchRule, ReturnPathMismatchRule
from app.detection.rules.sender_rules import (
    DisplayNameMismatchRule,
    SuspiciousSenderDomainRule,
)
from app.detection.rules.url_rules import (
    ExcessiveSubdomainsUrlRule,
    IpAddressUrlRule,
    SenderUrlDomainMismatchRule,
    SuspiciousUrlStructureRule,
)
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.services.preprocessing_service import inspect_url_offline


def test_sender_rules_detect_spoofing_and_suspicious_domain() -> None:
    meta = EmailMetadata(
        sender="alerts@xn--auth-verify-1234.test",
        sender_display_name="Support <help@acme-corp.test>",
        subject="Notice",
    )
    features = PreprocessedFeatures(
        normalized_text="Notice",
        sender_domain="xn--auth-verify-1234.test",
    )

    snd1 = DisplayNameMismatchRule().evaluate(meta, features)
    snd2 = SuspiciousSenderDomainRule().evaluate(meta, features)
    assert len(snd1) == 1 and snd1[0].rule_id == "SND_001" and snd1[0].severity == "HIGH"
    assert len(snd2) == 1 and snd2[0].rule_id == "SND_002" and snd2[0].severity == "MEDIUM"


def test_url_rules_detect_ip_structure_subdomains_and_mismatch() -> None:
    meta = EmailMetadata(sender="billing@vendor.test", subject="Verify")
    urls = [
        inspect_url_offline("http://192.0.2.10:8080/login"),
        inspect_url_offline("https://a.b.c.d.login.example.test/auth"),
    ]
    features = PreprocessedFeatures(
        normalized_text="Please verify your password now.",
        urls=[u for u in urls if u is not None],
        url_count=2,
        sender_domain="vendor.test",
    )

    assert IpAddressUrlRule().evaluate(meta, features)[0].rule_id == "URL_001"
    assert SuspiciousUrlStructureRule().evaluate(meta, features)[0].rule_id == "URL_002"
    assert ExcessiveSubdomainsUrlRule().evaluate(meta, features)[0].rule_id == "URL_003"
    assert SenderUrlDomainMismatchRule().evaluate(meta, features)[0].rule_id == "URL_004"


def test_content_rules_require_context_and_avoid_single_keyword_false_positives() -> None:
    benign_meta = EmailMetadata(sender="alex@acme.test", subject="Sprint notes")
    benign_features = PreprocessedFeatures(
        normalized_text="Remember to keep your password manager updated for the sprint.",
        sender_domain="acme.test",
    )
    assert CredentialUrgencyContentRule().evaluate(benign_meta, benign_features) == []

    phish_features = PreprocessedFeatures(
        normalized_text="Urgent: Verify your password within 4 hours or face suspension.",
        sender_domain="acme.test",
    )
    assert CredentialUrgencyContentRule().evaluate(benign_meta, phish_features)[0].rule_id == "CNT_001"
    assert SuspensionThreatContentRule().evaluate(benign_meta, phish_features)[0].rule_id == "CNT_002"

    inv_features = PreprocessedFeatures(
        normalized_text="Overdue invoice requires immediate remittance.",
        sender_domain="acme.test",
    )
    assert FinancialPressureContentRule().evaluate(benign_meta, inv_features)[0].rule_id == "CNT_003"

    deliv_features = PreprocessedFeatures(
        normalized_text="Parcel held at distribution hub; customs fee required.",
        sender_domain="acme.test",
    )
    assert DeliveryDeceptionContentRule().evaluate(benign_meta, deliv_features)[0].rule_id == "CNT_004"


def test_header_rules_handle_missing_headers_safely() -> None:
    no_headers_meta = EmailMetadata(sender="user@acme.test", subject="Hi")
    features = PreprocessedFeatures(normalized_text="Hi", sender_domain="acme.test")
    assert ReplyToMismatchRule().evaluate(no_headers_meta, features) == []
    assert ReturnPathMismatchRule().evaluate(no_headers_meta, features) == []

    mismatch_meta = EmailMetadata(
        sender="user@acme.test",
        reply_to="drop@evil.test",
        return_path="bounce@other.test",
        subject="Hi",
    )
    assert ReplyToMismatchRule().evaluate(mismatch_meta, features)[0].rule_id == "HDR_001"
    assert ReturnPathMismatchRule().evaluate(mismatch_meta, features)[0].rule_id == "HDR_002"
