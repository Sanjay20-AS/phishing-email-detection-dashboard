import re

from app.detection.rules.base import DetectionRule
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import RuleIndicator

_CREDENTIAL_TERMS = re.compile(
    r"\b(password|passcode|credentials|mfa|2fa|sso|webmail|mailbox)\b",
    re.IGNORECASE,
)
_URGENCY_VERIFY_TERMS = re.compile(
    r"\b(verify|re-?authenticate|confirm|expires?|lockout|unusual sign-?in|within \d+ hours)\b",
    re.IGNORECASE,
)
_THREAT_TERMS = re.compile(
    r"\b(suspen(?:d(?:ed)?|sion)|terminated?|revoked?|purged?|legal notice|compliance violation|final warning)\b",
    re.IGNORECASE,
)
_IMMEDIATE_ACTION_TERMS = re.compile(
    r"\b(immediate(?:ly)?|urgent|appeal|deadline|within \d+ hours|act now)\b",
    re.IGNORECASE,
)
_FINANCIAL_TERMS = re.compile(
    r"\b(invoice|remittance|ach|wire|overdue|past-?due|billing|payment failed|settlement)\b",
    re.IGNORECASE,
)
_DELIVERY_TERMS = re.compile(
    r"\b(parcel|package|courier|shipment|customs|delivery attempt|distribution hub)\b",
    re.IGNORECASE,
)
_DELIVERY_ACTION_TERMS = re.compile(
    r"\b(fee|clearance|reschedule|confirm your (?:shipping )?address|redelivery|release package)\b",
    re.IGNORECASE,
)


class CredentialUrgencyContentRule(DetectionRule):
    """CNT_001: Detect credential/MFA topics combined with urgency or verification demands."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        text = features.normalized_text
        cred = _CREDENTIAL_TERMS.search(text)
        urg = _URGENCY_VERIFY_TERMS.search(text)
        if not (cred and urg):
            return []

        return [
            RuleIndicator(
                rule_id="CNT_001",
                category="CONTENT",
                title="Urgent credential or account verification demand",
                description=(
                    "The message combines credential/authentication terminology with "
                    "urgent verification or lockout language."
                ),
                severity="HIGH",
                evidence=f"matched='{cred.group(0)}' + '{urg.group(0)}'",
                confidence=0.80,
            )
        ]


class SuspensionThreatContentRule(DetectionRule):
    """CNT_002: Detect account suspension/legal threats paired with immediate-action pressure."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        text = features.normalized_text
        threat = _THREAT_TERMS.search(text)
        action = _IMMEDIATE_ACTION_TERMS.search(text)
        if not (threat and action):
            return []

        return [
            RuleIndicator(
                rule_id="CNT_002",
                category="CONTENT",
                title="Account suspension or compliance threat with urgency",
                description=(
                    "The message threatens account suspension, deletion, or legal action "
                    "unless immediate action is taken."
                ),
                severity="HIGH",
                evidence=f"matched='{threat.group(0)}' + '{action.group(0)}'",
                confidence=0.80,
            )
        ]


class FinancialPressureContentRule(DetectionRule):
    """CNT_003: Detect invoice/wire/payment terms combined with urgency or link action."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        text = features.normalized_text
        fin = _FINANCIAL_TERMS.search(text)
        urg = _IMMEDIATE_ACTION_TERMS.search(text) or _URGENCY_VERIFY_TERMS.search(text)
        if not (fin and (urg or features.url_count > 0)):
            return []

        return [
            RuleIndicator(
                rule_id="CNT_003",
                category="CONTENT",
                title="Financial or invoice pressure",
                description=(
                    "The message references overdue invoices, wire/ACH changes, or "
                    "failed payments paired with action pressure."
                ),
                severity="MEDIUM",
                evidence=f"matched='{fin.group(0)}'",
                confidence=0.70,
            )
        ]


class DeliveryDeceptionContentRule(DetectionRule):
    """CNT_004: Detect parcel/delivery notices paired with fee or address-confirmation demands."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        text = features.normalized_text
        deliv = _DELIVERY_TERMS.search(text)
        action = _DELIVERY_ACTION_TERMS.search(text)
        if not (deliv and action):
            return []

        return [
            RuleIndicator(
                rule_id="CNT_004",
                category="CONTENT",
                title="Delivery or parcel action pretext",
                description=(
                    "The message claims a parcel or shipment requires fee payment or "
                    "address confirmation."
                ),
                severity="MEDIUM",
                evidence=f"matched='{deliv.group(0)}' + '{action.group(0)}'",
                confidence=0.75,
            )
        ]
