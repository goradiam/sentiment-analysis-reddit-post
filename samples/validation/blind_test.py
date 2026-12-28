"""Blind-month test script for docs/BLIND_MONTH_TEST_PLAN.md.

    python -m samples.validation.blind_test baseline
        Run the tests on the two sampling months and check the known results.
    python -m samples.validation.blind_test edits --month YYYY-MM --dump FILE --out FILE
        Count edits per keyword from one MediaWiki history file.
    python -m samples.validation.blind_test views --month YYYY-MM --out FILE
        Fetch pageviews for every known title.
    python -m samples.validation.blind_test evaluate --edits FILE --views FILE --out FILE
        Run the three tests on the blind month.

Anything touching the blind month is refused until the plan records a freeze commit, and
refused again if a frozen file has changed since. Outputs are never overwritten.
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import random
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

from scipy.stats import binom, rankdata, spearmanr

from samples.validation.pageview_comparison import (
    COUNTS, DEFAULT_RULES, DRIFT, MONTHS, USER_AGENT, VIEWS, combined, keyword_titles,
)
from src.data.mediawiki_history import (
    monthly_candidates, month_from_name, select_article_pages, title_map,
)
from src.data.wiki_pageviews import ArticleMissing, fetch_monthly

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs" / "BLIND_MONTH_TEST_PLAN.md"
BLIND_MONTH = "2026-08"
EXCLUDED = ("Philips", "Respironics")  # their blind-month pageviews may have been seen
SEED, SHUFFLES, ALPHA = 42, 10_000, 0.05
MIN_LEVEL, MIN_STABILITY, MIN_PAIRS = 0.50, 0.80, 12
DUMP_FIELDS, MAX_MALFORMED = 78, 0.001
FROZEN = (
    "samples/validation/blind_test.py", "samples/validation/pageview_comparison.py",
    "samples/validation/results_2018_08_2024_08.json", "samples/validation/pageviews_by_title.json",
    "samples/clickstream_drift/terms.tsv", "samples/clickstream_drift/terms_by_period.tsv",
    "src/data/mediawiki_history.py", "src/data/title_periods.py", "src/data/wiki_pageviews.py",
)


# --- the three tests -------------------------------------------------------------------

def _correlation(a: list[float], b: list[float]) -> float:
    if len(set(a)) < 2 or len(set(b)) < 2:
        raise ValueError("cannot rank a column with a single value")
    return float(spearmanr(a, b)[0])


def level_test(edits: list[int], views: list[int]) -> dict:
    """Test 1: articles read more are edited more, within one month."""
    observed = _correlation(edits, views)
    ranks_e, ranks_v = rankdata(edits).tolist(), rankdata(views).tolist()
    target = sum(x * y for x, y in zip(ranks_e, ranks_v))
    rng, hits = random.Random(SEED), 0
    for _ in range(SHUFFLES):
        rng.shuffle(ranks_v)
        hits += sum(x * y for x, y in zip(ranks_e, ranks_v)) >= target - 1e-9
    p_value = (hits + 1) / (SHUFFLES + 1)
    return {"correlation": observed, "p_value": p_value, "n": len(edits),
            "passed": observed >= MIN_LEVEL and p_value < ALPHA}


def needed_agreements(n: int) -> int:
    """Smallest count whose one-sided binomial probability is at most 5%."""
    return next(k for k in range(n + 1) if binom.sf(k - 1, n, 0.5) <= ALPHA)


def direction_test(before: dict, after: dict) -> dict:
    """Test 2: changes in edits follow changes in views."""
    agree, differ = [], []
    for keyword in after:
        edits = after[keyword]["edits"] - before[keyword]["edits"]
        views = after[keyword]["views"] - before[keyword]["views"]
        if edits and views:
            (agree if (edits > 0) == (views > 0) else differ).append(keyword)
    n = len(agree) + len(differ)
    enough = n >= MIN_PAIRS
    needed = needed_agreements(n) if enough else None
    return {"agree": agree, "differ": differ, "n": n, "needed": needed,
            "passed": len(agree) >= needed if enough else None}


def stability_test(before: list[int], after: list[int]) -> dict:
    """Test 3: the readership ranking is stable."""
    value = _correlation(before, after)
    return {"correlation": value, "n": len(after), "passed": value >= MIN_STABILITY}


def run_tests(before: dict, after: dict) -> dict:
    """Run all three tests. Months map keyword to {"edits": int, "views": int or None}."""
    if set(before) != set(after):
        raise ValueError("the two months have different keywords")
    dropped = [k for k in after if k not in EXCLUDED
               and (after[k]["views"] is None or before[k]["views"] is None)]
    keep = [k for k in after if k not in EXCLUDED and k not in dropped]
    old, new = {k: before[k] for k in keep}, {k: after[k] for k in keep}
    return {
        "keywords": len(keep), "excluded": list(EXCLUDED), "dropped_no_views": dropped,
        "test_1_primary": level_test([new[k]["edits"] for k in keep], [new[k]["views"] for k in keep]),
        "test_2": direction_test(old, new),
        "test_3": stability_test([old[k]["views"] for k in keep], [new[k]["views"] for k in keep]),
        "excluded_values": {k: {"before": before[k], "after": after[k]} for k in EXCLUDED if k in after},
    }


# --- data ------------------------------------------------------------------------------

def _titles() -> dict[str, list[str]]:
    return keyword_titles(DRIFT / "terms.tsv", DRIFT / "terms_by_period.tsv")


def sampling_month(month: str) -> dict:
    counts = json.loads(COUNTS.read_text(encoding="utf-8"))["grid"][DEFAULT_RULES][month]["counts"]
    views = json.loads(VIEWS.read_text(encoding="utf-8"))
    return {k: {"edits": counts.get(k, 0), "views": combined(names, views, month)}
            for k, names in _titles().items()}


def count_edits(dump: Path, month: str, terms: Path = DRIFT / "terms.tsv") -> dict:
    """Edits per keyword in one pass, with the default selection rules and integrity counts."""
    titles = title_map(terms)
    wanted = {title.encode() for title in titles}
    rows = malformed = article_edits = 0
    page_edits: Counter = Counter()
    kept: list[str] = []
    opener = bz2.open if str(dump).endswith(".bz2") else open
    with opener(dump, "rb") as fh:
        for line in fh:
            rows += 1
            if line.count(b"\t") + 1 != DUMP_FIELDS:
                malformed += 1
                continue
            fields = line.split(b"\t", 32)
            if fields[2] != b"revision" or fields[3] != b"create" or fields[31] != b"0":
                continue
            article_edits += 1
            page_edits[fields[28]] += 1
            if fields[29] in wanted or fields[30] in wanted:
                kept.append(line.decode("utf-8", errors="replace"))
    if not rows or malformed / rows > MAX_MALFORMED:
        raise ValueError(f"integrity check failed: {malformed} malformed of {rows} rows")
    selected = select_article_pages(monthly_candidates(kept, titles), month)
    pages: dict[int, str] = {page: key[0] for key, ids in selected.items() for page in ids}
    edits: Counter = Counter()
    for page, keyword in pages.items():
        edits[keyword] += page_edits[str(page).encode()]
    with Path(dump).open("rb") as fh:
        digest = hashlib.file_digest(fh, "sha256").hexdigest()
    return {"month": month, "file": Path(dump).name, "bytes": Path(dump).stat().st_size, "sha256": digest,
            "rows": rows, "malformed": malformed, "article_edits": article_edits,
            "selected_pages": {f"{k}|{t}": ids for (k, t), ids in sorted(selected.items())},
            "edits": dict(sorted(edits.items()))}


def fetch_views(month: str, path: Path) -> dict:
    """Fetch every known title for one month. Resumes from `path` if it was interrupted."""
    names = list(dict.fromkeys(n for group in _titles().values() for n in group))
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"month": month, "views": {}}
    if data["month"] != month:
        raise ValueError(f"{path} holds {data['month']}, not {month}")
    for name in names:
        if name in data["views"]:
            continue
        try:
            data["views"][name] = fetch_monthly(name, month, month, USER_AGENT)[month]
        except ArticleMissing:
            data["views"][name] = None
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        time.sleep(2)
    return data


# --- freeze guard ----------------------------------------------------------------------

def freeze_commit(plan: Path = PLAN) -> str | None:
    found = re.search(r"^\*\*Freeze commit:\*\* `([0-9a-f]{40})`", plan.read_text(encoding="utf-8"), re.M)
    return found.group(1) if found else None


def require_freeze(month: str) -> str | None:
    """Stop unless the plan is frozen and no frozen file has changed. Sampling months are free."""
    if month in MONTHS:
        return None
    if month != BLIND_MONTH:
        raise SystemExit(f"refused: {month} is neither a sampling month nor the blind month")
    commit = freeze_commit()
    if not commit:
        raise SystemExit("refused: the plan has no freeze commit")
    result = subprocess.run(["git", "diff", "--name-only", commit, "--", *FROZEN], cwd=ROOT,
                            capture_output=True, text=True, check=False)
    if result.returncode:
        raise SystemExit(f"refused: cannot compare with the freeze commit: {result.stderr.strip()}")
    if result.stdout.strip():
        raise SystemExit("refused: frozen files changed since the freeze:\n" + result.stdout.strip())
    return commit


def _write_new(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8") as fh:  # "x" fails if the file exists
        fh.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


# --- commands --------------------------------------------------------------------------

def baseline() -> dict:
    """The tests on the sampling months, checked against the results in the plan."""
    first, second = (sampling_month(m) for m in MONTHS)
    result = run_tests(first, second)
    keep = [k for k in first if k not in EXCLUDED]
    early = level_test([first[k]["edits"] for k in keep], [first[k]["views"] for k in keep])
    got = (round(early["correlation"], 2), round(result["test_1_primary"]["correlation"], 2),
           len(result["test_2"]["agree"]), result["test_2"]["n"], round(result["test_3"]["correlation"], 2))
    if got != (0.63, 0.78, 10, 19, 0.92):
        raise SystemExit(f"baseline does not match the plan: {got}")
    return {"test_1_2018_08": early, "2018_08_to_2024_08": result}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("baseline")
    edits = sub.add_parser("edits")
    edits.add_argument("--dump", type=Path, required=True)
    views = sub.add_parser("views")
    for command in (edits, views):
        command.add_argument("--month", required=True)
        command.add_argument("--out", type=Path, required=True)
    evaluate = sub.add_parser("evaluate")
    for name in ("--edits", "--views", "--out"):
        evaluate.add_argument(name, type=Path, required=True)
    args = parser.parse_args(argv)

    if args.command == "baseline":
        print(json.dumps(baseline(), indent=1))
    elif args.command == "edits":
        require_freeze(args.month)
        if args.month in MONTHS and month_from_name(args.dump) == BLIND_MONTH:
            raise SystemExit("refused: the file name says this is the blind month")
        if args.out.exists():
            raise SystemExit(f"refused: {args.out} exists")
        _write_new(args.out, count_edits(args.dump, args.month))
    elif args.command == "views":
        require_freeze(args.month)
        fetch_views(args.month, args.out)
    else:
        commit = require_freeze(BLIND_MONTH)
        edit_data, view_data = (json.loads(p.read_text(encoding="utf-8")) for p in (args.edits, args.views))
        if {edit_data["month"], view_data["month"]} != {BLIND_MONTH}:
            raise SystemExit("refused: both input files must be for the blind month")
        titles = _titles()
        by_title = {name: {BLIND_MONTH: value} for name, value in view_data["views"].items()}
        after = {k: {"edits": edit_data["edits"].get(k, 0), "views": combined(names, by_title, BLIND_MONTH)}
                 for k, names in titles.items()}
        result = {"blind_month": BLIND_MONTH, "compared_with": MONTHS[1], "freeze_commit": commit,
                  **run_tests(sampling_month(MONTHS[1]), after), "values": after}
        _write_new(args.out, result)
        print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
