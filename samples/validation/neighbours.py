"""Is a topic falling, or is its whole field? Compares each topic with the articles linked to it.

    python -m samples.validation.neighbours --choose 2018-08.tsv.gz 2024-08.tsv.gz   # pick neighbours
    python -m samples.validation.neighbours --fetch    # fetch their views, resuming where it stopped
    python -m samples.validation.neighbours            # report from the saved data

The idea is from Kämpf et al. 2015 (doi:10.1371/journal.pone.0141892), which divides a topic's views
by the average views of its linked articles. The plan, and the rule set before any views were
fetched, are in docs/WIKIPEDIA_METHODS_PLAN.md.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import time
from concurrent.futures import ProcessPoolExecutor
from statistics import median

import numpy as np

from samples.validation.pageview_comparison import HERE, USER_AGENT
from samples.validation.pageview_trends import FIRST, LAST, RAW, titles
from samples.validation.redirect_views import PAUSE, ask, by_month, change, underscore
from src.data.wiki_pageviews import ArticleMissing, fetch_monthly

TOPICS = ("Philips", "Respironics", "Sleep apnea", "CPAP", "ASML Holding")
WANTED, MIN_NEIGHBOURS = 20, 10
PERSON = re.compile(r"Category:(Living people|.*\d.* births)")
LOW, HIGH = 10, 90  # percentiles of the neighbours' changes
CHOSEN, VIEWS, RESULT = (HERE / f"neighbours{end}.json" for end in ("", "_views", "_result"))


def clicks(path: str, names: dict[str, list[str]]) -> dict[str, dict[str, int]]:
    """Clicks between each topic and every linked article, in both directions."""
    owner = {title: topic for topic, group in names.items() for title in group}
    found: dict[str, dict[str, int]] = {topic: {} for topic in names}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != 4 or parts[2] != "link":
                continue
            for topic, other in ((owner.get(parts[0]), parts[1]), (owner.get(parts[1]), parts[0])):
                if topic:
                    found[topic][other] = found[topic].get(other, 0) + int(parts[3])
    return found


def rank(first: dict[str, int], second: dict[str, int], skip: set[str]) -> list[str]:
    """Articles linked in both months, most clicked first. Clicks are shares, so both months count equally."""
    totals = sum(first.values()), sum(second.values())
    shared = (first.keys() & second.keys()) - skip
    return sorted(shared, key=lambda t: (-(first[t] / totals[0] + second[t] / totals[1]), t))


def suitable(pages: list[dict]) -> set[str]:
    """Articles that still have this name and are not about a person or a disambiguation page."""
    bad, seen = set(), set()
    for page in pages:  # one page can arrive in several parts
        title = underscore(page["title"])
        seen.add(title)
        categories = [c["title"] for c in page.get("categories", [])]
        if (page.get("missing") or page.get("redirect") or "disambiguation" in page.get("pageprops", {})
                or any(PERSON.fullmatch(c) for c in categories)):
            bad.add(title)
    return seen - bad


def describe(names: list[str]) -> list[dict]:
    pages: list[dict] = []
    for start in range(0, len(names), 50):
        base = {"action": "query", "format": "json", "formatversion": 2, "prop": "info|pageprops|categories",
                "ppprop": "disambiguation", "cllimit": "max", "titles": "|".join(names[start:start + 50])}
        more: dict = {}
        while True:
            data = ask(base | more)
            pages += data["query"]["pages"]
            if "continue" not in data:
                break
            more = data["continue"]
            time.sleep(PAUSE)
    return pages


def choose(paths: list[str]) -> dict[str, list[str]]:
    names = {topic: titles()[topic] for topic in TOPICS}
    tracked = {title for group in titles().values() for title in group}
    with ProcessPoolExecutor(2) as pool:
        first, second = pool.map(clicks, paths, [names, names])
    ranked = {topic: rank(first[topic], second[topic], tracked)[:WANTED * 2] for topic in TOPICS}
    kept = suitable(describe(sorted({title for group in ranked.values() for title in group})))
    return {topic: [title for title in group if title in kept][:WANTED] for topic, group in ranked.items()}


def fetch(chosen: dict[str, list[str]]) -> None:
    views = json.loads(VIEWS.read_text(encoding="utf-8")) if VIEWS.exists() else {}
    wanted = list(dict.fromkeys(title for group in chosen.values() for title in group))
    for title in wanted:
        if title in views:
            continue
        time.sleep(PAUSE)
        try:
            views[title] = fetch_monthly(title, FIRST, LAST, USER_AGENT, agent="user")
        except ArticleMissing:
            views[title] = {}
        VIEWS.write_text(json.dumps(views, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(len(views), "of", len(wanted), title, flush=True)


def report(chosen: dict, views: dict, raw: dict) -> list[dict]:
    rows = []
    for topic, group in chosen.items():
        missing = [title for title in group if title not in views]
        if missing:
            raise SystemExit(f"{len(missing)} neighbours of {topic} have no saved views yet; run --fetch")
        own = change(by_month(titles()[topic], raw["titles"]), raw["total"])
        # An article without views in every month of 2018 is new, so its rise would not be a rise in interest.
        usable = [t for t in group if all(views[t].get(f"2018-{m:02d}") for m in range(1, 12))]
        changes = {title: change(views[title], raw["total"]) for title in usable}
        row = {"topic": topic, "neighbours": len(usable), "change": round(own, 4)}
        if len(usable) < MIN_NEIGHBOURS:
            rows.append(row | {"verdict": "too few neighbours"})
            continue
        low, high = np.percentile(list(changes.values()), [LOW, HIGH])
        verdict = "fell more than its field" if own < low else "rose more than its field" if own > high else "moved with its field"
        pooled = change(by_month(usable, views), raw["total"])
        rows.append(row | {"field_median": round(median(changes.values()), 4), "field_low": round(float(low), 4),
                           "field_high": round(float(high), 4), "field_pooled": round(pooled, 4), "verdict": verdict,
                           "changes": {t: round(c, 4) for t, c in sorted(changes.items(), key=lambda x: x[1])}})
    return rows


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--choose", nargs=2, metavar=("CLICKSTREAM_2018_08", "CLICKSTREAM_2024_08"))
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args(argv)
    if args.choose:
        CHOSEN.write_text(json.dumps(choose(args.choose), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return
    chosen = json.loads(CHOSEN.read_text(encoding="utf-8"))
    if args.fetch:
        fetch(chosen)
        return
    rows = report(chosen, json.loads(VIEWS.read_text(encoding="utf-8")), json.loads(RAW.read_text(encoding="utf-8"))["user"])
    RESULT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("| Topic | Change 2018-2026 | Typical neighbour | Most neighbours (10th to 90th percentile) | Verdict |\n|---|---|---|---|---|")
    for r in rows:
        middle = f"{r['field_median']:+.0%} | {r['field_low']:+.0%} to {r['field_high']:+.0%}" if "field_median" in r else "- | -"
        print(f"| {r['topic']} | {r['change']:+.0%} | {middle} | {r['verdict']} |")


if __name__ == "__main__":
    main()
