"""Monthly page views for every keyword since 2018, for the dashboard's trend chart.

    python -m samples.validation.pageview_trends --fetch   # fetch, resuming where it stopped
    python -m samples.validation.pageview_trends           # rebuild the CSV from the saved data

One request per title covers the whole range. The chart uses views without known bots, because bots
create false peaks: Magnavox in 2022-07 had 66,417 views, of which 7% were people. Views are given per million views of English
Wikipedia, so that a change in total traffic does not look like a change in interest. Views through
other names for the article are added; `dashboard_redirects.py` decides which. Months in which a
name led to a different article are left out; see `redirect_targets.py`.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.request

from samples import subject
from samples.validation.build_attention import topic_groups
from samples.validation.pageview_comparison import DRIFT, HERE, USER_AGENT, keyword_titles
from src.data.wiki_pageviews import ArticleMissing, PageviewError, fetch_monthly, month_bounds

FIRST, LAST = "2018-01", "2026-11"
# Kept unopened until its test has run. The neighbour and redirect views use LAST too, so they are
# covered as well. See docs/BLIND_MONTH_HISTORY.md.
NEXT_BLIND_MONTH = "2027-03"
AGENTS = ("all-agents", "user")  # "user" leaves out known bots, and is what the chart shows
RAW = subject.file(HERE / "pageview_trends_raw.json", "views_raw.json")
OUTPUT = subject.file(HERE.parents[1] / "data" / "static" / "wikipedia_trends.csv", "trends.csv")
TOTALS_URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access"
PAUSE = 2.0


def months(first: str = FIRST, last: str = LAST) -> list[str]:
    year, month = map(int, first.split("-"))
    found = []
    while f"{year:04d}-{month:02d}" <= last:
        found.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return found


def fetch_totals(agent: str, opener=urllib.request.urlopen, sleep=time.sleep) -> dict[str, int]:
    """Total English Wikipedia views per month. Waits as told when rate-limited."""
    start, end = month_bounds(FIRST, LAST)
    request = urllib.request.Request(f"{TOTALS_URL}/{agent}/monthly/{start}/{end}", headers={"User-Agent": USER_AGENT})
    for _ in range(6):
        try:
            with opener(request, timeout=60) as response:
                items = json.load(response)["items"]
            return {f"{i['timestamp'][:4]}-{i['timestamp'][4:6]}": i["views"] for i in items}
        except urllib.error.HTTPError as error:
            if error.code != 429:
                raise
            sleep(int(error.headers.get("Retry-After") or 60) + 1)
    raise PageviewError("totals: still rate-limited")


def check_blind(last: str = LAST) -> None:
    """Refuse a range that would open the blind month."""
    if last >= NEXT_BLIND_MONTH:
        raise SystemExit(f"{NEXT_BLIND_MONTH} is the blind month; the charts must stop before it until its test has run")


check_blind()


def titles() -> dict[str, list[str]]:
    return keyword_titles(subject.file(DRIFT / "terms.tsv"), subject.file(DRIFT / "terms_by_period.tsv"))


def fetch() -> None:
    raw = json.loads(RAW.read_text(encoding="utf-8")) if RAW.exists() else {a: {"total": {}, "titles": {}} for a in AGENTS}
    for agent in AGENTS:
        if not raw[agent]["total"]:
            raw[agent]["total"] = fetch_totals(agent)
        for name in dict.fromkeys(n for group in titles().values() for n in group):
            if name in raw[agent]["titles"]:
                continue
            time.sleep(PAUSE)
            try:
                raw[agent]["titles"][name] = fetch_monthly(name, FIRST, LAST, USER_AGENT, agent=agent)
            except ArticleMissing:
                raw[agent]["titles"][name] = {}
            RAW.write_text(json.dumps(raw, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            print(agent, name, len(raw[agent]["titles"][name]), flush=True)


def without_misdirected(raw: dict, agent: str = "user") -> dict:
    """The same data without the months in which a main title led to a different article."""
    from samples.validation.redirect_targets import misdirected, was_away  # it imports this module
    away = {name: stretches for names in misdirected().values() for name, stretches in names.items()}
    kept = {name: {month: v for month, v in views.items() if not was_away(month, away.get(name, []))}
            for name, views in raw[agent]["titles"].items()}
    return {agent: {"total": raw[agent]["total"], "titles": kept}}


def rows(raw: dict, agent: str = "user", redirects: dict | None = None) -> list[dict]:
    """One row per keyword and month. A month where no title has data is left out, not set to zero.

    `redirects` holds views to add per keyword and month. Without it, only the main titles count."""
    groups, data = topic_groups(subject.file(DRIFT / "terms.tsv")), raw[agent]
    result = []
    for keyword, names in titles().items():
        for month in months():
            found = [data["titles"][name][month] for name in names if month in data["titles"][name]]
            if found:
                views = sum(found) + (redirects or {}).get(keyword, {}).get(month, 0)
                result.append({"keyword": keyword, "group": groups[keyword], "month": month, "views": views,
                               "per_million": round(views * 1_000_000 / data["total"][month], 4)})
    return result


def saved_rows(with_redirects: bool = True) -> list[dict]:
    """The table built from the saved data. The dashboard's version includes the redirects and leaves out misdirected months."""
    from samples.validation.dashboard_redirects import redirect_views  # it imports this module
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    return rows(without_misdirected(raw), redirects=redirect_views()) if with_redirects else rows(raw)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fetch", action="store_true")
    if parser.parse_args(argv).fetch:
        fetch()
    table = saved_rows()
    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)


if __name__ == "__main__":
    main()
