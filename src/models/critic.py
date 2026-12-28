"""Post-training critic: placebo check and a three-level verdict.

Inspired by process audits for agentic analysis: instead of trusting one metric,
the run is checked against a placebo (shuffled labels) and simple sanity rules,
and the result is written as an audit record next to the model.

Training and CI use review_cross_validated(). The older review() scores a single holdout and is
kept only for the cross-period check in evaluate.py: on 24 posts it passed about 1 in 4 runs with random labels.
"""
from __future__ import annotations
from collections.abc import Callable
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

VERDICTS = ("not_satisfactory", "satisfactory_with_caveats", "fully_satisfactory")
MIN_SIGNAL_OVER_PLACEBO = 0.10
MIN_TEST_ROWS_PER_CLASS = 3
MIN_SAMPLES = 50
PLACEBO_SEEDS = tuple(range(20))


def placebo_macro_f1(build_model: Callable, x_train, y_train, x_test, y_test, seed: int = 42) -> float:
    """Train the same pipeline on shuffled labels and score it on the real test labels."""
    rng = np.random.default_rng(seed)
    shuffled = rng.permutation(np.asarray(y_train))
    model = build_model().fit(x_train, shuffled)
    return float(f1_score(y_test, model.predict(x_test), average="macro", zero_division=0))


def placebo_summary(build_model: Callable, x_train, y_train, x_test, y_test,
                    seeds: tuple[int, ...] = PLACEBO_SEEDS) -> dict:
    """Average the placebo over several shuffles.

    A single shuffle is noisy on small test sets: one seed can move the placebo by 0.1 or more,
    enough to flip the verdict. The mean and spread over seeds are reported so the noise is visible.
    """
    scores = [placebo_macro_f1(build_model, x_train, y_train, x_test, y_test, seed=seed) for seed in seeds]
    return {"mean": float(np.mean(scores)), "sd": float(np.std(scores)), "seeds": len(scores)}


def review(accuracy: float, macro_f1: float, placebo_f1: float, y_test, samples: int) -> dict:
    """Return checks and a verdict. Hard checks decide 'not_satisfactory'; soft checks add caveats."""
    counts = pd.Series(np.asarray(y_test)).value_counts()
    majority_baseline = float(counts.max() / counts.sum())
    checks = {
        "beats_majority_baseline": bool(accuracy > majority_baseline),
        "signal_over_placebo": bool(macro_f1 - placebo_f1 >= MIN_SIGNAL_OVER_PLACEBO),
        "enough_test_rows_per_class": bool(counts.min() >= MIN_TEST_ROWS_PER_CLASS),
        "enough_samples": bool(samples >= MIN_SAMPLES),
    }
    hard = ("beats_majority_baseline", "signal_over_placebo")
    if not all(checks[name] for name in hard):
        verdict = "not_satisfactory"
    elif not all(checks.values()):
        verdict = "satisfactory_with_caveats"
    else:
        verdict = "fully_satisfactory"
    return {
        "majority_baseline_accuracy": majority_baseline,
        "placebo_macro_f1": float(placebo_f1),
        "checks": checks,
        "verdict": verdict,
    }


# --- the gate used by training and CI ---------------------------------------------------

MAX_P_VALUE = 0.05
MIN_GATE_ROWS = 300  # accuracy is then known to about 5 points either way
MIN_GATE_ROWS_PER_CLASS = 50
MIN_NEGATIVE_RECALL = 0.70


def review_cross_validated(result: dict, labels, word_list_accuracy: float) -> dict:
    """Verdict from cross_validate(). Hard checks decide 'not_satisfactory'; soft checks add caveats."""
    counts = pd.Series(np.asarray(labels)).value_counts()
    majority = float(counts.max() / counts.sum())
    p_value = result["p_value"]
    checks = {
        "beats_majority_baseline": bool(result["accuracy"] > majority),
        "better_than_shuffled_labels": bool(p_value is not None and p_value <= MAX_P_VALUE),
        "beats_word_list_baseline": bool(result["accuracy"] > word_list_accuracy),
        "finds_most_negative_posts": bool(result["recall_by_class"].get("negative", 0) >= MIN_NEGATIVE_RECALL),
        "enough_rows": bool(result["rows"] >= MIN_GATE_ROWS),
        "enough_rows_per_class": bool(counts.min() >= MIN_GATE_ROWS_PER_CLASS),
    }
    if not (checks["beats_majority_baseline"] and checks["better_than_shuffled_labels"]):
        verdict = "not_satisfactory"
    else:
        verdict = "fully_satisfactory" if all(checks.values()) else "satisfactory_with_caveats"
    return {"majority_baseline_accuracy": majority, "word_list_accuracy": word_list_accuracy,
            "checks": checks, "verdict": verdict}
