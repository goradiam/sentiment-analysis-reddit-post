"""Do we miss page views that arrive through redirects?

Views are recorded under the title a reader requested, so a visit through "Philips NV" is not in
the figures for "Philips". The trend table adds only the titles listed by hand. This check adds
every current redirect and reports what changes. It does not change the trend table.

    python -m samples.validation.redirect_views --list    # save the current redirects
    python -m samples.validation.redirect_views --fetch   # fetch their views, resuming where it stopped
    python -m samples.validation.redirect_views           # report from the saved data

Rules set before any views were seen: a topic is affected if redirects add 5% or more to its views,
or move its 2018 to 2026 change by 5 points or more. Redirects to one section of an article may be
about a narrower topic, so they are reported separately and do not count towards the rule.
"""
from __future__ import annotations

import argparse
import datetime
import json
import time
import urllib.error
import urllib.parse
import urllib.request

from samples import subject
from samples.validation.pageview_comparison import HERE, USER_AGENT
from samples.validation.pageview_trends import FIRST, LAST, RAW, titles
from src.data.wiki_pageviews import ArticleMissing, PageviewError, fetch_monthly

API = "https://en.wikipedia.org/w/api.php"
LISTS = subject.file(HERE / "redirects_by_article.json", "redirects.json")
VIEWS = subject.file(HERE / "redirect_views_raw.json", "redirect_views.json")
RESULT = subject.file(HERE / "redirect_views_result.json")
MIN_GAIN, MIN_TREND_SHIFT = 0.05, 0.05
PAUSE = 1.0


def underscore(title: str) -> str:
    return title.replace(" ", "_")


def ask(params: dict) -> dict:
    """One API call. Waits as told when rate-limited."""
    url = f"{API}?{urllib.parse.urlencode(params)}"
    for _ in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code != 429:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 60) + 1)
    raise PageviewError("redirect list: still rate-limited")


def list_redirects() -> dict:
    """Current article redirects for every title we use. Old titles are followed to their article."""
    names = sorted({name for group in titles().values() for name in group})
    current, found = {name: name for name in names}, {}
    base = {"action": "query", "format": "json", "formatversion": 2, "titles": "|".join(names), "redirects": 1,
            "prop": "redirects", "rdlimit": "max", "rdnamespace": 0, "rdprop": "title|fragment"}
    more: dict = {}
    while True:
        data = ask(base | more)
        for item in data["query"].get("redirects", []):
            current[underscore(item["from"])] = underscore(item["to"])
        for page in data["query"]["pages"]:
            entry = found.setdefault(underscore(page["title"]), {})
            entry.update({underscore(r["title"]): bool(r.get("fragment")) for r in page.get("redirects", [])})
        if "continue" not in data:
            break
        more = data["continue"]
        time.sleep(PAUSE)
    return {"read_on": datetime.date.today().isoformat(), "current_title": current, "to_section": found}


def extra_titles(lists: dict) -> dict[str, dict[str, bool]]:
    """Per keyword, the redirects not already counted for any keyword, and whether each is to a section."""
    counted = {name for group in titles().values() for name in group}
    result = {}
    for keyword, names in titles().items():
        articles = {lists["current_title"].get(name, name) for name in names}
        result[keyword] = {title: section for article in sorted(articles)
                           for title, section in lists["to_section"].get(article, {}).items() if title not in counted}
    return result


def fetch(lists: dict) -> None:
    views = json.loads(VIEWS.read_text(encoding="utf-8")) if VIEWS.exists() else {}
    wanted = list(dict.fromkeys(t for group in extra_titles(lists).values() for t in group))
    for title in wanted:
        if title in views:
            continue
        time.sleep(PAUSE)
        try:
            views[title] = fetch_monthly(title, FIRST, LAST, USER_AGENT, agent="user")
        except ArticleMissing:
            views[title] = {}
        VIEWS.write_text(json.dumps(views, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(len(views), "of", len(wanted), title, sum(views[title].values()), flush=True)


def by_month(names, views: dict) -> dict[str, int]:
    total: dict[str, int] = {}
    for name in names:
        for month, value in views.get(name, {}).items():
            total[month] = total.get(month, 0) + value
    return total


def change(series: dict[str, int], totals: dict[str, int]) -> float | None:
    """Change in the share of all views, January to November 2018 against the same months of 2026."""
    shares = []
    for year in ("2018", "2026"):
        span = [f"{year}-{month:02d}" for month in range(1, 12)]
        shares.append(sum(series.get(m, 0) for m in span) / sum(totals[m] for m in span))
    return shares[1] / shares[0] - 1 if shares[0] else None


def report(lists: dict, views: dict, raw: dict) -> list[dict]:
    rows = []
    for keyword, extras in extra_titles(lists).items():
        missing = [title for title in extras if title not in views]
        if missing:
            raise SystemExit(f"{len(missing)} redirects of {keyword} have no saved views yet; run --fetch")
        base = by_month(titles()[keyword], raw["titles"])
        same = by_month([t for t, section in extras.items() if not section], views)
        section = by_month([t for t, is_section in extras.items() if is_section], views)
        both = {m: base.get(m, 0) + same.get(m, 0) for m in sorted(base.keys() | same.keys())}
        before, after = change(base, raw["total"]), change(both, raw["total"])
        gain = sum(same.values()) / sum(base.values())
        shift = None if before is None or after is None else after - before
        biggest = sorted(((sum(views[t].values()), t) for t in extras), reverse=True)[:3]
        rows.append({
            "keyword": keyword, "redirects": len(extras), "views": sum(base.values()), "gain": round(gain, 4),
            "section_gain": round(sum(section.values()) / sum(base.values()), 4),
            "change_before": None if before is None else round(before, 4),
            "change_after": None if after is None else round(after, 4),
            "peak_before": max(sorted(base), key=base.get), "peak_after": max(both, key=both.get),
            "affected": gain >= MIN_GAIN or (shift is not None and abs(shift) >= MIN_TREND_SHIFT),
            "biggest": [{"title": t, "views": v, "to_section": extras[t]} for v, t in biggest if v],
        })
    return sorted(rows, key=lambda row: -row["gain"])


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args(argv)
    if args.list:
        LISTS.write_text(json.dumps(list_redirects(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    lists = json.loads(LISTS.read_text(encoding="utf-8"))
    if args.fetch:
        fetch(lists)
    if args.list or args.fetch:
        return
    rows = report(lists, json.loads(VIEWS.read_text(encoding="utf-8")), json.loads(RAW.read_text(encoding="utf-8"))["user"])
    RESULT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("| Topic | Redirects | Views added | Section redirects would add | Change 2018-2026 | With redirects | Affected |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        cells = ["-" if v is None else f"{v:+.0%}" for v in (r["change_before"], r["change_after"])]
        print(f"| {r['keyword']} | {r['redirects']} | {r['gain']:.1%} | {r['section_gain']:.1%} | {cells[0]} | {cells[1]} "
              f"| {'**yes**' if r['affected'] else 'no'} |")


if __name__ == "__main__":
    main()
