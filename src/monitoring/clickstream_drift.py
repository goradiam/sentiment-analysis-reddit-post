"""Keyword traffic share and drift from Wikipedia clickstream dumps.

Clickstream rows are (prev, curr, type, n). Inbound counts rows where curr is a tracked page,
outbound counts rows where prev is one. Drift is measured on each month's share of inbound
keyword traffic, using total variation distance (TVD) and Jensen-Shannon divergence (JSD).

Every skipped or suspicious line is counted in a ReadReport and logged, so a bad dump cannot
quietly change the numbers.

Dumps are not in the repository. Get them from
https://dumps.wikimedia.org/other/clickstream/YYYY-MM/clickstream-enwiki-YYYY-MM.tsv.gz
"""
from __future__ import annotations
import csv
import gzip
import logging
import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


class ClickstreamError(ValueError):
    """Raised for a dump or term file that cannot produce a trustworthy result."""


@dataclass
class ReadReport:
    """What was read from one dump, and what was skipped."""
    month: str = ""
    lines: int = 0
    malformed_lines: int = 0
    bad_counts: int = 0
    total_clicks: int = 0
    titles_seen: set = field(default_factory=set)

    @property
    def skipped(self) -> int:
        """Lines that were malformed or had a bad count."""
        return self.malformed_lines + self.bad_counts


@dataclass
class MonthCounts:
    """Click totals for one month, plus the read report."""

    total: int
    inbound: dict[str, int]
    outbound: dict[str, int]
    report: ReadReport


def load_terms(path: str | Path) -> list[tuple[str, list[str], str]]:
    """Read keyword, pipe-separated titles, group. Each title may belong to only one keyword."""
    terms: list[tuple[str, list[str], str]] = []
    owner: dict[str, str] = {}
    with Path(path).open(encoding="utf-8") as fh:
        for number, row in enumerate(csv.reader(fh, delimiter="\t"), start=1):
            if not row:
                continue
            if len(row) != 3:
                raise ClickstreamError(f"{path}:{number}: expected 3 columns, got {len(row)}")
            keyword, titles_field, group = row
            titles = [t for t in titles_field.split("|") if t]
            if not keyword or not titles:
                raise ClickstreamError(
                        f"{path}:{number}: keyword and at least one title are required")
            for title in titles:
                if owner.setdefault(title, keyword) != keyword:
                    raise ClickstreamError(
                        f"title {title!r} is mapped to both {owner[title]!r} and {keyword!r}")
            terms.append((keyword, titles, group))
    if not terms:
        raise ClickstreamError(f"{path}: no keywords found")
    return terms


def title_map(terms: list[tuple[str, list[str], str]]) -> dict[str, str]:
    """Map each Wikipedia title to its keyword."""
    return {title: keyword for keyword, titles, _ in terms for title in titles}


def count_clicks(lines: Iterable[str], title_to_keyword: dict[str, str],
                 month: str = "") -> MonthCounts:
    """Count total clicks and per-keyword inbound and outbound clicks from dump lines."""
    report = ReadReport(month=month)
    inbound: dict[str, int] = {}
    outbound: dict[str, int] = {}
    for line in lines:
        report.lines += 1
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 4:
            report.malformed_lines += 1
            continue
        prev, curr, _, raw = parts
        try:
            clicks = int(raw)
        except ValueError:
            clicks = -1
        if clicks < 0:
            report.bad_counts += 1
            continue
        report.total_clicks += clicks
        if curr in title_to_keyword:
            key = title_to_keyword[curr]
            inbound[key] = inbound.get(key, 0) + clicks
            report.titles_seen.add(curr)
        if prev in title_to_keyword:
            key = title_to_keyword[prev]
            outbound[key] = outbound.get(key, 0) + clicks
            report.titles_seen.add(prev)
    if report.skipped:
        logger.warning("%s: skipped %d of %d lines (malformed %d, bad counts %d)",
                       month or "dump", report.skipped, report.lines,
                       report.malformed_lines, report.bad_counts)
    return MonthCounts(total=report.total_clicks, inbound=inbound, outbound=outbound, report=report)


