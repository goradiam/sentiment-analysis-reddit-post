"""How did a peak in an article's views come about? Uses Wikimedia data only.

    python -m samples.validation.peak_explain --fetch   # click files and daily views, resuming
    python -m samples.validation.peak_explain           # apply the rules to the saved data

It says how readers arrived and whether linked pages rose too. It cannot name an event. News
searches are kept out on purpose, so that they can be used to test its answers.

Rules, set before the first run:
- Route: compare the peak month's clicks into the article with the month before. A route is the main
  one if it has at least half of the increase, otherwise the answer is "mixed".
- Linked pages: the 20 articles with the most clicks to or from the article in the month BEFORE the
  peak, so the peak cannot choose them.
- A page rose if its median daily views in the peak days are at least 1.5 times its median before them.
- Controls: Sony, Panasonic and Siemens. If two or more rose, the whole field rose. Otherwise, if a
  third or more of the linked pages rose, the rise is shared; if not, the article rose alone.
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request

from samples.validation.pageview_comparison import HERE, USER_AGENT
from samples.validation.peak_periods import PERIODS, get

PAGE = "Philips"
CONTROLS = ("Sony", "Panasonic", "Siemens")
MONTHS = {"August 2018": ("2018-07", "2018-08"), "June 2020": ("2020-05", "2020-06"),
          "March 2023": ("2023-02", "2023-03")}
NEIGHBOURS, ROSE, SHARE_ROSE, MAIN_ROUTE = 20, 1.5, 1 / 3, 0.5
DATA = HERE / "peak_explain.json"
CLICKS = "https://dumps.wikimedia.org/other/clickstream/{0}/clickstream-enwiki-{0}.tsv.gz"
VIEWS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{0}/daily/{1}/{2}"


def page_rows(lines, page: str = PAGE) -> list[list]:
    """The clickstream rows that lead to or from the page: previous, current, type, clicks."""
    found = []
    for line in lines:
        parts = line.rstrip("\n").split("\t")
        if len(parts) == 4 and page in parts[:2]:
            found.append([parts[0], parts[1], parts[2], int(parts[3])])
    return found


def route_of(previous: str, kind: str) -> str:
    if previous == "other-search":
        return "search engines"
    if previous == "other-empty":
        return "no recorded source"
    if previous.startswith("other-"):
        return "other websites and Wikimedia projects"
    return "links from articles" if kind == "link" else "other"


def routes(rows: list[list], page: str = PAGE) -> dict[str, int]:
    total: dict[str, int] = {}
    for previous, current, kind, clicks in rows:
        if current == page:
            name = route_of(previous, kind)
            total[name] = total.get(name, 0) + clicks
    return total


def main_route(before: dict, after: dict) -> tuple[str, dict[str, int]]:
    change = {name: after.get(name, 0) - before.get(name, 0) for name in before.keys() | after.keys()}
    rise = sum(value for value in change.values() if value > 0)
    top = max(change, key=change.get)
    return (top if rise and change[top] >= MAIN_ROUTE * rise else "mixed"), change


def neighbours(rows: list[list], page: str = PAGE) -> list[str]:
    total: dict[str, int] = {}
    for previous, current, _, clicks in rows:
        other = previous if current == page else current
        if not other.startswith("other-") and other not in (page, "Main_Page", *CONTROLS):
            total[other] = total.get(other, 0) + clicks
    return sorted(total, key=lambda name: (-total[name], name))[:NEIGHBOURS]


def ratio(views: dict[str, int], first: str, last: str) -> float | None:
    """Median daily views in the peak days over the median before them. None without both."""
    inside = [v for day, v in views.items() if first <= day <= last]
    before = [v for day, v in views.items() if day < first]
    return statistics.median(inside) / statistics.median(before) if inside and before else None


def spread(linked: dict[str, float | None], controls: dict[str, float | None]) -> str:
    if sum((value or 0) >= ROSE for value in controls.values()) >= 2:
        return "the whole field rose"
    known = [value for value in linked.values() if value is not None]
    return "shared with linked pages" if known and sum(v >= ROSE for v in known) >= SHARE_ROSE * len(known) else "the article rose alone"


def _load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {"clicks": {}, "views": {}}


def _save(data: dict) -> None:
    DATA.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")


def fetch_clicks(month: str) -> list[list]:
    request = urllib.request.Request(CLICKS.format(month), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=300) as reply, gzip.GzipFile(fileobj=reply) as unpacked:
        return page_rows(io.TextIOWrapper(unpacked, encoding="utf-8", errors="replace", newline="\n"))


def fetch() -> None:
    data = _load()
    for month in [m for pair in MONTHS.values() for m in pair]:
        if month not in data["clicks"]:
            data["clicks"][month] = fetch_clicks(month)
            _save(data)
            print(month, len(data["clicks"][month]), "rows", flush=True)
    for name, (start, end, *_) in PERIODS.items():
        saved = data["views"].setdefault(name, {})
        for title in neighbours(data["clicks"][MONTHS[name][0]]) + list(CONTROLS) + [PAGE]:
            if title in saved:
                continue
            time.sleep(2)
            url = VIEWS.format(urllib.parse.quote(title, safe=""), start.replace("-", ""), end.replace("-", ""))
            try:
                items = get(url)["items"]
            except urllib.error.HTTPError as error:
                if error.code != 404:  # 404 means no views in the window
                    raise
                items = []
            saved[title] = {f"{i['timestamp'][:4]}-{i['timestamp'][4:6]}-{i['timestamp'][6:8]}": i["views"] for i in items}
            _save(data)
            print(name, title, len(saved[title]), flush=True)


def report(data: dict) -> dict:
    result = {}
    for name, (_, _, first, last, _cause) in PERIODS.items():
        before, after = (data["clicks"][month] for month in MONTHS[name])
        route, change = main_route(routes(before), routes(after))
        views = data["views"][name]
        linked = {title: ratio(views[title], first, last) for title in neighbours(before)}
        controls = {title: ratio(views[title], first, last) for title in CONTROLS}
        links = {p: c for p, cur, kind, c in after if cur == PAGE and kind == "link"}
        was = {p: c for p, cur, kind, c in before if cur == PAGE and kind == "link"}
        result[name] = {
            "main_route": route, "change_by_route": change, "spread": spread(linked, controls),
            "article_ratio": ratio(views[PAGE], first, last), "linked_ratios": linked, "control_ratios": controls,
            "biggest_link_increases": sorted(((c - was.get(p, 0), p) for p, c in links.items()), reverse=True)[:3],
        }
    return result


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fetch", action="store_true")
    if parser.parse_args(argv).fetch:
        fetch()
    print(json.dumps(report(_load()), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
