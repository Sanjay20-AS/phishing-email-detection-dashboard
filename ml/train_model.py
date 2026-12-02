"""Train and evaluate the baseline TF-IDF + LogisticRegression phishing classifier.

Uses Phase 3 group-isolated splits:
- train.csv for fitting
- validation.csv for hyperparameter selection
- test.csv once for final unbiased evaluation
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline

MODEL_VERSION = "1.0.0"
DATASET_GENERATOR_VERSION = "1.0.0"
DEFAULT_PROCESSED_DIR = Path("data/processed")
DEFAULT_MODEL_DIR = Path("ml/models")
MODEL_FILENAME = "phishing_tfidf_logreg.joblib"
METADATA_FILENAME = "model_metadata.json"


def build_text_features(df: pd.DataFrame) -> list[str]:
    """Combine subject and body text only (no target-derived metadata)."""
    subjects = df["subject"].fillna("").astype(str).str.strip()
    bodies = df["body"].fillna("").astype(str).str.strip()
    return (subjects + "\n\n" + bodies).tolist()


def evaluate_predictions(
    y_true: list[int],
    y_pred: list[int],
    y_prob: list[float],
) -> dict[str, object]:
    """Compute binary classification metrics with positive class = 1 (phishing)."""
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_prob)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "classification_report": classification_report(
            y_true, y_pred, target_names=["benign", "phishing"], output_dict=True
        ),
    }


def train_and_evaluate(
    *,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    model_dir: Path = DEFAULT_MODEL_DIR,
) -> dict[str, object]:
    """Train on train.csv, tune C on validation.csv, evaluate once on test.csv."""
    train_df = pd.read_csv(processed_dir / "train.csv")
    val_df = pd.read_csv(processed_dir / "validation.csv")
    test_df = pd.read_csv(processed_dir / "test.csv")

    x_train = build_text_features(train_df)
    y_train = train_df["label"].astype(int).tolist()

    x_val = build_text_features(val_df)
    y_val = val_df["label"].astype(int).tolist()

    x_test = build_text_features(test_df)
    y_test = test_df["label"].astype(int).tolist()

    best_c = 1.0
    best_val_f1 = -1.0
    best_pipeline: Pipeline | None = None
    best_val_metrics: dict[str, object] = {}

    for c_val in (0.5, 1.0, 2.0):
        pipeline = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        ngram_range=(1, 2),
                        max_features=15000,
                        sublinear_tf=True,
                        stop_words="english",
                    ),
                ),
                (
                    "clf",
                    LogisticRegression(
                        C=c_val,
                        max_iter=1000,
                        random_state=42,
                        class_weight="balanced",
                    ),
                ),
            ]
        )
        pipeline.fit(x_train, y_train)
        val_prob = pipeline.predict_proba(x_val)[:, 1].tolist()
        val_pred = [1 if p >= 0.5 else 0 for p in val_prob]
        val_metrics = evaluate_predictions(y_val, val_pred, val_prob)

        if float(val_metrics["f1"]) > best_val_f1:
            best_val_f1 = float(val_metrics["f1"])
            best_c = c_val
            best_pipeline = pipeline
            best_val_metrics = val_metrics

    assert best_pipeline is not None

    # Final unbiased evaluation on held-out test.csv (executed once)
    test_prob = best_pipeline.predict_proba(x_test)[:, 1].tolist()
    test_pred = [1 if p >= 0.5 else 0 for p in test_prob]
    test_metrics = evaluate_predictions(y_test, test_pred, test_prob)

    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / MODEL_FILENAME
    metadata_path = model_dir / METADATA_FILENAME

    joblib.dump(best_pipeline, model_path, compress=3)

    metadata = {
        "model_version": MODEL_VERSION,
        "dataset_generator_version": DATASET_GENERATOR_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "training_config": {
            "algorithm": "LogisticRegression",
            "best_C": best_c,
            "max_iter": 1000,
            "class_weight": "balanced",
            "random_state": 42,
            "positive_class": 1,
        },
        "feature_config": {
            "fields": ["subject", "body"],
            "vectorizer": "TfidfVectorizer",
            "ngram_range": [1, 2],
            "max_features": 15000,
            "sublinear_tf": True,
            "stop_words": "english",
        },
        "split_sizes": {
            "train": len(x_train),
            "validation": len(x_val),
            "test": len(x_test),
        },
        "validation_metrics": best_val_metrics,
        "test_metrics": test_metrics,
        "artifact_size_bytes": model_path.stat().st_size,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser(description="Train phishing detection ML model.")
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--model-dir", type=Path, default=DEFAULT_MODEL_DIR)
    args = parser.parse_args()
    meta = train_and_evaluate(processed_dir=args.processed_dir, model_dir=args.model_dir)
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
