from __future__ import annotations
import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from src.data.preprocessing import preprocess
from src.data.validation import validate_frame


def train_model(frame: pd.DataFrame, output_path: str | Path = "artifacts/model.joblib") -> dict:
    data = validate_frame(preprocess(frame), require_labels=True)
    x_train, x_test, y_train, y_test = train_test_split(
        data["text_clean"], data["sentiment"], test_size=0.25, random_state=42, stratify=data["sentiment"]
    )
    model = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=10000)),
                      ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))])
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    metrics = {"accuracy": float(accuracy_score(y_test, predictions)), "macro_f1": float(f1_score(y_test, predictions, average="macro")), "samples": int(len(data))}
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, destination)
    destination.with_name("metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/philips_social.csv")
    parser.add_argument("--output", default="artifacts/model.joblib")
    args = parser.parse_args()
    print(train_model(pd.read_csv(args.input), args.output))
