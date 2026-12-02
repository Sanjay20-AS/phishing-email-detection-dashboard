from collections.abc import Sequence

from app.detection.rules.base import DetectionRule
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
from app.schemas.detection import RuleCategory, RuleDetectionResult, RuleIndicator


def default_rules() -> list[DetectionRule]:
    """Return the default ordered list of Milestone 4.2 detection rules."""
    return [
        DisplayNameMismatchRule(),
        SuspiciousSenderDomainRule(),
        IpAddressUrlRule(),
        SuspiciousUrlStructureRule(),
        ExcessiveSubdomainsUrlRule(),
        SenderUrlDomainMismatchRule(),
        CredentialUrgencyContentRule(),
        SuspensionThreatContentRule(),
        FinancialPressureContentRule(),
        DeliveryDeceptionContentRule(),
        ReplyToMismatchRule(),
        ReturnPathMismatchRule(),
    ]


class RuleEngine:
    """Executes modular offline phishing detection rules and aggregates indicators."""

    def __init__(self, rules: Sequence[DetectionRule] | None = None) -> None:
        self._rules: list[DetectionRule] = list(rules) if rules is not None else default_rules()

    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> RuleDetectionResult:
        """Run all configured rules and return deduplicated structured indicators."""
        indicators: list[RuleIndicator] = []
        seen_rule_ids: set[str] = set()

        for rule in self._rules:
            for indicator in rule.evaluate(email_metadata, features):
                if indicator.rule_id not in seen_rule_ids:
                    seen_rule_ids.add(indicator.rule_id)
                    indicators.append(indicator)

        categories: list[RuleCategory] = []
        for ind in indicators:
            if ind.category not in categories:
                categories.append(ind.category)

        return RuleDetectionResult(
            indicators=indicators,
            total_indicators=len(indicators),
            categories_triggered=categories,
        )
