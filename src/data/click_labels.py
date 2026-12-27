"""Parse MIND-format impression logs into one labelled row per shown item.

MIND behaviours.tsv has an `impressions` column: a space-separated list of tokens
"newsID-1" (shown and clicked) or "newsID-0" (shown, not clicked). Each token becomes
one row, so skipped items are kept as negatives. Without them only positives remain.

Problems are counted in a LabelReport. In strict mode they raise instead.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd

TOKEN_PATTERN = re.compile(r"^(?P<news_id>[A-Za-z]\d+)-(?P<label>[01])$")
NEWS_COLUMNS = ["news_id", "category", "subcategory", "title", "abstract", "url",
                "title_entities", "abstract_entities"]
BEHAVIOR_COLUMNS = ["impression_id", "user_id", "time", "history", "impressions"]
LABEL_COLUMNS = ["impression_id", "user_id", "news_id", "news_category", "position", "clicked"]


class MalformedImpression(ValueError):
    """Raised in strict mode when an impression token or a required field is invalid."""


@dataclass
class LabelReport:
    """Counts of what was labelled and what was skipped or flagged."""

    impressions: int = 0
    rows: int = 0
    malformed_tokens: int = 0
    unknown_news_ids: int = 0
    duplicate_impression_ids: int = 0
    problems: list[str] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        """True when nothing was malformed, unknown or duplicated."""
        return not (self.malformed_tokens or self.unknown_news_ids or self.duplicate_impression_ids)


def parse_token(token: str) -> tuple[str, int]:
    """Return (news_id, clicked) for one token, or raise MalformedImpression."""
    match = TOKEN_PATTERN.match(token)
    if match is None:
        raise MalformedImpression(f"bad impression token: {token!r}")
    return match.group("news_id"), int(match.group("label"))


def parse_impressions(text: str) -> list[tuple[str, int]]:
    """Parse one `impressions` cell into (news_id, clicked) pairs, in display order."""
    if not isinstance(text, str) or not text.strip():
        raise MalformedImpression("empty impressions cell")
    return [parse_token(token) for token in text.split()]


def _require_columns(frame: pd.DataFrame, required: list[str], name: str) -> None:
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"{name} is missing columns: {sorted(missing)}")


def _check_duplicates(behaviors: pd.DataFrame, report: LabelReport, strict: bool) -> None:
    duplicates = behaviors["impression_id"].duplicated(keep=False)
    if not duplicates.any():
        return
    report.duplicate_impression_ids = int(behaviors.loc[duplicates, "impression_id"].nunique())
    message = f"{report.duplicate_impression_ids} impression_id values appear more than once"
    if strict:
        raise MalformedImpression(message)
    report.problems.append(message)


def label_behaviors(behaviors: pd.DataFrame, news: pd.DataFrame | None = None,
                    strict: bool = False) -> tuple[pd.DataFrame, LabelReport]:
    """Expand each impression into one row per shown item.

    Columns: impression_id, user_id, news_id, news_category, position (1-based), clicked (0 or 1).
    news_category is missing (pd.NA) when the article is not in `news` or `news` is not given.
    """
    _require_columns(behaviors, BEHAVIOR_COLUMNS, "behaviors")
    report = LabelReport(impressions=len(behaviors))
    _check_duplicates(behaviors, report, strict)
    category_of: dict[str, str] = {}
    if news is not None:
        _require_columns(news, NEWS_COLUMNS, "news")
        category_of = dict(zip(news["news_id"], news["category"]))

    rows = []
    for record in behaviors.itertuples(index=False):
        try:
            tokens = parse_impressions(record.impressions)
        except MalformedImpression as error:
            report.malformed_tokens += 1
            if strict:
                raise MalformedImpression(f"impression {record.impression_id}: {error}") from error
            report.problems.append(f"impression {record.impression_id}: {error}")
            continue
        for position, (news_id, clicked) in enumerate(tokens, start=1):
            if news is not None and news_id not in category_of:
                report.unknown_news_ids += 1
                if strict:
                    raise MalformedImpression(
                        f"unknown news_id {news_id} in impression {record.impression_id}")
            rows.append({"impression_id": record.impression_id, "user_id": record.user_id,
                         "news_id": news_id, "news_category": category_of.get(news_id, pd.NA),
                         "position": position, "clicked": clicked})
    report.rows = len(rows)
    return pd.DataFrame(rows, columns=LABEL_COLUMNS), report


def _read_tsv(path: str | Path, columns: list[str]) -> pd.DataFrame:
    """Read a MIND-style TSV. Official files have no header; files with one are accepted."""
    with Path(path).open(encoding="utf-8") as fh:
        first = fh.readline().split("\t", 1)[0].strip()
    has_header = first == columns[0]
    return pd.read_csv(path, sep="\t", header=0 if has_header else None,
                       names=None if has_header else columns, dtype=str,
                       keep_default_na=False, quoting=3)


def load_mind(
    news_path: str | Path, behaviors_path: str | Path
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read MIND-format news.tsv and behaviors.tsv files."""
    return _read_tsv(news_path, NEWS_COLUMNS), _read_tsv(behaviors_path, BEHAVIOR_COLUMNS)
