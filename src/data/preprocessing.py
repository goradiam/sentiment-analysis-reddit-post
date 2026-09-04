from __future__ import annotations
import re
import pandas as pd

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@[A-Za-z0-9_.]+")
SPACE_RE = re.compile(r"\s+")


def clean_text(value: str) -> str:
    text = URL_RE.sub(" URL ", str(value))
    text = MENTION_RE.sub(" USER ", text)
    text = text.replace("#", " ")
    return SPACE_RE.sub(" ", text).strip().lower()


def preprocess(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["text_clean"] = result["text"].map(clean_text)
    return result[result["text_clean"].ne("")].reset_index(drop=True)
