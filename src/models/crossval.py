"""Cross-validated evaluation: every post is scored by a model that never saw it.

One small holdout is a lottery on small data (see the review on the `sentiment` branch), so accuracy is
averaged over repeated stratified cross-validation, and compared with shuffled labels.
"""
from __future__ import annotations
from collections.abc import Callable
import numpy as np
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold

FOLDS, REPEATS, PERMUTATIONS, PERMUTATION_REPEATS = 5, 20, 99, 2


def wilson_interval(share: float, rows: int, z: float = 1.96) -> tuple[float, float]:
    """Approximate 95% range for a share measured on `rows` rows."""
    middle = (share + z * z / (2 * rows)) / (1 + z * z / rows)
    margin = z / (1 + z * z / rows) * np.sqrt(share * (1 - share) / rows + z * z / (4 * rows * rows))
    return float(max(0.0, middle - margin)), float(min(1.0, middle + margin))


def held_out_predictions(build_model: Callable, x, y, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Predicted label and confidence per row, each from a model not trained on that row."""
    x, y = np.asarray(x), np.asarray(y)
    folds = min(FOLDS, int(np.unique(y, return_counts=True)[1].min()))
    if folds < 2:
        raise ValueError("cross-validation needs at least 2 rows in every class")
    labels, confidence = np.empty(len(y), dtype=object), np.zeros(len(y))
    for train, test in StratifiedKFold(folds, shuffle=True, random_state=seed).split(x, y):
        probabilities = (model := build_model().fit(x[train], y[train])).predict_proba(x[test])
        labels[test] = model.classes_[probabilities.argmax(axis=1)]
        confidence[test] = probabilities.max(axis=1)
    return labels, confidence


def cross_validate(build_model: Callable, x, y, permutations: int = PERMUTATIONS, seed: int = 42) -> dict:
    """Accuracy with a range, macro F1, recall per class, and a shuffled-label p-value.

    The range reflects the number of rows. It is approximate, because folds share training rows.
    With permutations=0 the p-value is None.
    """
    x, y = np.asarray(x), np.asarray(y)
    classes = np.unique(y)

    def mean_accuracy(labels: np.ndarray, repeats: int) -> float:
        return float(np.mean([(held_out_predictions(build_model, x, labels, seed + r)[0] == labels).mean()
                              for r in range(repeats)]))

    runs = [held_out_predictions(build_model, x, y, seed + r)[0] for r in range(REPEATS)]
    accuracy = float(np.mean([(run == y).mean() for run in runs]))
    matrix = sum(confusion_matrix(y, run.astype(str), labels=classes) for run in runs)
    p_value = None
    if permutations:
        # The real labels get the same number of repeats as each shuffle, so they are compared like with like.
        real, rng = mean_accuracy(y, PERMUTATION_REPEATS), np.random.default_rng(seed)
        hits = sum(mean_accuracy(rng.permutation(y), PERMUTATION_REPEATS) >= real for _ in range(permutations))
        p_value = (hits + 1) / (permutations + 1)
    low, high = wilson_interval(accuracy, len(y))
    return {
        "accuracy": accuracy, "accuracy_low": low, "accuracy_high": high,
        "macro_f1": float(np.mean([f1_score(y, run.astype(str), average="macro", zero_division=0) for run in runs])),
        "recall_by_class": {str(c): float(matrix[i, i] / matrix[i].sum()) for i, c in enumerate(classes)},
        "classes": [str(c) for c in classes],
        "confusion_share": (matrix / matrix.sum(axis=1, keepdims=True)).tolist(),
        "rows": len(y), "repeats": REPEATS, "permutations": permutations, "p_value": p_value,
    }