def read_month(path: str | Path, title_to_keyword: dict[str, str], month: str = "",
               max_skip_fraction: float = 0.01) -> MonthCounts:
    """Read one gzipped dump. Fails if the file is missing, empty, or too many lines are skipped."""
    path = Path(path)
    if not path.exists():
        raise ClickstreamError(f"dump not found: {path}")
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        counts = count_clicks(fh, title_to_keyword, month=month or path.name)
    report = counts.report
    if report.lines == 0 or counts.total == 0:
        raise ClickstreamError(f"{path}: no click rows were read")
    if report.skipped / report.lines > max_skip_fraction:
        raise ClickstreamError(
            f"{path}: {report.skipped} of {report.lines} lines skipped, "
            f"above {max_skip_fraction:.0%}")
    return counts


def unmatched_titles(terms: list[tuple[str, list[str], str]],
                     counts: dict[str, MonthCounts],
                     terms_by_month: dict[str, list[tuple[str, list[str], str]]] | None = None
                     ) -> dict[str, list[str]]:
    """Titles that never appear in a dump. Zeros may be title changes.

    Uses the month's own terms when `terms_by_month` gives them, otherwise `terms`.
    """
    missing: dict[str, list[str]] = {}
    for month, month_counts in counts.items():
        month_terms = (terms_by_month or {}).get(month, terms)
        absent = [title for _, titles, _ in month_terms for title in titles
                  if title not in month_counts.report.titles_seen]
        if absent:
            missing[month] = sorted(set(absent))
    return missing


def inbound_shares(counts: MonthCounts, keywords: list[str]) -> dict[str, float]:
    """Each keyword's share of the month's inbound keyword traffic."""
    denom = sum(counts.inbound.get(k, 0) for k in keywords) or 1
    return {k: counts.inbound.get(k, 0) / denom for k in keywords}


def total_variation(p: dict[str, float], q: dict[str, float]) -> float:
    """Half the L1 distance between two distributions, from 0 (same) to 1 (disjoint)."""
    return 0.5 * sum(abs(p[k] - q[k]) for k in p)


def jensen_shannon(p: dict[str, float], q: dict[str, float]) -> float:
    """Jensen-Shannon divergence in bits, from 0 (same) to 1 (disjoint)."""
    mix = {k: (p[k] + q[k]) / 2 for k in p}

    def kl(a: dict[str, float], b: dict[str, float]) -> float:
        return sum(a[k] * math.log2(a[k] / b[k]) for k in a if a[k] > 0 and b[k] > 0)

    return 0.5 * kl(p, mix) + 0.5 * kl(q, mix)


def per_million(counts: MonthCounts, keyword: str) -> float:
    """Inbound clicks for a keyword per million total clicks in the month."""
    return counts.inbound.get(keyword, 0) / counts.total * 1e6 if counts.total else 0.0


def drift_report(terms: list[tuple[str, list[str], str]], months: list[str],
                 data: dict[str, MonthCounts],
                 terms_by_month: dict[str, list[tuple[str, list[str], str]]] | None = None) -> dict:
    """Term-mix distances between months, per-million rates and data-quality notes."""
    keywords = [t[0] for t in terms]
    shares = {m: inbound_shares(data[m], keywords) for m in months}
    pairs = {}
    for i, a in enumerate(months):
        for b in months[i + 1:]:
            pairs[f"{a}_vs_{b}"] = {
                "total_variation": round(total_variation(shares[a], shares[b]), 4),
                "jensen_shannon": round(jensen_shannon(shares[a], shares[b]), 4),
            }
    movers = [{"keyword": k,
               "per_million_inbound": {m: round(per_million(data[m], k), 2) for m in months}}
              for k in keywords]
    first, last = months[0], months[-1]
    movers.sort(key=lambda r: -abs(r["per_million_inbound"][last]
                                   - r["per_million_inbound"][first]))
    return {"months": months, "pairs": pairs, "per_million_inbound": movers,
            "total_clicks": {m: data[m].total for m in months},
            "skipped_lines": {m: data[m].report.skipped for m in months},
            "unmatched_titles": unmatched_titles(terms, data, terms_by_month)}
