"""Resolve old Wikipedia titles to their current redirect targets from SQL dumps.

Two tables from the enwiki dumps are used:
- page (enwiki-latest-page.sql.gz): page_id, page_namespace, page_title, ...
- redirect (enwiki-latest-redirect.sql.gz): rd_from (a page_id), rd_namespace, rd_title, ...

The function joins them: a title is looked up in the page table, its page_id is looked up in
the redirect table, and the redirect target is returned.

Limits:
- The redirect table is the current snapshot. It shows where an old title points now, not
  what the page was called in an earlier year. Full rename history needs the logging dump.
- Output is a candidate mapping. Check each entry before it changes a keyword table.
- The caller supplies local files. Nothing is downloaded here, because the page dump is
  several GB.
"""
from __future__ import annotations
import gzip
import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import IO

ROW = re.compile(r"\((\d+),(-?\d+),'((?:[^'\\]|\\.)*)'")


def unescape_sql(value: str) -> str:
    """Undo MediaWiki SQL escaping: \\' becomes ', \\\\ becomes \\."""
    return re.sub(r"\\(.)", r"\1", value)


def iter_rows(lines: Iterable[str]) -> Iterator[tuple[int, int, str]]:
    """Yield (id, namespace, title) from every row in INSERT dump lines.

    Rows can start on the line after the INSERT header, so every line is scanned.
    """
    for line in lines:
        for row_id, namespace, title in ROW.findall(line):
            yield int(row_id), int(namespace), unescape_sql(title)


def _open_text(path: str | Path) -> IO[str]:
    path = Path(path)
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open(encoding="utf-8", errors="replace")


def resolve_redirects(titles: Iterable[str], page_dump: str | Path, redirect_dump: str | Path,
                      namespace: int = 0) -> dict[str, str | None]:
    """Return {title: redirect target or None} for each requested title found in the snapshot.

    Titles use underscores, as in the dumps. A title missing from the snapshot is left out
    of the result, so "absent" is distinguishable from "exists, no redirect" (value None).
    """
    wanted = {title.replace(" ", "_") for title in titles}
    page_ids: dict[int, str] = {}
    with _open_text(page_dump) as fh:
        for page_id, ns, title in iter_rows(fh):
            if ns == namespace and title in wanted:
                page_ids[page_id] = title
    targets: dict[int, str] = {}
    if page_ids:
        with _open_text(redirect_dump) as fh:
            for rd_from, ns, target in iter_rows(fh):
                if rd_from in page_ids and ns == namespace:
                    targets[rd_from] = target
    return {title: targets.get(page_id) for page_id, title in page_ids.items()}
