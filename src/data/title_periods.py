"""Per-period title map for keyword sets, checked against logged page moves.

A keyword's Wikipedia title can change over time. The base terms file gives the current
titles. This module applies period overrides on top of it, for the months the clickstream
sample compares. Each override cites the logged move(s) that justify it, and validation
checks every citation against the move log.

Files (under samples/clickstream_drift/):
- title_events.tsv: logged moves used as evidence: date, action, source, target.
- terms_by_period.tsv: keyword, period, pipe-separated titles, evidence as date:source->target
  joined by semicolons.

Periods are referenced at mid-month. A month with a move late in it is flagged in the
override's evidence, because the month mixes two titles.
"""
from __future__ import annotations
import csv
from dataclasses import dataclass
from pathlib import Path

# Sampling months only. The held-out month is not a period here.
PERIODS = ("2018-08", "2024-08")


@dataclass(frozen=True)
class Move:
    """One logged page move."""

    date: str
    source: str
    target: str


@dataclass(frozen=True)
class Override:
    """Titles in effect for one keyword in one period, with the moves that justify them."""

    keyword: str
    period: str
    titles: tuple[str, ...]
    evidence: tuple[str, ...]


def load_moves(path: str | Path) -> set[Move]:
    """Read logged moves. Only rows with action 'move' are kept."""
    moves = set()
    with Path(path).open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["action"] == "move":
                moves.add(Move(row["date"], row["source"], row["target"]))
    return moves


def _parse_evidence(text: str) -> tuple[str, ...]:
    """Split a semicolon-separated evidence cell."""
    return tuple(part.strip() for part in text.split(";") if part.strip())


def load_overrides(path: str | Path) -> list[Override]:
    overrides = []
    with Path(path).open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            overrides.append(Override(
                keyword=row["keyword"],
                period=row["period"],
                titles=tuple(t for t in row["titles"].split("|") if t),
                evidence=_parse_evidence(row["evidence"]),
            ))
    return overrides


def citation_to_move(citation: str) -> Move:
    """Parse 'YYYY-MM-DD:Source->Target' into a Move."""
    date, _, pair = citation.partition(":")
    source, arrow, target = pair.partition("->")
    if not (date and source and arrow and target):
        raise ValueError(f"bad evidence citation: {citation!r}")
    return Move(date.strip(), source.strip(), target.strip())


def validate(overrides: list[Override], base_keywords: set[str], moves: set[Move]) -> list[str]:
    """Return a list of problems. An empty list means every override is sound."""
    problems = []
    for item in overrides:
        where = f"{item.keyword}/{item.period}"
        if item.keyword not in base_keywords:
            problems.append(f"{where}: keyword is not in the base terms")
        if item.period not in PERIODS:
            problems.append(f"{where}: unknown period")
        if not item.titles:
            problems.append(f"{where}: no titles")
        if not item.evidence:
            problems.append(f"{where}: no evidence cited")
        for citation in item.evidence:
            try:
                move = citation_to_move(citation)
            except ValueError as error:
                problems.append(f"{where}: {error}")
                continue
            if move not in moves:
                problems.append(f"{where}: cited move not in title_events: {citation}")
    return problems


def period_terms(base_terms: list[tuple[str, list[str], str]], overrides: list[Override],
                 period: str) -> list[tuple[str, list[str], str]]:
    """Return the keyword terms in effect for one period."""
    if period not in PERIODS:
        raise ValueError(f"unknown period: {period!r}")
    chosen = {o.keyword: list(o.titles) for o in overrides if o.period == period}
    return [(keyword, chosen.get(keyword, titles), group) for keyword, titles, group in base_terms]
