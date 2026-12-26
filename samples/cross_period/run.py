"""Cross-period check: train on one half of the labelled posts, test on the other, and swap.

Halves are split by date (first half = earliest posts), the same split the dashboard uses.
For each direction the run reports holdout metrics, a placebo check (shuffled labels, averaged over 20 seeds),
the critic verdict, and drift between the two halves (KS test on text-shape features and
the change in predicted sentiment mix).

Run from the repository root:
    PYTHONPATH=. python samples/cross_period/run.py --output reports/cross_period.json
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from src.data.ingestion import static_frame
from src.data.preprocessing import preprocess
from src.data.validation import validate_frame
from src.models.critic import placebo_macro_f1, review
from src.models.train import build_model
from src.monitoring.drift import data_drift


def split_by_date(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = frame.sort_values(["created_at", "post_id"]).reset_index(drop=True)
    half = len(ordered) // 2
    return ordered.iloc[:half].copy(), ordered.iloc[half:].copy()


PLACEBO_SEEDS = range(20)


def direction(train: pd.DataFrame, test: pd.DataFrame) -> dict:
    x_train, y_train = train["text_clean"], train["sentiment"]
    x_test, y_test = test["text_clean"], test["sentiment"]
    model = build_model().fit(x_train, y_train)
    predictions = model.predict(x_test)
    accuracy = float(accuracy_score(y_test, predictions))
    macro_f1 = float(f1_score(y_test, predictions, average="macro", zero_division=0))
    # One shuffle is noisy on small test sets, so the placebo is averaged over several seeds.
    placebos = [placebo_macro_f1(build_model, x_train, y_train, x_test, y_test, seed=seed)
                for seed in PLACEBO_SEEDS]
    placebo_mean = float(np.mean(placebos))
    audit = review(accuracy, macro_f1, placebo_mean, y_test, samples=len(train) + len(test))
    predicted_mix = pd.Series(predictions).value_counts(normalize=True).round(3).to_dict()
    return {"train_rows": len(train), "test_rows": len(test), "accuracy": accuracy,
            "macro_f1": macro_f1, "placebo_seeds": len(placebos),
            "placebo_macro_f1_sd": float(np.std(placebos)), "predicted_mix_on_test": predicted_mix,
            **audit}


def run(frame: pd.DataFrame) -> dict:
    data = validate_frame(preprocess(frame), require_labels=True)
    first, second = split_by_date(data)
    drift = data_drift(first.reset_index(drop=True), second.reset_index(drop=True))
    drifted = [name for name, stats in drift.items() if stats["drifted"]]
    return {
        "first_half": {"dates": [str(first.created_at.min()), str(first.created_at.max())],
                       "class_counts": first["sentiment"].value_counts().to_dict()},
        "second_half": {"dates": [str(second.created_at.min()), str(second.created_at.max())],
                        "class_counts": second["sentiment"].value_counts().to_dict()},
        "train_first_test_second": direction(first, second),
        "train_second_test_first": direction(second, first),
        "text_feature_drift": drift,
        "drifted_features": drifted,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/cross_period.json")
    args = parser.parse_args()
    result = run(static_frame())
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    for key in ("train_first_test_second", "train_second_test_first"):
        r = result[key]
        print(f"{key}: acc={r['accuracy']:.2f} macro_f1={r['macro_f1']:.2f} "
              f"placebo={r['placebo_macro_f1']:.2f} verdict={r['verdict']}")
    print("drifted text features:", result["drifted_features"] or "none")


if __name__ == "__main__":
    main()
