"""Cross-period evaluation: train on one date-half of labelled posts, test on the other, then swap.

Halves are split by date, earliest first, so the second half is later in time. Each direction
gets holdout metrics, a placebo averaged over seeds (see critic.placebo_summary), the critic
verdict, and a feature drift check (KS test) between the two halves.
"""
from __future__ import annotations
from collections.abc import Callable
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from src.data.preprocessing import preprocess
from src.data.validation import validate_frame
from src.models.critic import placebo_summary, review
from src.models.train import build_model
from src.monitoring.drift import data_drift


def split_by_date(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split into an earlier and a later half. Ties on created_at are broken by post_id."""
    ordered = frame.sort_values(["created_at", "post_id"]).reset_index(drop=True)
    half = len(ordered) // 2
    return ordered.iloc[:half].copy(), ordered.iloc[half:].copy()


def _date_range(frame: pd.DataFrame) -> list[str]:
    return [str(frame["created_at"].min()), str(frame["created_at"].max())]


def direction_check(train: pd.DataFrame, test: pd.DataFrame,
                    builder: Callable = build_model) -> dict:
    """Train on `train`, score on `test`, and audit the result against a placebo."""
    x_train, y_train = train["text_clean"], train["sentiment"]
    x_test, y_test = test["text_clean"], test["sentiment"]
    model = builder().fit(x_train, y_train)
    predictions = model.predict(x_test)
    accuracy = float(accuracy_score(y_test, predictions))
    macro_f1 = float(f1_score(y_test, predictions, average="macro", zero_division=0))
    placebo = placebo_summary(builder, x_train, y_train, x_test, y_test)
    audit = review(accuracy, macro_f1, placebo["mean"], y_test, samples=len(train) + len(test))
    predicted_mix = pd.Series(predictions).value_counts(normalize=True).round(3).to_dict()
    return {"train_rows": len(train), "test_rows": len(test), "accuracy": accuracy,
            "macro_f1": macro_f1, "placebo": placebo,
            "predicted_mix_on_test": predicted_mix, **audit}


def cross_period_check(frame: pd.DataFrame, builder: Callable = build_model) -> dict:
    """Run both directions and the drift check on a labelled frame.

    The frame needs text, sentiment, post_id and created_at columns.
    """
    data = validate_frame(preprocess(frame), require_labels=True)
    first, second = split_by_date(data)
    drift = data_drift(first.reset_index(drop=True), second.reset_index(drop=True))
    return {
        "first_half": {"dates": _date_range(first),
                       "class_counts": first["sentiment"].value_counts().to_dict()},
        "second_half": {"dates": _date_range(second),
                        "class_counts": second["sentiment"].value_counts().to_dict()},
        "train_first_test_second": direction_check(first, second, builder),
        "train_second_test_first": direction_check(second, first, builder),
        "text_feature_drift": drift,
        "drifted_features": [name for name, stats in drift.items() if stats["drifted"]],
    }
