"""Actor-critic loop for model runs: propose specs, fit them, audit each with the critic.

Actor: proposes TF-IDF settings for a logistic regression and fits each one.
Critic: audits each run with a placebo (shuffled labels) and the verdict rules in
src/models/critic.py. Nothing here calls an LLM; the loop is deterministic for a fixed seed.

The best run is chosen by verdict first, then by macro F1 on the held-out split.
"""
from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.data.preprocessing import preprocess
from src.data.validation import validate_frame
from src.models.critic import VERDICTS, placebo_summary, review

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


def run_candidates(frame, specs=CANDIDATE_SPECS, seed: int = 42) -> list[dict]:
    data = validate_frame(preprocess(frame), require_labels=True)
    x_train, x_test, y_train, y_test = train_test_split(
        data["text_clean"], data["sentiment"], test_size=0.25, random_state=seed, stratify=data["sentiment"]
    )
    runs = []
    for spec in specs:
        model = build(spec).fit(x_train, y_train)
        predictions = model.predict(x_test)
        accuracy = float(accuracy_score(y_test, predictions))
        macro_f1 = float(f1_score(y_test, predictions, average="macro"))
        placebo = placebo_summary(lambda s=spec: build(s), x_train, y_train, x_test, y_test)
        audit = review(accuracy, macro_f1, placebo["mean"], y_test, samples=int(len(data)))
        audit["placebo"] = placebo
        runs.append({
            "spec": {"ngram_range": list(spec["ngram_range"]), "max_features": spec["max_features"]},
            "accuracy": accuracy,
            "macro_f1": macro_f1,
            **audit,
        })
    return runs


def choose_best(runs: list[dict]) -> dict:
    # VERDICTS runs from worst to best, so a higher index is a better verdict.
    rank = {verdict: index for index, verdict in enumerate(VERDICTS)}
    return max(runs, key=lambda run: (rank[run["verdict"]], run["macro_f1"]))
