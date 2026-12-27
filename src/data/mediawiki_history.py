"""Keyword counts from MediaWiki history dump files (TSV, no header, positional columns).

Column positions are 0-based and follow the dump schema (1-based in the schema docs):
event_entity 3, event_type 4, page_id 29, page_title_historical 30, page_title 31,
revision_id is found from the revision fields; only the columns below are read.
See docs/WIKIPEDIA_DATA.md and samples/clickstream_drift/README.md for the checklist.
"""
from __future__ import annotations

import bz2
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ENTITY = 2
EVENT_TYPE = 3
PAGE_ID = 28
TITLE_HISTORICAL = 29
TITLE_CURRENT = 30
MIN_FIELDS = TITLE_CURRENT + 1
PAGE_ENTITIES = ("revision", "page")


@dataclass(frozen=True)
class Event:
    entity: str
    event_type: str
    page_id: int | None
    title_historical: str
    title_current: str


def keyword_variants(terms_path: str | Path) -> dict[str, str]:
    """Map every title spelling (underscore and space forms) to its keyword name."""
    variants: dict[str, str] = {}
    with Path(terms_path).open(encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if len(row) < 2:
                continue
            for title in row[1].split("|"):
                if title:
                    variants[title] = row[0]
                    variants[title.replace("_", " ")] = row[0]
    return variants


def parse_row(line: str) -> Event | None:
    """Return the event for a row, or None if the row is too short."""
    fields = line.rstrip("\n").split("\t")
    if len(fields) < MIN_FIELDS:
        return None
    page_id = int(fields[PAGE_ID]) if fields[PAGE_ID].isdigit() else None
    return Event(fields[ENTITY], fields[EVENT_TYPE], page_id,
                 fields[TITLE_HISTORICAL], fields[TITLE_CURRENT])


def open_dump(path: str | Path):
    """Open a bz2 dump in text mode, or a plain text file for tests."""
    path = str(path)
    if path.endswith(".bz2"):
        return bz2.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, encoding="utf-8", errors="replace")


def count_keywords(lines, variants: dict[str, str], page_ids: dict[int, str]) -> tuple[Counter, Counter]:
    """Count page events by title match and by page-ID match, per (keyword, entity, type)."""
    by_title: Counter = Counter()
    by_page_id: Counter = Counter()
    for line in lines:
        event = parse_row(line)
        if event is None or event.entity not in PAGE_ENTITIES:
            continue
        keyword = variants.get(event.title_historical) or variants.get(event.title_current)
        if keyword:
            by_title[(keyword, event.entity, event.event_type)] += 1
        if event.page_id in page_ids:
            by_page_id[(page_ids[event.page_id], event.entity, event.event_type)] += 1
    return by_title, by_page_id


def revision_creates(lines) -> int:
    """Number of revision-create events: the denominator for normalisation."""
    total = 0
    for line in lines:
        event = parse_row(line)
        if event is not None and event.entity == "revision" and event.event_type == "create":
            total += 1
    return total


def per_million(count: int, denominator: int) -> float:
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    return count * 1_000_000 / denominator
