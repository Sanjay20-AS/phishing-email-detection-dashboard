import csv
from pathlib import Path

from ml.generate_dataset import DEFAULT_SEED, REQUIRED_FIELDS, generate_dataset
from ml.prepare_dataset import _validate_rows, prepare_dataset

EXPECTED_CATEGORY_COUNTS = {
    "credential_phishing": 600,
    "account_impersonation": 500,
    "payment_invoice_fraud": 500,
    "delivery_parcel_phishing": 400,
    "urgency_threat_phishing": 400,
    "benign_business": 800,
    "benign_personal": 400,
    "benign_notification": 400,
}

PHISHING_CATEGORIES = {
    "credential_phishing",
    "account_impersonation",
    "payment_invoice_fraud",
    "delivery_parcel_phishing",
    "urgency_threat_phishing",
}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_generated_dataset_counts_fields_labels_and_uniqueness() -> None:
    dataset_path = Path("data/synthetic/generated_emails.csv")
    rows = _read_csv(dataset_path)

    assert len(rows) == 4000
    missing, duplicates = _validate_rows(rows)
    assert missing == 0
    assert duplicates == 0

    counts: dict[str, int] = {}
    for row in rows:
        assert set(REQUIRED_FIELDS).issubset(row.keys())
        assert row["source"] == "synthetic"
        assert row["difficulty"] in {"easy", "medium", "hard"}
        assert row["sender"].endswith(".test")

        cat = row["email_category"]
        counts[cat] = counts.get(cat, 0) + 1
        expected_label = "1" if cat in PHISHING_CATEGORIES else "0"
        assert row["label"] == expected_label

    assert counts == EXPECTED_CATEGORY_COUNTS


def test_deterministic_generation(tmp_path: Path) -> None:
    out_a = tmp_path / "a.csv"
    out_b = tmp_path / "b.csv"

    generate_dataset(seed=DEFAULT_SEED, output_path=out_a)
    generate_dataset(seed=DEFAULT_SEED, output_path=out_b)

    assert out_a.read_text(encoding="utf-8") == out_b.read_text(encoding="utf-8")


def test_duplicate_detection() -> None:
    sample = {
        "email_id": "SYN-00001",
        "sender": "a@example.test",
        "subject": "Subj",
        "body": "Body",
        "email_category": "benign_personal",
        "label": "0",
        "source": "synthetic",
        "difficulty": "easy",
        "scenario_id": "per_weekend_dinner",
    }
    missing, duplicates = _validate_rows([sample, dict(sample, email_id="SYN-00002")])
    assert missing == 0
    assert duplicates == 1


def test_group_based_split_isolation_and_outputs(tmp_path: Path) -> None:
    split_dir = tmp_path / "processed"
    summary = prepare_dataset(
        input_path=Path("data/synthetic/generated_emails.csv"),
        output_dir=split_dir,
        seed=DEFAULT_SEED,
    )

    assert summary["total_samples"] == 4000
    assert summary["duplicate_count"] == 0
    assert summary["missing_value_count"] == 0

    train_rows = _read_csv(split_dir / "train.csv")
    val_rows = _read_csv(split_dir / "validation.csv")
    test_rows = _read_csv(split_dir / "test.csv")

    assert len(train_rows) + len(val_rows) + len(test_rows) == 4000
    assert len(train_rows) > len(val_rows) > 0
    assert len(test_rows) > 0

    train_scenarios = {r["scenario_id"] for r in train_rows}
    val_scenarios = {r["scenario_id"] for r in val_rows}
    test_scenarios = {r["scenario_id"] for r in test_rows}

    assert train_scenarios.isdisjoint(val_scenarios)
    assert train_scenarios.isdisjoint(test_scenarios)
    assert val_scenarios.isdisjoint(test_scenarios)
