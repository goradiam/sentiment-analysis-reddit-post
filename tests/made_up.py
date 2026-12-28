"""Invented posts, used only to test the text code. Never use them to train or judge a real model."""
from pathlib import Path
import pandas as pd
from src.data.ingestion import load_csv

TINY = [
    ("Philips airfryer is brilliant for weeknight dinners!", "positive"),
    ("The new Sonicare is gentle and my teeth feel cleaner.", "positive"),
    ("Love the design, but delivery took longer than expected.", "neutral"),
    ("My blender stopped working after two weeks. Very disappointed.", "negative"),
    ("Can someone share the warranty details for this model?", "neutral"),
    ("Amazing coffee every morning with this machine.", "positive"),
    ("Customer support never replied to my message.", "negative"),
    ("The light is bright and easy to control from the app.", "positive"),
    ("Where can I buy replacement filters?", "neutral"),
    ("Air purifier is noisy and the filter is expensive.", "negative"),
]


def tiny_frame() -> pd.DataFrame:
    return pd.DataFrame(TINY, columns=["text", "sentiment"])


def posts_frame() -> pd.DataFrame:
    return load_csv(Path(__file__).parent / "fixtures" / "made_up_posts.csv")
