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
import bz2
import json
import time
import urllib.request

from samples import subject
from samples.validation.dashboard_redirects import HISTORY, _load, _save
from samples.validation.pageview_comparison import HERE, USER_AGENT
from samples.validation.pageview_trends import RAW, titles
from samples.validation.redirect_targets import same_topic_names
from samples.validation.redirect_views import LISTS, PAUSE, VIEWS, ask, extra_titles, underscore

URL = "https://dumps.wikimedia.org/other/pageview_complete/monthly/{0}/{1}/pageviews-{2}-user.bz2"
IDS, LOGS = subject.file(HERE / "redirect_page_ids.json"), subject.file(HERE / "redirect_logs.json")
PAGES, RESULT = subject.file(HERE / "redirect_pages.json"), subject.file(HERE / "redirect_page_ids_result.json")
MONTHS = ("2018-08", "2026-08")
WIKI = b"en.wikipedia"
MAGIC = 0x314159265359  # starts every bzip2 block, at any bit
CHUNK = 700_000
FIELDS = 6  # a few titles contain line breaks, which split a record into shorter lines


def first_block(data: bytes) -> int | None:
    """Bit position of the first bzip2 block that starts in the data."""
    best = None
    for shift in range(8):
        pattern = (MAGIC << (8 - shift)).to_bytes(7, "big")
        core = pattern[1:6] if shift else pattern[:6]
        at = data.find(core, 1 if shift else 0)
        while at >= 0:
            start = (at - 1) * 8 + shift if shift else at * 8
            window = int.from_bytes(data[start // 8:start // 8 + 7].ljust(7, b"\0"), "big") >> (8 - start % 8)
            if window & ((1 << 48) - 1) == MAGIC:
                best = start if best is None else min(best, start)
                break
            at = data.find(core, at + 1)
    return best


def unpack(data: bytes) -> list[bytes]:
    """The complete records in the whole blocks of a piece cut from the middle of a bzip2 file."""
    start = first_block(data)
    if start is None:
        return []
    data, shift = data[start // 8:], start % 8
    if shift:
        bits = 8 * len(data)
        data = ((int.from_bytes(data, "big") << shift) & ((1 << bits) - 1)).to_bytes(len(data), "big")
    reader, text = bz2.BZ2Decompressor(), b""
    data = b"BZh9" + data
    for at in range(0, len(data), 50_000):
        try:
            text += reader.decompress(data[at:at + 50_000])
        except OSError:
            break  # the end of the file holds a checksum of the whole file, which a piece cannot match
    return [line for line in text.split(b"\n")[1:-1] if line.count(b" ") == FIELDS - 1]


def key(line: bytes) -> tuple[bytes, bytes]:
    wiki, title = line.split(b" ", 2)[:2]
    return wiki, title


class SortedFile:
    """Finds lines by title in a sorted bzip2 file, through `read(offset, length)`."""

    def __init__(self, read, size: int, chunk: int = CHUNK):
        self.read, self.size, self.chunk = read, size, chunk
        self.seen: dict[int, tuple] = {}  # offset -> first and last key found from there

    def find(self, wanted: tuple[bytes, bytes]) -> list[bytes]:
        low = max((o for o, (_, last) in self.seen.items() if last < wanted), default=0)
        high = min((o for o, (first, _) in self.seen.items() if first > wanted), default=self.size)
        while high - low > self.chunk:
            middle = (low + high) // 2
            lines = unpack(self.read(middle, self.chunk))
            if not lines:
                break
            first, last = key(lines[0]), key(lines[-1])
            self.seen[middle] = (first, last)
            if first < wanted < last:
                return [line for line in lines if key(line) == wanted]
            if wanted <= first:
                high = middle
            else:
                low = middle
        # The lines may cross a block, so read from the last piece before them into the next one after.
        # A piece that ends in the wanted title starts before it, so it counts as "before".
        start = low if low in self.seen and self.seen[low][0] < wanted else max(0, low - self.chunk)
        lines = unpack(self.read(start, high - start + 2 * self.chunk))
        if not lines or not key(lines[0]) < wanted < key(lines[-1]):
            raise ValueError(f"{wanted} is not inside the piece read")
        return [line for line in lines if key(line) == wanted]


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


def by_page(lines: list[bytes]) -> dict[str, int]:
    """Views per page ID. The ID is "null" where it was not recorded."""
    found: dict[str, int] = {}
    for line in lines:
        page, _, views = line.decode("utf-8").split(" ")[2:5]
        found[page] = found.get(page, 0) + int(views)
    return found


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
