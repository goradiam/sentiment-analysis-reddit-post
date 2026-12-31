"""Ingestion helpers for the bundled static dataset and demo data."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

DEMO_ROWS = [
    ("Philips airfryer is brilliant for weeknight dinners!", "#airfryer #philips", "positive"),
    ("The new Sonicare is gentle and my teeth feel cleaner.", "#sonicare #oralcare", "positive"),
    ("Love the design, but delivery took longer than expected.", "#philips", "neutral"),
    ("My blender stopped working after two weeks. Very disappointed.", "#kitchen", "negative"),
    ("Can someone share the warranty details for this model?", "#help #philips", "neutral"),
    ("Amazing coffee every morning with this machine.", "#coffee #philips", "positive"),
    ("Customer support never replied to my message.", "#support", "negative"),
    ("The light is bright and easy to control from the app.", "#smartlighting", "positive"),
    ("Where can I buy replacement filters?", "#airpurifier", "neutral"),
    ("Air purifier is noisy and the filter is expensive.", "#airpurifier", "negative"),
]


def demo_frame(repeats: int = 20) -> pd.DataFrame:
    rows = DEMO_ROWS * repeats
    return pd.DataFrame(rows, columns=["text", "hashtags", "sentiment"]).assign(
        post_id=lambda frame: range(1, len(frame) + 1),
        source="demo",
        created_at=pd.Timestamp.utcnow(),
    )


def load_csv(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "text" not in frame.columns:
        text_parts = [column for column in ["caption", "comment", "comments"] if column in frame.columns]
        if not text_parts:
            raise ValueError("Input must contain text, caption, comment, or comments")
        frame["text"] = frame[text_parts].fillna("").agg(" ".join, axis=1)
    return frame


def static_frame() -> pd.DataFrame:
    return load_csv(Path("data/static/reddit_posts.csv"))


def collect(output: str | Path, demo: bool = False, input_path: str | None = None,
            static: bool = False) -> Path:
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if static:
        frame = static_frame()
    elif demo:
        frame = demo_frame()
    else:
        frame = load_csv(input_path or destination)
    frame.to_csv(destination, index=False)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Generate a small synthetic dataset")
    parser.add_argument("--static", action="store_true", help="Use the bundled static dataset")
    parser.add_argument("--input")
    parser.add_argument("--output", default="data/raw/philips_social.csv")
    args = parser.parse_args()
    if args.static:
        static_frame().to_csv(args.output, index=False)
        print(f"Wrote {args.output}")
    else:
        print(f"Wrote {collect(args.output, args.demo, args.input, static=args.static or not args.demo)}")
