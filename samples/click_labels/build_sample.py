"""Synthetic click-labelled sample using the MIND file schema.

MIND (Microsoft News) ships two tab-separated files:
- news.tsv: news_id, category, subcategory, title, abstract, url, title_entities, abstract_entities
- behaviors.tsv: impression_id, user_id, time, history, impressions
  where impressions is a space-separated list of "newsID-1" (clicked) or "newsID-0" (shown, not clicked).

The real MIND data is not publicly downloadable from this environment, so this script generates
data with the same schema. The click rule is synthetic: a user clicks more often on their preferred
category, and less often lower in the list (position bias). Everything downstream is the labelling
step, which works the same way on real MIND files.

Outputs (samples/click_labels/):
- data/news.tsv, data/behaviors.tsv: synthetic files in MIND schema
- labelled_clicks.tsv: one row per shown item, with user, news, position and clicked label
- summary.md: click-through rate by category and position

Run from the repository root:
    python samples/click_labels/build_sample.py
"""
from __future__ import annotations
import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

CATEGORIES = {"sports": ["football", "tennis"], "tech": ["gadgets", "ai"], "finance": ["markets", "crypto"]}
HERE = Path(__file__).resolve().parent


def make_news(rng: random.Random, n_per_subcategory: int = 6) -> pd.DataFrame:
    rows = []
    counter = 1
    for category, subcategories in CATEGORIES.items():
        for sub in subcategories:
            for _ in range(n_per_subcategory):
                news_id = f"N{counter:05d}"
                rows.append({
                    "news_id": news_id, "category": category, "subcategory": sub,
                    "title": f"Synthetic {sub} story {counter}", "abstract": "", "url": "",
                    "title_entities": "[]", "abstract_entities": "[]",
                })
                counter += 1
    return pd.DataFrame(rows)


def click_probability(user_pref: str, news_category: str, position: int) -> float:
    base = 0.35 if news_category == user_pref else 0.08
    return base / (1 + 0.3 * position)  # lower positions are seen less and clicked less


def make_behaviors(news: pd.DataFrame, rng: random.Random, n_users: int = 40, n_impressions: int = 600,
                   list_size: int = 5) -> pd.DataFrame:
    prefs = {f"U{u:04d}": rng.choice(list(CATEGORIES)) for u in range(1, n_users + 1)}
    start = datetime(2019, 11, 9, 8, 0, 0)
    rows = []
    for i in range(1, n_impressions + 1):
        user = rng.choice(list(prefs))
        shown = rng.sample(list(news["news_id"]), list_size)
        category_of = dict(zip(news["news_id"], news["category"]))
        entries = []
        for position, news_id in enumerate(shown, start=1):
            clicked = rng.random() < click_probability(prefs[user], category_of[news_id], position)
            entries.append(f"{news_id}-{int(clicked)}")
        when = start + timedelta(minutes=i * 3)
        rows.append({"impression_id": str(i), "user_id": user, "time": when.strftime("%m/%d/%Y %I:%M:%S %p"),
                     "history": "", "impressions": " ".join(entries)})
    return pd.DataFrame(rows)


def label_rows(behaviors: pd.DataFrame, news: pd.DataFrame) -> pd.DataFrame:
    """Expand each impression into one labelled row per shown item."""
    category_of = dict(zip(news["news_id"], news["category"]))
    rows = []
    for record in behaviors.itertuples(index=False):
        for position, token in enumerate(record.impressions.split(), start=1):
            news_id, label = token.rsplit("-", 1)
            rows.append({"impression_id": record.impression_id, "user_id": record.user_id,
                         "news_id": news_id, "news_category": category_of.get(news_id, ""),
                         "position": position, "clicked": int(label)})
    return pd.DataFrame(rows)


def markdown_table(frame: pd.DataFrame, index_name: str) -> list[str]:
    lines = [f"| {index_name} | rate | count |", "|---|---:|---:|"]
    for key, row in frame.iterrows():
        lines.append(f"| {key} | {row['mean']:.3f} | {int(row['count'])} |")
    return lines


def write_summary(path: Path, labelled: pd.DataFrame) -> None:
    overall = labelled["clicked"].mean()
    by_cat = labelled.groupby("news_category")["clicked"].agg(["mean", "count"])
    by_pos = labelled.groupby("position")["clicked"].agg(["mean", "count"])
    lines = ["# Click-labelled sample (synthetic, MIND schema)", "",
             f"Rows (shown items): {len(labelled):,}. Overall click-through rate: {overall:.3f}.", "",
             "## Click-through rate by news category", ""] + markdown_table(by_cat, "category") + ["",
             "## Click-through rate by position", ""] + markdown_table(by_pos, "position") + ["",
             "Position bias is visible: the top slot has the highest rate, and the rate falls overall as position rises. The curve is not strictly monotonic, because of sampling noise. "
             "The generator also makes users click their preferred category more. That preference is per user, "
             "so it does not show in the category table above. It would need a per-user view to measure. "
             "All of this comes from the synthetic generator, so it checks the labelling step, not real behaviour."]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", default=str(HERE))
    args = parser.parse_args()
    rng = random.Random(args.seed)
    out = Path(args.out)
    (out / "data").mkdir(parents=True, exist_ok=True)
    news = make_news(rng)
    behaviors = make_behaviors(news, rng)
    news.to_csv(out / "data" / "news.tsv", sep="\t", index=False)
    behaviors.to_csv(out / "data" / "behaviors.tsv", sep="\t", index=False)
    labelled = label_rows(behaviors, news)
    labelled.to_csv(out / "labelled_clicks.tsv", sep="\t", index=False)
    write_summary(out / "summary.md", labelled)
    print(f"news={len(news)} impressions={len(behaviors)} labelled_rows={len(labelled)} "
          f"ctr={labelled['clicked'].mean():.3f}")


if __name__ == "__main__":
    main()
