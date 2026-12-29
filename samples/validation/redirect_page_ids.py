"""Which article did each name really lead to? Uses page IDs and the move log, not page histories.

    python -m samples.validation.redirect_page_ids --ids 2018-08   # look names up in one month's file
    python -m samples.validation.redirect_page_ids --logs          # moves and deletions since 2018
    python -m samples.validation.redirect_page_ids --pages         # what each page ID is now
    python -m samples.validation.redirect_page_ids                 # write the result

A page history follows the page when it is moved, so it can describe a different title from the one
readers used. Wikimedia's "pageview complete" files (CC0) give the ID of the page readers reached
after any redirect. They are sorted by title, so only the parts that hold our names are read.

Rules set before the first full run. "CPAP" was already known to have led elsewhere in 2018-08.
- A name led elsewhere in a month if more than half of its views with a page ID went to a page outside
  the topic. A page belongs to the topic if its title now is one of the topic's names.
- The lookup is trusted for a name only if its views add up to what the API gave us for that month.
- A move or deletion of the page at one of our names since 2018 is listed, to date the changes and to
  find any that began and ended between the two months.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request

from samples.validation.dashboard_redirects import HISTORY, _load, _save
from samples.validation.pageview_comparison import HERE, USER_AGENT
from samples.validation.pageview_trends import RAW, titles
from samples.validation.redirect_targets import same_topic_names
from samples.validation.redirect_views import LISTS, PAUSE, VIEWS, ask, extra_titles, underscore
from src.data.sorted_dump import CHUNK, SortedFile, by_page, first_block, unpack  # noqa: F401

URL = "https://dumps.wikimedia.org/other/pageview_complete/monthly/{0}/{1}/pageviews-{2}-user.bz2"
IDS, LOGS = HERE / "redirect_page_ids.json", HERE / "redirect_logs.json"
PAGES, RESULT = HERE / "redirect_pages.json", HERE / "redirect_page_ids_result.json"
MONTHS = ("2018-08", "2026-08")
WIKI = b"en.wikipedia"


def remote(month: str) -> SortedFile:
    url = URL.format(month[:4], month, month.replace("-", ""))
    head = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
    with urllib.request.urlopen(head, timeout=60) as response:
        size = int(response.headers["Content-Length"])

    def read(offset: int, length: int) -> bytes:
        time.sleep(PAUSE)
        span = {"User-Agent": USER_AGENT, "Range": f"bytes={offset}-{min(size, offset + length) - 1}"}
        with urllib.request.urlopen(urllib.request.Request(url, headers=span), timeout=120) as response:
            return response.read()
    return SortedFile(read, size)


def names() -> list[str]:
    return sorted({t for group in titles().values() for t in group} | set(_load(HISTORY)))


def look_up(month: str) -> None:
    saved, source = _load(IDS), None
    for name in names():
        if name in saved.get(month, {}):
            continue
        source = source or remote(month)
        saved.setdefault(month, {})[name] = by_page(source.find((WIKI, name.encode())))
        _save(IDS, saved)
        print(month, len(saved[month]), name, saved[month][name], flush=True)


def read_logs() -> None:
    saved = _load(LOGS)
    for name in names():
        if name in saved:
            continue
        time.sleep(PAUSE)
        events = ask({"action": "query", "format": "json", "formatversion": 2, "list": "logevents", "letitle": name,
                      "leend": "2018-01-01T00:00:00Z", "lelimit": 500, "leprop": "ids|type|timestamp|details"})["query"]["logevents"]
        saved[name] = [{"date": e["timestamp"][:10], "action": e["action"], "page": e.get("logpage"),
                        "to": underscore(e["params"]["target_title"]) if e["type"] == "move" else None}
                       for e in reversed(events) if e.get("type") in ("move", "delete") and e.get("action") != "revision"]
        _save(LOGS, saved)
        print(len(saved), name, saved[name], flush=True)


def read_pages() -> None:
    """The current title of every page ID found."""
    pages = {p for month in _load(IDS).values() for found in month.values() for p in found}
    pages |= {str(e["page"]) for events in _load(LOGS).values() for e in events if e["page"]}
    wanted, saved = sorted(pages - {"null"}), _load(PAGES)
    wanted = [p for p in wanted if p not in saved]
    for start in range(0, len(wanted), 50):
        time.sleep(PAUSE)
        for page in ask({"action": "query", "format": "json", "formatversion": 2, "prop": "info",
                         "pageids": "|".join(wanted[start:start + 50])})["query"]["pages"]:
            saved[str(page["pageid"])] = None if page.get("missing") else underscore(page["title"])
        _save(PAGES, saved)


def report(ids: dict, pages: dict, logs: dict, api: dict, lists: dict) -> dict:
    """Names that led elsewhere, names whose views do not add up, and log events that need a look."""
    own, extras, history = same_topic_names(lists), extra_titles(lists), _load(HISTORY)
    elsewhere, unmatched, events, checked = [], [], [], 0
    for topic, main in titles().items():
        for name in dict.fromkeys(main + [t for t in extras[topic] if t in history]):
            for month in MONTHS:
                found = ids[month][name]
                expected = api.get(name, {}).get(month, 0)
                checked += 1
                if sum(found.values()) != expected:
                    unmatched.append({"topic": topic, "name": name, "month": month, "file": sum(found.values()), "api": expected})
                known = {p: v for p, v in found.items() if p != "null"}
                outside = {p: v for p, v in known.items() if pages[p] not in own[topic]}
                if known and sum(outside.values()) > sum(known.values()) / 2:
                    page = max(outside, key=outside.get)
                    elsewhere.append({"topic": topic, "name": name, "month": month, "main_title": name in main,
                                      "led_to": pages[page] or f"deleted page {page}", "page": page,
                                      "views": sum(found.values()), "views_elsewhere": sum(outside.values())})
            for event in logs[name]:
                now = pages.get(str(event["page"])) if event["page"] else None
                if now not in own[topic]:
                    events.append({"topic": topic, "name": name, **event, "page_is_now": now})
    return {"checked": checked, "led_elsewhere": elsewhere, "views_do_not_match": unmatched, "events_to_look_at": events}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ids", metavar="MONTH", choices=MONTHS)
    parser.add_argument("--logs", action="store_true")
    parser.add_argument("--pages", action="store_true")
    args = parser.parse_args(argv)
    if args.ids:
        look_up(args.ids)
    if args.logs:
        read_logs()
    if args.pages:
        read_pages()
    if args.ids or args.logs or args.pages:
        return
    api = _load(VIEWS) | _load(RAW)["user"]["titles"]
    result = report(_load(IDS), _load(PAGES), _load(LOGS), api, _load(LISTS))
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
