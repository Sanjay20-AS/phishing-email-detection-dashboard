from app.detection.rules.base import DetectionRule
from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import RuleIndicator
from app.services.preprocessing_service import extract_sender_domain


class ReplyToMismatchRule(DetectionRule):
    """HDR_001: Detect Reply-To domain differing from From sender domain."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        if not email_metadata.reply_to:
            return []
        sender_domain = (
            features.sender_domain or extract_sender_domain(email_metadata.sender) or ""
        ).lower()
        reply_domain = (extract_sender_domain(email_metadata.reply_to) or "").lower()
        if not sender_domain or not reply_domain or sender_domain == reply_domain:
            return []

        return [
            RuleIndicator(
                rule_id="HDR_001",
                category="HEADER",
                title="Reply-To domain differs from From domain",
                description=(
                    "Replies to this message are directed to a different domain than the "
                    "apparent sender."
                ),
                severity="MEDIUM",
                evidence=f"from='{sender_domain}', reply_to='{reply_domain}'",
                confidence=0.75,
            )
        ]


class ReturnPathMismatchRule(DetectionRule):
    """HDR_002: Detect Return-Path domain differing from From sender domain."""

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        if not email_metadata.return_path:
            return []
        sender_domain = (
            features.sender_domain or extract_sender_domain(email_metadata.sender) or ""
        ).lower()
        return_domain = (extract_sender_domain(email_metadata.return_path) or "").lower()
        if not sender_domain or not return_domain or sender_domain == return_domain:
            return []

        return [
            RuleIndicator(
                rule_id="HDR_002",
                category="HEADER",
                title="Return-Path domain differs from From domain",
                description=(
                    "The envelope Return-Path domain does not match the From header domain."
                ),
                severity="LOW",
                evidence=f"from='{sender_domain}', return_path='{return_domain}'",
                confidence=0.65,
            )
        ]
