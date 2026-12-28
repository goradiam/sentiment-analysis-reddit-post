"""Check the comment and label files for the test set. Rules: docs/LABELLING_RULES.md.

    python -m src.data.labelling --comments FILE --labels FILE_A FILE_B
"""
from __future__ import annotations
import argparse
import re
from pathlib import Path
import pandas as pd
from sklearn.metrics import cohen_kappa_score

LABELS = ("positive", "neutral", "negative", "mixed", "unclear")
COMMENT_COLUMNS = ["comment_id", "writer", "product_type", "text", "permission"]
LABEL_COLUMNS = ["comment_id", "labeller", "label", "note"]
MIN_WRITERS, MAX_PER_WRITER, MIN_KAPPA = 10, 35, 0.70
PERSONAL = re.compile(r"[\w.+-]+@[\w-]+\.\w+|(?<!\w)@\w{3,}|\bu/\w{3,}|(?:\+?\d[ ().-]?){9,}")


def read(path: str | Path, columns: list[str]) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(frame.columns) != columns:
        raise ValueError(f"{path}: expected the columns {columns}")
    return frame.apply(lambda column: column.str.strip())


def check_comments(frame: pd.DataFrame) -> list[str]:
    """Problems in the comments file, naming comment IDs and never the text."""
    normal = frame["text"].str.lower().str.replace(r"\W+", " ", regex=True).str.strip()
    checks = {
        "repeated or missing comment_id": frame["comment_id"].duplicated(keep=False) | frame["comment_id"].eq(""),
        "missing writer code": frame["writer"].eq(""),
        "no signed permission": frame["permission"].str.lower().ne("yes"),
        "empty text": normal.eq(""),
        "repeated text": normal.ne("") & normal.duplicated(keep=False),
        "possible personal details": frame["text"].str.contains(PERSONAL),
    }
    problems = [f"{name}: {', '.join(frame.loc[bad, 'comment_id'])}" for name, bad in checks.items() if bad.any()]
    counts = frame.loc[frame["writer"].ne(""), "writer"].value_counts()
    problems += [f"writer {code} has {n} comments, over the limit of {MAX_PER_WRITER}"
                 for code, n in counts.items() if n > MAX_PER_WRITER]
    if len(counts) < MIN_WRITERS:
        problems.append(f"only {len(counts)} writers; at least {MIN_WRITERS} are needed")
    return problems


def check_labels(labels: pd.DataFrame, comments: pd.DataFrame) -> list[str]:
    """Problems in one labeller's file."""
    writers = comments.drop_duplicates("comment_id").set_index("comment_id")["writer"]
    checks = {
        "unknown comment_id": ~labels["comment_id"].isin(writers.index),
        "labelled twice": labels["comment_id"].duplicated(keep=False),
        "not a valid label": ~labels["label"].isin(LABELS),
        "missing labeller code": labels["labeller"].eq(""),
        "labelled by its own writer": labels["labeller"].ne("") & labels["comment_id"].map(writers).eq(labels["labeller"]),
    }
    problems = [f"{name}: {', '.join(labels.loc[bad, 'comment_id'])}" for name, bad in checks.items() if bad.any()]
    if labels["labeller"].nunique() > 1:
        problems.append("more than one labeller in the file")
    return problems


def agreement(first: pd.DataFrame, second: pd.DataFrame) -> dict:
    """Agreement on the comments both people labelled, and the ones that need a third person."""
    both = first.merge(second, on="comment_id", suffixes=("_a", "_b"))
    if both.empty:
        raise ValueError("the two labellers have no comments in common")
    same = both["label_a"] == both["label_b"]
    # If both used one identical label throughout, kappa is undefined: there is nothing to tell apart.
    single = both["label_a"].nunique() == 1 and same.all()
    kappa = None if single else float(cohen_kappa_score(both["label_a"], both["label_b"]))
    return {"compared": len(both), "same": float(same.mean()), "kappa": kappa,
            "to_settle": both.loc[~same, "comment_id"].tolist()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--comments", required=True)
    parser.add_argument("--labels", nargs=2, metavar=("FILE_A", "FILE_B"))
    args = parser.parse_args(argv)
    comments = read(args.comments, COMMENT_COLUMNS)
    problems = check_comments(comments)
    print(f"{len(comments)} comments from {comments['writer'].nunique()} writers")
    if args.labels:
        files = [read(path, LABEL_COLUMNS) for path in args.labels]
        found = [f"{path}: {p}" for path, frame in zip(args.labels, files) for p in check_labels(frame, comments)]
        if set(files[0]["labeller"]) & set(files[1]["labeller"]):
            found.append("both label files come from the same labeller")
        problems += found
        if found:
            print("Agreement not measured: fix the label files first.")
        else:
            result = agreement(*files)
            kappa = result["kappa"]
            print(f"{result['compared']} labelled by both, {result['same']:.0%} the same, "
                  f"kappa {'undefined' if kappa is None else f'{kappa:.2f}'}")
            print("Needs a third person:", ", ".join(result["to_settle"]) or "none")
            if kappa is None or kappa < MIN_KAPPA:
                problems.append(f"agreement is below the limit of {MIN_KAPPA:.2f}: review the rules")
    for problem in problems:
        print("PROBLEM:", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
