from __future__ import annotations
from pathlib import Path
import joblib
from src.data.preprocessing import clean_text


def load_model(path: str | Path = "artifacts/model.joblib"):
    return joblib.load(path)


def predict(text: str, model=None, model_path: str = "artifacts/model.joblib") -> dict:
    model = model or load_model(model_path)
    label = str(model.predict([clean_text(text)])[0])
    probabilities = model.predict_proba([clean_text(text)])[0]
    return {"sentiment": label, "confidence": float(max(probabilities)), "text": text}
