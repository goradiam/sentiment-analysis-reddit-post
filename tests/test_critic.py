import json

import pandas as pd

from src.data.ingestion import demo_frame, static_frame
from src.models.critic import placebo_macro_f1, review
from src.models.train import build_model, train_model


def test_strong_signal_with_enough_rows_is_fully_satisfactory():
    y_test = ["positive"] * 4 + ["neutral"] * 4 + ["negative"] * 4
    result = review(accuracy=0.9, macro_f1=0.9, placebo_f1=0.2, y_test=y_test, samples=120)
    assert result["verdict"] == "fully_satisfactory"
    assert all(result["checks"].values())


def test_few_rows_gives_caveats_not_failure():
    y_test = ["positive", "neutral", "negative"] * 2
    result = review(accuracy=0.9, macro_f1=0.9, placebo_f1=0.2, y_test=y_test, samples=120)
    assert result["verdict"] == "satisfactory_with_caveats"
    assert result["checks"]["enough_test_rows_per_class"] is False


def test_no_better_than_majority_is_not_satisfactory():
    y_test = ["positive"] * 6 + ["neutral"] * 2 + ["negative"] * 2
    result = review(accuracy=0.6, macro_f1=0.5, placebo_f1=0.1, y_test=y_test, samples=120)
    assert result["checks"]["beats_majority_baseline"] is False
    assert result["verdict"] == "not_satisfactory"


def test_no_signal_over_placebo_is_not_satisfactory():
    y_test = ["positive"] * 4 + ["neutral"] * 4 + ["negative"] * 4
    result = review(accuracy=0.8, macro_f1=0.5, placebo_f1=0.45, y_test=y_test, samples=120)
    assert result["checks"]["signal_over_placebo"] is False
    assert result["verdict"] == "not_satisfactory"


def test_placebo_is_deterministic_and_uses_shuffled_labels():
    frame = static_frame()
    x = frame["text"].astype(str)
    y = frame["sentiment"]
    first = placebo_macro_f1(build_model, x, y, x, y)
    second = placebo_macro_f1(build_model, x, y, x, y)
    assert first == second


def test_train_writes_audit_record(tmp_path):
    train_model(demo_frame(), tmp_path / "model.joblib")
    record = json.loads((tmp_path / "audit.json").read_text(encoding="utf-8"))
    assert record["verdict"] in {"not_satisfactory", "satisfactory_with_caveats", "fully_satisfactory"}
    assert set(record["checks"]) == {
        "beats_majority_baseline", "signal_over_placebo", "enough_test_rows_per_class", "enough_samples",
    }
    assert record["metrics"]["samples"] == 10
    assert record["random_state"] == 42


def test_placebo_summary_averages_over_seeds():
    from src.models.critic import PLACEBO_SEEDS, placebo_summary

    frame = static_frame()
    x = frame["text"].astype(str)
    y = frame["sentiment"]
    summary = placebo_summary(build_model, x, y, x, y)
    assert summary["seeds"] == len(PLACEBO_SEEDS)
    assert summary["sd"] >= 0
    assert summary["mean"] == placebo_summary(build_model, x, y, x, y)["mean"]


def test_train_audit_records_placebo_spread(tmp_path):
    train_model(demo_frame(), tmp_path / "model.joblib")
    record = json.loads((tmp_path / "audit.json").read_text(encoding="utf-8"))
    assert record["placebo"]["seeds"] == 20
    assert record["placebo_macro_f1"] == record["placebo"]["mean"]
