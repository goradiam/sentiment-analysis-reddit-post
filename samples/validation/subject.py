"""Which subject the pipeline runs on.

With no setting, it is the Philips study, in its usual folders. To run another subject, set SUBJECT to
a folder holding `terms.tsv` and `subject.json`; inputs and outputs then stay in that folder.

    SUBJECT=samples/reuse_trial python -m samples.validation.pageview_trends --fetch

The frozen blind-test files are not affected: they keep their own paths and months.
"""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path

from samples.validation.pageview_comparison import DRIFT, HERE, keyword_titles

ROOT = HERE.parents[1]
CHOSEN = os.environ.get("SUBJECT")
FOLDER = Path(CHOSEN).resolve() if CHOSEN else HERE  # saved fetches and results
DATA = FOLDER if CHOSEN else ROOT / "data" / "static"  # the tables the dashboard reads
TERMS = (FOLDER if CHOSEN else DRIFT) / "terms.tsv"
OVERRIDES = TERMS.with_name("terms_by_period.tsv")  # optional: other titles in some periods
SETTINGS = json.loads((DATA / "subject.json").read_text(encoding="utf-8"))
LOGGED_MOVES = FOLDER / "logged_moves.json"  # optional: page histories taken from the move log


def _terms() -> list[list[str]]:
    with TERMS.open(encoding="utf-8") as fh:
        return [row for row in csv.reader(fh, delimiter="\t") if len(row) >= 2 and row[1]]


def titles() -> dict[str, list[str]]:
    """Every known title per topic, first title first."""
    if OVERRIDES.exists():
        return keyword_titles(TERMS, OVERRIDES)
    return {row[0]: list(dict.fromkeys(row[1].split("|"))) for row in _terms()}


def groups() -> dict[str, str]:
    return {row[0]: row[2] for row in _terms() if len(row) >= 3}
