import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from app.core.config import get_settings
from app.schemas.detection import MLPredictionResult


def _resolve_artifact_path(raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute() or candidate.exists():
        return candidate
    # Fallback relative to repository root when invoked from repo root vs backend/
    repo_relative = Path(__file__).resolve().parents[3] / raw_path.lstrip("./\\")
    if repo_relative.exists():
        return repo_relative
    return candidate


class MLPredictionService:
    """Loads the serialized scikit-learn pipeline once and runs offline inference."""

    def __init__(self, model_path: Path, metadata_path: Path) -> None:
        self._model_path = model_path
        self._metadata_path = metadata_path
        self._pipeline: Any | None = None
        self._model_version = "unavailable"
        self._load_error: str | None = None
        self._load()

    def _load(self) -> None:
        if not self._model_path.exists():
            self._load_error = "ML model artifact not found."
            return
        try:
            self._pipeline = joblib.load(self._model_path)
            if self._metadata_path.exists():
                meta = json.loads(self._metadata_path.read_text(encoding="utf-8"))
                self._model_version = str(meta.get("model_version", "1.0.0"))
            else:
                self._model_version = "1.0.0"
        except Exception:
            self._pipeline = None
            self._load_error = "Failed to load ML model artifact."

    def predict(self, normalized_text: str) -> MLPredictionResult:
        """Predict phishing probability and class from normalized email text."""
        if self._pipeline is None:
            return MLPredictionResult(
                available=False,
                model_version="unavailable",
                error_reason=self._load_error or "ML model is unavailable.",
            )

        cleaned = (normalized_text or "").strip()
        if not cleaned:
            return MLPredictionResult(
                available=False,
                model_version=self._model_version,
                error_reason="Normalized email text is empty.",
            )

        try:
            prob = float(self._pipeline.predict_proba([cleaned])[0][1])
            prob = max(0.0, min(1.0, round(prob, 4)))
            label = 1 if prob >= 0.5 else 0
            return MLPredictionResult(
                available=True,
                predicted_label=label,
                predicted_class="phishing" if label == 1 else "benign",
                phishing_probability=prob,
                model_version=self._model_version,
            )
        except Exception:
            return MLPredictionResult(
                available=False,
                model_version=self._model_version,
                error_reason="ML inference failed.",
            )


@lru_cache
def get_ml_prediction_service() -> MLPredictionService:
    """Return cached ML prediction service instance."""
    settings = get_settings()
    return MLPredictionService(
        model_path=_resolve_artifact_path(settings.ml_model_path),
        metadata_path=_resolve_artifact_path(settings.ml_metadata_path),
    )
