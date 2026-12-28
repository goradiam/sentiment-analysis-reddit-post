"""Compare pageviews with the selected edit counts, combining every known title of a keyword.

Views are recorded under the title a reader requested, so a renamed article has its views
split across titles. For each keyword the same set of titles is summed in both sampling months.

Usage (from the repository root):
    python -m samples.validation.pageview_comparison --fetch   # fetch titles not yet saved
    python -m samples.validation.pageview_comparison           # compare from the saved views
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

from src.data.title_periods import load_overrides
from src.data.wiki_pageviews import ArticleMissing, fetch_monthly

HERE = Path(__file__).resolve().parent
DRIFT = HERE.parent / "clickstream_drift"
MONTHS = ("2018-08", "2024-08")
VIEWS = HERE / "pageviews_by_title.json"
COUNTS = HERE / "results_2018_08_2024_08.json"
DEFAULT_RULES = "skip_deleted=True,same_month=True,exempt=True"
USER_AGENT = "pageview-research-client/1.0 (generic research sample; contact not provided)"
# Seen in the 2018-08 MediaWiki history dump (page 65880), not in terms_by_period.tsv.
EXTRA_TITLES = {"Cassette tape": ["Compact_Cassette"]}


def keyword_titles(terms: Path, overrides: Path) -> dict[str, list[str]]:
    """Every known title per keyword, first title first, without repeats."""
    titles: dict[str, list[str]] = {}
    with terms.open(encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if len(row) >= 2 and row[1]:
                titles[row[0]] = row[1].split("|")
    for item in load_overrides(overrides):
        titles[item.keyword].extend(item.titles)
    for keyword, extra in EXTRA_TITLES.items():
        if keyword in titles:
            titles[keyword].extend(extra)
    return {keyword: list(dict.fromkeys(names)) for keyword, names in titles.items()}


def combined(names: list[str], views: dict[str, dict], month: str) -> int | None:
    """Sum a keyword's titles for one month. None when no title has data."""
    found = [views[name][month] for name in names if views[name][month] is not None]
    return sum(found) if found else None


def compare(titles: dict, views: dict, counts: dict) -> list[dict]:
    rows = []
    for keyword, names in titles.items():
        before, after = (combined(names, views, month) for month in MONTHS)
        edits = [counts[month]["counts"].get(keyword, 0) for month in MONTHS]
        same = None
        if before is not None and after is not None and before != after and edits[0] != edits[1]:
            same = (after > before) == (edits[1] > edits[0])
        rows.append({"keyword": keyword, "titles": names, "views": [before, after],
                     "first_title_views": [views[names[0]][month] for month in MONTHS],
                     "edits": edits, "same_direction": same})
    return rows


def fetch_missing(titles: dict, views: dict, path: Path) -> None:
    """Fetch the title and month pairs not saved yet, saving after each one."""
    for name in dict.fromkeys(n for names in titles.values() for n in names):
        for month in MONTHS:
            if month in views.setdefault(name, {}):
                continue
            try:
                views[name][month] = fetch_monthly(name, month, month, USER_AGENT).get(month)
            except ArticleMissing:
                views[name][month] = None
            path.write_text(json.dumps(views, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            print(name, month, views[name][month], flush=True)
            time.sleep(2)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fetch", action="store_true", help="fetch titles that are not saved yet")
    args = parser.parse_args(argv)
    titles = keyword_titles(DRIFT / "terms.tsv", DRIFT / "terms_by_period.tsv")
    views = json.loads(VIEWS.read_text(encoding="utf-8")) if VIEWS.exists() else {}
    if args.fetch:
        fetch_missing(titles, views, VIEWS)
    counts = json.loads(COUNTS.read_text(encoding="utf-8"))["grid"][DEFAULT_RULES]
    rows = compare(titles, views, counts)
    print("| Keyword | Views 2018-08 | Views 2024-08 | Edits 2018-08 | Edits 2024-08 | Same direction |")
    print("|---|---|---|---|---|---|")
    show = {True: "yes", False: "no", None: "-"}
    for row in rows:
        cells = ["no data" if v is None else f"{v:,}" for v in row["views"]]
        print(f"| {row['keyword']} | {cells[0]} | {cells[1]} | {row['edits'][0]} | {row['edits'][1]} "
              f"| {show[row['same_direction']]} |")
    for label, value in (("agree", True), ("disagree", False)):
        names = [r["keyword"] for r in rows if r["same_direction"] is value]
        print(f"\n{label}: {len(names)} ({', '.join(names)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
