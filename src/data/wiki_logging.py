"""Find log events (page moves, deletions and similar) in the enwiki pages-logging XML dump.

The dump is about 7 GB compressed, so it is read as a stream, one <logitem> at a time.
Only matching entries are kept. Each match is returned with its timestamp, action,
source title, raw params and comment, so the caller can read the move target.

Get the dump from https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-pages-logging.xml.gz
and pass its local path. Nothing is downloaded here.

See docs/WIKIPEDIA_DATA.md, sections 5 and 6, for the dump and rename notes.
"""
from __future__ import annotations
import gzip
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import IO

LOGITEM_OPEN = "<logitem>"
LOGITEM_CLOSE = "</logitem>"


@dataclass(frozen=True)
class LogEvent:
    """One log entry from the dump. Values are unescaped XML text."""
    timestamp: str
    user: str
    log_type: str
    action: str
    title: str
    params: str
    comment: str


def _open_text(path: str | Path) -> IO[str]:
    path = Path(path)
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open(encoding="utf-8", errors="replace")


def iter_logitem_blocks(lines: Iterable[str]) -> Iterator[str]:
    """Yield the raw text of each <logitem> element, from its opening to its closing tag."""
    block: list[str] | None = None
    for line in lines:
        if block is None:
            if LOGITEM_OPEN in line:
                block = [line]
                if LOGITEM_CLOSE in line:
                    yield "".join(block)
                    block = None
            continue
        block.append(line)
        if LOGITEM_CLOSE in line:
            yield "".join(block)
            block = None


def parse_logitem(block: str) -> LogEvent:
    """Read the fields of one <logitem> block. Missing fields become empty strings."""
    element = ET.fromstring(block)

    def text(path: str) -> str:
        found = element.find(path)
        return (found.text or "").strip() if found is not None else ""

    return LogEvent(
        timestamp=text("timestamp"),
        user=text("contributor/username"),
        log_type=text("type"),
        action=text("action"),
        title=text("logtitle"),
        params=text("params"),
        comment=text("comment"),
    )


def find_events(source: str | Path | Iterable[str], titles: Iterable[str],
                log_type: str | None = None) -> list[LogEvent]:
    """Return log events whose text mentions any of the titles.

    `source` is a path to the dump (.gz or plain XML) or an iterable of lines.
    Titles use underscores, as in the dump. A title matches if it appears in the raw entry,
    so a move is found whether the title is the source or the target.
    `log_type` (for example "move") keeps only entries of that type.
    """
    wanted = [t.replace(" ", "_") for t in titles]
    if not wanted:
        raise ValueError("at least one title is required")
    if isinstance(source, (str, Path)):
        with _open_text(source) as fh:
            blocks = iter_logitem_blocks(fh)
            return _collect(blocks, wanted, log_type)
    return _collect(iter_logitem_blocks(source), wanted, log_type)


def _collect(blocks: Iterable[str], wanted: list[str], log_type: str | None) -> list[LogEvent]:
    events = []
    for block in blocks:
        if not any(title in block for title in wanted):
            continue
        event = parse_logitem(block)
        if log_type is None or event.log_type == log_type:
            events.append(event)
    return events
