from __future__ import annotations
import re
import pandas as pd


def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    text = frame["text_clean"] if "text_clean" in frame else frame["text"].astype(str)
    return pd.DataFrame({
        "char_count": text.str.len(),
        "word_count": text.str.split().str.len(),
        "exclamation_count": text.str.count("!"),
        "question_count": text.str.count(r"\?"),
        "hashtag_count": text.str.count(r"#\w+"),
        "mention_count": text.str.count(r"@\w+"),
        "url_count": text.str.count(r"https?://\S+"),
    }, index=frame.index)
