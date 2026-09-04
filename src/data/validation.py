from __future__ import annotations
import pandas as pd

REQUIRED_COLUMNS = {"text"}
ALLOWED_LABELS = {"positive", "neutral", "negative"}


def validate_frame(frame: pd.DataFrame, require_labels: bool = False) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    clean = frame.copy()
    clean["text"] = clean["text"].fillna("").astype(str).str.strip()
    clean = clean[clean["text"].ne("")].drop_duplicates(subset=["text"])
    if require_labels:
        if "sentiment" not in clean.columns:
            raise ValueError("A sentiment column is required for training")
        unknown = set(clean["sentiment"].dropna()) - ALLOWED_LABELS
        if unknown:
            raise ValueError(f"Unsupported labels: {sorted(unknown)}")
    return clean.reset_index(drop=True)
