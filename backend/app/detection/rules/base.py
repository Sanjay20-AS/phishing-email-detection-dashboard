from abc import ABC, abstractmethod

from app.schemas.analysis import EmailMetadata, PreprocessedFeatures
from app.schemas.detection import RuleIndicator


class DetectionRule(ABC):
    """Base interface for all offline phishing detection rules."""

    @abstractmethod
    def evaluate(
        self,
        email_metadata: EmailMetadata,
        features: PreprocessedFeatures,
    ) -> list[RuleIndicator]:
        """Evaluate the rule against parsed metadata and preprocessed features."""
