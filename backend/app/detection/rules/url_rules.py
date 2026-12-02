import re

from app.detection.rules.base import DetectionRule
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import RuleIndicator

_ACTION_CONTEXT_RE = re.compile(
    r"\b(verify|confirm|login|sign[- ]?in|password|urgent|suspend|invoice|payment)\b",
    re.IGNORECASE,
)


class IpAddressUrlRule(DetectionRule):
    """URL_001: Detect URLs using raw IP addresses instead of domain names."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        ip_urls = [u.url for u in features.urls if u.is_ip_address]
        if not ip_urls:
            return []
        return [
            RuleIndicator(
                rule_id="URL_001",
                category="URL",
                title="IP-address-based URL detected",
                description=(
                    "The email contains a link pointing directly to an IP address rather "
                    "than a registered domain name."
                ),
                severity="HIGH",
                evidence=f"ip_url='{ip_urls[0]}' (count={len(ip_urls)})",
                confidence=0.90,
            )
        ]


class SuspiciousUrlStructureRule(DetectionRule):
    """URL_002: Detect userinfo (@), punycode, non-standard ports, or excessive length."""

    _STRUCTURAL_FLAGS = {
        "userinfo_in_url",
        "punycode_domain",
        "non_standard_port",
        "excessive_url_length",
    }

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        flagged: list[str] = []
        for u in features.urls:
            matched = [r for r in u.suspicious_reasons if r in self._STRUCTURAL_FLAGS]
            if matched:
                flagged.append(f"{u.hostname or u.url} ({','.join(matched)})")

        if not flagged:
            return []

        return [
            RuleIndicator(
                rule_id="URL_002",
                category="URL",
                title="Suspicious URL structural characteristics",
                description=(
                    "One or more extracted URLs contain obfuscation or non-standard "
                    "structural patterns."
                ),
                severity="MEDIUM",
                evidence=flagged[0],
                confidence=0.75,
            )
        ]


class ExcessiveSubdomainsUrlRule(DetectionRule):
    """URL_003: Detect URLs with excessive subdomain nesting."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        nested = [
            u.hostname or u.url
            for u in features.urls
            if "excessive_subdomains" in u.suspicious_reasons
        ]
        if not nested:
            return []
        return [
            RuleIndicator(
                rule_id="URL_003",
                category="URL",
                title="Excessive subdomains in URL",
                description=(
                    "A link uses deeply nested subdomains, a technique often used to "
                    "mimic trusted services."
                ),
                severity="LOW",
                evidence=f"host='{nested[0]}'",
                confidence=0.60,
            )
        ]


class SenderUrlDomainMismatchRule(DetectionRule):
    """URL_004: Detect sender-vs-link domain mismatch paired with action/urgency text."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        sender_domain = (features.sender_domain or "").lower()
        if not sender_domain or not features.urls:
            return []
        if not _ACTION_CONTEXT_RE.search(features.normalized_text):
            return []

        mismatched = [
            u.domain
            for u in features.urls
            if u.domain and u.domain.lower() != sender_domain
        ]
        if not mismatched:
            return []

        return [
            RuleIndicator(
                rule_id="URL_004",
                category="URL",
                title="Sender domain differs from action link domain",
                description=(
                    "Contextual indicator: the message references an account or financial "
                    "action with a link domain that differs from the sender domain. "
                    "Legitimate third-party services may also trigger this."
                ),
                severity="MEDIUM",
                evidence=f"sender_domain='{sender_domain}', link_domain='{mismatched[0]}'",
                confidence=0.70,
            )
        ]
