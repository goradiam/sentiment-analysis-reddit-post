from pathlib import Path

import pytest

from src.data.mediawiki_history import (
    Event, count_keywords, keyword_variants, parse_row, per_million, revision_creates,
)

TERMS = Path(__file__).resolve().parents[1] / "samples" / "clickstream_drift" / "terms.tsv"


def row(entity, etype, page_id, title_hist, title_now, comment="x"):
    """Build a row with the fields the module reads, at their schema positions."""
    fields = [""] * 31
    fields[0] = "enwiki"
    fields[2] = entity
    fields[3] = etype
    fields[4] = "2018-08-25 00:00:00.0"
    fields[5] = comment
    fields[28] = str(page_id) if page_id is not None else ""
    fields[29] = title_hist
    fields[30] = title_now
    return "\t".join(fields) + "\n"


def test_parse_row_reads_the_documented_positions():
    event = parse_row(row("revision", "create", 953786, "Philips", "Philips"))
    assert event == Event("revision", "create", 953786, "Philips", "Philips")


def test_parse_row_returns_none_for_short_rows():
    assert parse_row("enwiki\t\trevision\tcreate\n") is None


def test_parse_row_handles_missing_page_id():
    assert parse_row(row("user", "create", None, "", "")).page_id is None


def test_variants_cover_underscore_and_space_forms():
    variants = keyword_variants(TERMS)
    assert variants["Compact_disc"] == "Compact disc"
    assert variants["Compact disc"] == "Compact disc"
    assert variants["PSV_Eindhoven"] == "PSV Eindhoven"


def test_title_and_page_id_counts_differ_when_a_title_belongs_to_another_page():
    variants = {"Philips": "Philips"}
    lines = [
        row("revision", "create", 100, "Philips", "Philips"),
        row("revision", "create", 999, "Philips", "Philips"),
    ]
    by_title, by_page_id = count_keywords(lines, variants, {100: "Philips"})
    assert by_title[("Philips", "revision", "create")] == 2
    assert by_page_id[("Philips", "revision", "create")] == 1


def test_entities_other_than_page_and_revision_are_ignored():
    variants = {"Philips": "Philips"}
    lines = [row("user", "create", 100, "Philips", "Philips")]
    by_title, by_page_id = count_keywords(lines, variants, {100: "Philips"})
    assert not by_title and not by_page_id


def test_a_comment_equal_to_a_title_does_not_match():
    variants = {"Philips": "Philips"}
    lines = [row("revision", "create", 5, "Other", "Other", comment="Philips")]
    by_title, _ = count_keywords(lines, variants, {})
    assert not by_title


def test_move_events_are_counted_separately_from_creates():
    variants = {"Health_technology": "Health technology", "Health technology": "Health technology"}
    lines = [
        row("page", "move", 7, "Health_technology", "Health_technology_in_the_United_States"),
        row("revision", "create", 7, "Health_technology", "Health_technology"),
    ]
    by_title, _ = count_keywords(lines, variants, {7: "Health technology"})
    assert by_title[("Health technology", "page", "move")] == 1
    assert by_title[("Health technology", "revision", "create")] == 1


def test_revision_creates_counts_only_revision_create_events():
    lines = [
        row("revision", "create", 1, "A", "A"),
        row("revision", "create", 2, "B", "B"),
        row("page", "create", 3, "C", "C"),
        row("user", "create", None, "", ""),
    ]
    assert revision_creates(lines) == 2


def test_per_million_normalises_counts():
    assert per_million(25, 4_601_984) == pytest.approx(5.4324, rel=1e-4)
    assert per_million(0, 5_465_097) == 0


def test_per_million_rejects_zero_denominator():
    with pytest.raises(ValueError):
        per_million(1, 0)
