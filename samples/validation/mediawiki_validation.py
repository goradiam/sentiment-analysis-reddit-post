"""Validation of the MediaWiki keyword counts on the two sampling months.

Runs three checks, all on the sampling months only (the held-out month is never read):
1. Control basket: unrelated article titles, drawn with a fixed seed, to measure
   changes that affect all articles (bots, mass creation, denominator shifts).
2. Sensitivity grid: the keyword counts under every on/off combination of the three
   selection rules (deleted-page skip, same-month recreations, exemption list), and under
   both denominators (article namespace and all namespaces).
3. Hand-audit sample: a stratified set of selected pages per month, for checking against
   the live API (the API calls are made by the audit step only, with a pause between calls).

Usage (from the repository root):
    PYTHONPATH=. python samples/validation/mediawiki_validation.py \
        --dump-2018 path/to/2018-08.tsv.bz2 --dump-2024 path/to/2024-08.tsv.bz2 \
        --terms samples/clickstream_drift/terms.tsv --out path/to/results.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from src.data.mediawiki_history import (
    ARTICLE_NAMESPACE, DELETED_EXEMPT_PAGES, PAGE_ENTITIES, monthly_candidates, open_dump,
    parse_row, select_article_pages, title_map,
)

SEED = 42
BASKET_SIZE = 30
MIN_CREATES = 20
MONTHS = ("2018-08", "2024-08")


def pass_one(dump: str, titles: dict, month: str):
    """Candidates for the keyword titles (one pass)."""
    with open_dump(dump) as fh:
        return monthly_candidates(fh, titles)


def pass_two(dump: str, keyword_pages: set[int]):
    """One pass: denominators, title creates for the basket, and events on candidate pages."""
    denominator = all_denominator = 0
    title_creates: Counter = Counter()
    page_events: Counter = Counter()
    with open_dump(dump) as fh:
        for line in fh:
            event = parse_row(line)
            if event is None:
                continue
            if event.entity == "revision" and event.event_type == "create":
                all_denominator += 1
                if event.namespace == ARTICLE_NAMESPACE:
                    denominator += 1
                    title_creates[event.title_historical] += 1
            if event.namespace == ARTICLE_NAMESPACE and event.entity in PAGE_ENTITIES and event.page_id in keyword_pages:
                page_events[(event.page_id, event.entity, event.event_type)] += 1
    return {"denominator": denominator, "all_denominator": all_denominator,
            "title_creates": title_creates, "page_events": page_events}


def keyword_counts(candidates, page_events, month: str, *, skip_deleted: bool, same_month: bool,
                   exempt: bool) -> Counter:
    selected = select_article_pages(
        candidates, month, skip_deleted=skip_deleted, same_month_recreations=same_month,
        exempt_pages=None if exempt else {},
    )
    counts: Counter = Counter()
    for (keyword, _title), pages in selected.items():
        for page_id in pages:
            counts[keyword] += page_events.get((page_id, "revision", "create"), 0)
    return counts, selected


def control_basket(creates_by_month: dict, terms_titles: set[str]) -> list[str]:
    """Unrelated titles with enough creates in both sampling months, drawn with a fixed seed."""
    first, second = creates_by_month[MONTHS[0]], creates_by_month[MONTHS[1]]
    eligible = sorted(
        title for title in set(first) & set(second)
        if first[title] >= MIN_CREATES and second[title] >= MIN_CREATES
        and title not in terms_titles and "Philips" not in title
    )
    return sorted(random.Random(SEED).sample(eligible, min(BASKET_SIZE, len(eligible))))


def audit_sample(selected, counts, per_month: int = 10) -> list[dict]:
    """Stratified rows: spread across the count range, one list per keyword title."""
    rows = sorted(selected.items(), key=lambda item: counts.get(item[0][0], 0))
    if len(rows) <= per_month:
        chosen = rows
    else:
        step = (len(rows) - 1) / (per_month - 1)
        chosen = [rows[round(i * step)] for i in range(per_month)]
    return [{"keyword": keyword, "title": title, "page_ids": pages} for (keyword, title), pages in chosen]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validation of the MediaWiki keyword counts (sampling months only).")
    parser.add_argument("--dump-2018", required=True)
    parser.add_argument("--dump-2024", required=True)
    parser.add_argument("--terms", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    dumps = {MONTHS[0]: args.dump_2018, MONTHS[1]: args.dump_2024}
    titles = title_map(args.terms)
    terms_titles = set(titles)

    results: dict = {"seed": SEED, "months": {}, "grid": {}, "basket": {}, "audit": {}}
    candidates_by_month, pass_two_by_month = {}, {}
    for month, dump in dumps.items():
        candidates = pass_one(dump, titles, month)
        candidates_by_month[month] = candidates
        keyword_pages = {key[2] for key in candidates}
        pass_two_by_month[month] = pass_two(dump, keyword_pages)

    creates_by_month = {m: pass_two_by_month[m]["title_creates"] for m in dumps}
    basket = control_basket(creates_by_month, terms_titles)
    results["basket"] = {
        "titles": basket,
        "rates": {m: {t: creates_by_month[m][t] * 1e6 / pass_two_by_month[m]["denominator"] for t in basket} for m in dumps},
    }

    for month in dumps:
        p2 = pass_two_by_month[month]
        results["months"][month] = {"denominator": p2["denominator"], "all_denominator": p2["all_denominator"]}
        for skip, same, exempt in itertools.product([True, False], repeat=3):
            name = f"skip_deleted={skip},same_month={same},exempt={exempt}"
            counts, selected = keyword_counts(candidates_by_month[month], p2["page_events"], month,
                                              skip_deleted=skip, same_month=same, exempt=exempt)
            entry = results["grid"].setdefault(name, {})
            entry.setdefault(month, {})["counts"] = dict(sorted(counts.items()))
            entry[month]["per_million_article"] = {
                k: v * 1e6 / p2["denominator"] for k, v in sorted(counts.items())}
            entry[month]["per_million_all"] = {
                k: v * 1e6 / p2["all_denominator"] for k, v in sorted(counts.items())}
            if skip and same and exempt:
                results["audit"][month] = audit_sample(selected, counts)

    Path(args.out).write_text(json.dumps(results, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"wrote {args.out}: basket {len(basket)} titles; grid {len(results['grid'])} rule combinations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
