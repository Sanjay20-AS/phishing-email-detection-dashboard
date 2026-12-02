import socket

import pytest

from app.services.preprocessing_service import (
    extract_text_and_links_from_html,
    inspect_url_offline,
    preprocess_email_content,
)


def test_html_parsing_strips_scripts_and_extracts_links() -> None:
    html = (
        "<html><body><script>alert('xss')</script>"
        "<p>Please verify at <a href='https://portal.example.test/auth'>Portal</a>.</p>"
        "</body></html>"
    )
    text, links = extract_text_and_links_from_html(html)

    assert "alert" not in text
    assert "Please verify at Portal." in text
    assert links == ["https://portal.example.test/auth"]


def test_url_extraction_and_ip_based_url_detection() -> None:
    ip_feature = inspect_url_offline("http://192.0.2.45:8080/login")
    assert ip_feature is not None
    assert ip_feature.is_ip_address is True
    assert ip_feature.has_suspicious_structure is True
    assert "ip_address_host" in ip_feature.suspicious_reasons
    assert "non_standard_port" in ip_feature.suspicious_reasons

    domain_feature = inspect_url_offline("https://notify.example.test/status")
    assert domain_feature is not None
    assert domain_feature.is_ip_address is False
    assert domain_feature.domain == "example.test"
    assert domain_feature.has_suspicious_structure is False


def test_preprocessing_makes_no_outbound_network_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _forbid_network(*_args, **_kwargs):
        raise AssertionError("Outbound network/DNS call attempted during preprocessing!")

    monkeypatch.setattr(socket, "getaddrinfo", _forbid_network)
    monkeypatch.setattr(socket, "create_connection", _forbid_network)

    features = preprocess_email_content(
        sender="alerts@example.test",
        subject="Security Check",
        plain_text="Visit https://verify.example.test/check or http://198.51.100.7/x",
        html_text="<p>HTML <a href='https://login.example.test/sso'>link</a></p>",
    )

    assert features.sender_domain == "example.test"
    assert features.url_count == 3
    assert any(u.is_ip_address for u in features.urls)


def test_tldextract_offline_multi_part_suffix() -> None:
    multi_part = inspect_url_offline("https://login.portal.co.uk/auth")
    assert multi_part is not None
    assert multi_part.domain == "portal.co.uk"

    test_tld = inspect_url_offline("https://a.b.example.test/path")
    assert test_tld is not None
    assert test_tld.domain == "example.test"
