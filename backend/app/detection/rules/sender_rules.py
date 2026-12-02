import re

from app.detection.rules.base import DetectionRule
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import RuleIndicator
from app.services.preprocessing_service import extract_sender_domain

_EMBEDDED_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")


class DisplayNameMismatchRule(DetectionRule):
    """SND_001: Detect display name containing an email address from another domain."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        display = (email_metadata.sender_display_name or "").strip()
        sender_domain = features.sender_domain or extract_sender_domain(email_metadata.sender)
        if not display or not sender_domain:
            return []

        match = _EMBEDDED_EMAIL_RE.search(display)
        if match:
            claimed_domain = match.group(1).lower()
            if claimed_domain != sender_domain.lower():
                return [
                    RuleIndicator(
                        rule_id="SND_001",
                        category="SENDER",
                        title="Display name spoofs a different email domain",
                        description=(
                            "The sender display name contains an email address whose domain "
                            "does not match the actual sender address."
                        ),
                        severity="HIGH",
                        evidence=f"display='{display}', actual_domain='{sender_domain}'",
                        confidence=0.85,
                    )
                ]
        return []


class SuspiciousSenderDomainRule(DetectionRule):
    """SND_002: Detect punycode or heavily hyphenated/numeric sender domains."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        sender_domain = (
            features.sender_domain or extract_sender_domain(email_metadata.sender) or ""
        ).lower()
        if not sender_domain:
            return []

        reasons: list[str] = []
        if "xn--" in sender_domain:
            reasons.append("punycode_sender_domain")
        if sender_domain.count("-") >= 3:
            reasons.append("excessive_hyphens_in_domain")
        digits = sum(ch.isdigit() for ch in sender_domain.split(".")[0])
        if digits >= 4:
            reasons.append("numeric_heavy_sender_domain")

        if not reasons:
            return []

        return [
            RuleIndicator(
                rule_id="SND_002",
                category="SENDER",
                title="Suspicious sender domain structure",
                description=(
                    "The sender domain exhibits structural characteristics (such as "
                    "punycode, multiple hyphens, or numeric-heavy labels) that warrant "
                    "additional review, though they are not proof of phishing."
                ),
                severity="MEDIUM",
                evidence=f"domain='{sender_domain}', flags={','.join(reasons)}",
                confidence=0.70,
            )
        ]
