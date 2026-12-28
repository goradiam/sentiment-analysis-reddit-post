"""Stress checks behind docs/SENTIMENT_MODEL_REVIEW.md.

    python -m samples.sentiment_review.run

Trains only on the bundled static posts. Writes results.json next to this file. The probe
sentences in probes.csv were written for this review, so they are illustrations, not a benchmark.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, train_test_split

from src.data.preprocessing import clean_text, preprocess
from src.data.validation import validate_frame
from src.models.critic import placebo_summary, review
from src.models.train import build_model

HERE = Path(__file__).resolve().parent
LABELS = ["negative", "neutral", "positive"]
SPLITS, REPEATS, SHUFFLES = 200, 100, 200


def load():
    data = validate_frame(preprocess(pd.read_csv("data/static/reddit_posts.csv")), require_labels=True)
    return data["text_clean"].to_numpy(), data["sentiment"].to_numpy()


def score(truth, predicted) -> tuple[float, float]:
    return (float(accuracy_score(truth, predicted)),
            float(f1_score(truth, predicted, average="macro", zero_division=0)))


def one_split(x, y, seed: int) -> dict:
    """The training procedure and gate rule as reviewed (since replaced), with a different split seed."""
    a, b, ya, yb = train_test_split(x, y, test_size=0.25, random_state=seed, stratify=y)
    accuracy, macro = score(yb, build_model().fit(a, ya).predict(b))
    placebo = placebo_summary(build_model, a, ya, b, yb)
    verdict = review(accuracy, macro, placebo["mean"], yb, samples=len(y))["verdict"]
    return {"seed": seed, "accuracy": accuracy, "macro_f1": macro, "verdict": verdict}


def cv_accuracy(x, y, seed: int) -> float:
    folds = StratifiedKFold(5, shuffle=True, random_state=seed)
    hits = [build_model().fit(x[a], y[a]).predict(x[b]) == y[b] for a, b in folds.split(x, y)]
    return float(np.concatenate(hits).mean())


def spread(values) -> dict:
    low, mid, high = np.percentile(values, [5, 50, 95])
    return {"p5": float(low), "median": float(mid), "p95": float(high)}


def main() -> None:
    x, y = load()
    splits = Parallel(n_jobs=-1)(delayed(one_split)(x, y, s) for s in range(SPLITS))

    matrix, confidence, correct, unseen = np.zeros((3, 3), int), [], [], []
    for a, b in RepeatedStratifiedKFold(n_splits=5, n_repeats=REPEATS, random_state=42).split(x, y):
        model = build_model().fit(x[a], y[a])
        predicted = model.predict(x[b])
        matrix += confusion_matrix(y[b], predicted, labels=LABELS)
        confidence += list(model.predict_proba(x[b]).max(axis=1))
        correct += list(predicted == y[b])
        analyse = model.named_steps["tfidf"].build_tokenizer()
        known = {t for text in x[a] for t in analyse(text)}
        unseen += [np.mean([t not in known for t in analyse(text)]) for text in x[b]]
    confidence, correct = np.array(confidence), np.array(correct)

    real = [cv_accuracy(x, y, s) for s in range(20)]
    rng = np.random.default_rng(42)
    shuffled = Parallel(n_jobs=-1)(delayed(cv_accuracy)(x, p, 0) for p in [rng.permutation(y) for _ in range(SHUFFLES)])

    # The gate on meaningless labels: every one of these runs should fail it.
    junk = Parallel(n_jobs=-1)(delayed(one_split)(x, p, 42) for p in [rng.permutation(y) for _ in range(SPLITS)])

    a, _, ya, _ = train_test_split(x, y, test_size=0.25, random_state=42, stratify=y)
    served = build_model().fit(a, ya)
    vocabulary = {t for text in a for t in served.named_steps["tfidf"].build_tokenizer()(text)}
    probes = []
    for row in pd.read_csv(HERE / "probes.csv").itertuples():
        text = clean_text(row.text)
        tokens = served.named_steps["tfidf"].build_tokenizer()(text)
        probes.append({"kind": row.kind, "text": row.text, "expected": row.expected,
                       "predicted": str(served.predict([text])[0]),
                       "confidence": round(float(served.predict_proba([text]).max()), 3),
                       "known_words": f"{sum(t in vocabulary for t in tokens)}/{len(tokens)}"})

    mean_real = float(np.mean(real))
    result = {
        "rows": len(y), "class_counts": dict(Counter(y.tolist())),
        "majority_accuracy": max(Counter(y.tolist()).values()) / len(y),
        "seed_42": next(r for r in splits if r["seed"] == 42),
        "splits": {"count": SPLITS, "accuracy": spread([r["accuracy"] for r in splits]),
                   "macro_f1": spread([r["macro_f1"] for r in splits]),
                   "verdicts": dict(Counter(r["verdict"] for r in splits)),
                   "share_scoring_at_or_above_seed_42": float(np.mean(
                       [r["macro_f1"] >= next(q for q in splits if q["seed"] == 42)["macro_f1"] - 1e-9 for r in splits]))},
        "gate_on_shuffled_labels": {
            "runs": SPLITS, "passed": sum(r["verdict"] != "not_satisfactory" for r in junk)},
        "cross_validation": {
            "accuracy": mean_real, "labels": LABELS,
            "confusion_share_by_true_class": (matrix / matrix.sum(axis=1, keepdims=True)).round(3).tolist(),
            "shuffled_label_accuracy": spread(shuffled),
            "p_value_vs_shuffled": (sum(s >= mean_real for s in shuffled) + 1) / (SHUFFLES + 1),
            "unseen_word_share": float(np.mean(unseen))},
        "confidence": {"held_out_mean": float(confidence.mean()), "when_right": float(confidence[correct].mean()),
                       "when_wrong": float(confidence[~correct].mean()),
                       "served_model_on_all_posts_as_dashboard_shows": float(served.predict_proba(x).max(axis=1).mean()),
                       "served_model_accuracy_on_its_training_rows": float((served.predict(a) == ya).mean())},
        "probes": {"right": sum(p["expected"] == p["predicted"] for p in probes), "count": len(probes),
                   "rows": probes},
    }
    (HERE / "results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
