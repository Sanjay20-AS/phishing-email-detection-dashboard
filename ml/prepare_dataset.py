"""Prepare train/validation/test splits from the synthetic email dataset.

Splits on `scenario_id` groups (stratified by `email_category`) to prevent
template/scenario leakage across splits.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from ml.generate_dataset import DEFAULT_SEED, REQUIRED_FIELDS

DEFAULT_INPUT_PATH = Path("data/synthetic/generated_emails.csv")
DEFAULT_OUTPUT_DIR = Path("data/processed")


def _validate_rows(rows: list[dict[str, str]]) -> tuple[int, int]:
    """Validate required fields and return (missing_value_count, exact_duplicate_count)."""
    if not rows:
        raise ValueError("Input dataset is empty.")

    missing_values = 0
    seen_fingerprints: set[tuple[str, str, str]] = set()
    duplicates = 0

    for row in rows:
        for field in REQUIRED_FIELDS:
            if field not in row or not str(row[field]).strip():
                missing_values += 1
        if str(row.get("label", "")).strip() not in {"0", "1"}:
            raise ValueError(f"Invalid label value in row {row.get('email_id')}: {row.get('label')}")

        fp = (row["sender"], row["subject"], row["body"])
        if fp in seen_fingerprints:
            duplicates += 1
        else:
            seen_fingerprints.add(fp)

    return missing_values, duplicates


def _split_scenario_groups(
    rows: list[dict[str, str]],
    *,
    seed: int,
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Assign each scenario_id exclusively to train, validation, or test (~70/15/15)."""
    rng = random.Random(seed)
    category_scenarios: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        category_scenarios[row["email_category"]].add(row["scenario_id"])

    scenario_to_split: dict[str, str] = {}
    for _category, scenarios in sorted(category_scenarios.items()):
        ordered = sorted(scenarios)
        rng.shuffle(ordered)
        n = len(ordered)
        if n < 3:
            raise ValueError(f"Need at least 3 scenarios per category for 3-way split, got {n}.")

        n_val = max(1, round(n * 0.15))
        n_test = max(1, round(n * 0.15))
        if n_val + n_test >= n:
            n_val = 1
            n_test = 1
        n_train = n - n_val - n_test

        for sid in ordered[:n_train]:
            scenario_to_split[sid] = "train"
        for sid in ordered[n_train : n_train + n_val]:
            scenario_to_split[sid] = "validation"
        for sid in ordered[n_train + n_val :]:
            scenario_to_split[sid] = "test"

    train_rows: list[dict[str, str]] = []
    val_rows: list[dict[str, str]] = []
    test_rows: list[dict[str, str]] = []

    for row in rows:
        split = scenario_to_split[row["scenario_id"]]
        if split == "train":
            train_rows.append(row)
        elif split == "validation":
            val_rows.append(row)
        else:
            test_rows.append(row)

    return train_rows, val_rows, test_rows


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def prepare_dataset(
    *,
    input_path: Path = DEFAULT_INPUT_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    seed: int = DEFAULT_SEED,
) -> dict[str, object]:
    """Validate synthetic dataset and write group-isolated train/validation/test CSVs."""
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    missing_values, duplicates = _validate_rows(rows)
    train_rows, val_rows, test_rows = _split_scenario_groups(rows, seed=seed)

    _write_csv(output_dir / "train.csv", train_rows)
    _write_csv(output_dir / "validation.csv", val_rows)
    _write_csv(output_dir / "test.csv", test_rows)

    def _class_dist(split_rows: list[dict[str, str]]) -> dict[str, int]:
        counts = Counter(r["label"] for r in split_rows)
        return {"benign_0": counts.get("0", 0), "phishing_1": counts.get("1", 0)}

    return {
        "total_samples": len(rows),
        "samples_per_category": dict(Counter(r["email_category"] for r in rows)),
        "class_distribution": _class_dist(rows),
        "split_sizes": {
            "train": len(train_rows),
            "validation": len(val_rows),
            "test": len(test_rows),
        },
        "class_distribution_per_split": {
            "train": _class_dist(train_rows),
            "validation": _class_dist(val_rows),
            "test": _class_dist(test_rows),
        },
        "duplicate_count": duplicates,
        "missing_value_count": missing_values,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare group-isolated dataset splits.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    summary = prepare_dataset(
        input_path=args.input,
        output_dir=args.output_dir,
        seed=args.seed,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
