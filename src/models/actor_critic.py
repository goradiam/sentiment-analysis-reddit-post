"""Actor-critic loop for model runs: propose specs, fit them, audit each with the critic.

Actor: proposes TF-IDF settings for a logistic regression and fits each one.
Critic: audits each run with repeated cross-validation, a shuffled-label test and the verdict rules
in src/models/critic.py. Nothing here calls an LLM; the loop is deterministic for a fixed seed.

The best run is chosen by verdict first, then by cross-validated macro F1. Choosing the best of
several runs still flatters its score a little.
"""
from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.data.preprocessing import preprocess
from src.data.validation import validate_frame
from src.models.baseline import word_list_accuracy
from src.models.critic import VERDICTS, review_cross_validated
from src.models.crossval import PERMUTATIONS, cross_validate

# Actor's candidate specs: the agent "tweaks" parameters, as in the article's sensitivity runs.
# Only TF-IDF settings are varied: they are stable across scikit-learn versions.
CANDIDATE_SPECS = [
    {"ngram_range": (1, 1), "max_features": 10000},
    {"ngram_range": (1, 2), "max_features": 10000},
    {"ngram_range": (1, 2), "max_features": 500},
    {"ngram_range": (1, 3), "max_features": 10000},
]


def build(spec: dict) -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=spec["ngram_range"], max_features=spec["max_features"])),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])


def run_candidates(frame, specs=CANDIDATE_SPECS, seed: int = 42, permutations: int = PERMUTATIONS) -> list[dict]:
    data = validate_frame(preprocess(frame), require_labels=True)
    baseline = word_list_accuracy(data["text"], data["sentiment"])
    runs = []
    for spec in specs:
        result = cross_validate(lambda s=spec: build(s), data["text_clean"], data["sentiment"], permutations, seed)
        runs.append({
            "spec": {"ngram_range": list(spec["ngram_range"]), "max_features": spec["max_features"]},
            **result,
            **review_cross_validated(result, data["sentiment"], baseline),
        })
    return runs


def choose_best(runs: list[dict]) -> dict:
    # VERDICTS runs from worst to best, so a higher index is a better verdict.
    rank = {verdict: index for index, verdict in enumerate(VERDICTS)}
    return max(runs, key=lambda run: (rank[run["verdict"]], run["macro_f1"]))
