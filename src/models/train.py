from __future__ import annotations
import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from src.data.preprocessing import preprocess
from src.data.validation import validate_frame
from src.models.baseline import word_list_accuracy
from src.models.critic import review_cross_validated
from src.models.crossval import PERMUTATIONS, cross_validate


def build_model() -> Pipeline:
    return Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=10000)),
                     ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))])


def train_model(frame: pd.DataFrame, output_path: str | Path = "artifacts/model.joblib",
                permutations: int = PERMUTATIONS) -> dict:
    """Fit and save the model on every labelled row. The metrics come from cross-validation."""
    data = validate_frame(preprocess(frame), require_labels=True)
    result = cross_validate(build_model, data["text_clean"], data["sentiment"], permutations)
    audit = review_cross_validated(result, data["sentiment"], word_list_accuracy(data["text"], data["sentiment"]))
    metrics = {key: result[key] for key in ("accuracy", "accuracy_low", "accuracy_high", "macro_f1")}
    metrics |= {"word_list_accuracy": audit["word_list_accuracy"], "samples": int(len(data)),
                "verdict": audit["verdict"]}
    model = build_model().fit(data["text_clean"], data["sentiment"])
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, destination)
    destination.with_name("metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    record = {
        "metrics": metrics,
        "class_counts": {label: int(count) for label, count in data["sentiment"].value_counts().items()},
        "random_state": 42,
        "cross_validation": result,
        **audit,
    }
    destination.with_name("audit.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/philips_social.csv")
    parser.add_argument("--output", default="artifacts/model.joblib")
    args = parser.parse_args()
    print(train_model(pd.read_csv(args.input), args.output))
