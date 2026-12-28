"""Read a CSV of posts and make sure it has a text column."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd


def load_csv(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "text" not in frame.columns:
        text_parts = [column for column in ["caption", "comment", "comments"] if column in frame.columns]
        if not text_parts:
            raise ValueError("Input must contain text, caption, comment, or comments")
        frame["text"] = frame[text_parts].fillna("").agg(" ".join, axis=1)
    return frame


def collect(input_path: str | Path, output: str | Path) -> Path:
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    load_csv(input_path).to_csv(destination, index=False)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="data/raw/philips_social.csv")
    args = parser.parse_args()
    print(f"Wrote {collect(args.input, args.output)}")
