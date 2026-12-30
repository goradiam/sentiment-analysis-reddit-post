"""Which topics the scripts work on.

Set SUBJECT to a folder that holds terms.tsv and terms_by_period.tsv, for example
SUBJECT=samples/reuse_trial. The scripts then read their topics from it and write their files into it.
Without SUBJECT they use the Philips study and its file names.

The frozen blind-test files do not use this.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = (ROOT / os.environ["SUBJECT"]).resolve() if os.environ.get("SUBJECT") else None


def file(default: Path, name: str | None = None) -> Path:
    """The subject's file of this name, or the study's own file when no subject is set."""
    return SUBJECT / (name or default.name) if SUBJECT else default
