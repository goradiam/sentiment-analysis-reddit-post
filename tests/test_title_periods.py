from pathlib import Path

import pytest

from src.data.title_periods import (
    PERIODS, Override, citation_to_move, load_moves, load_overrides, period_terms, validate,
)
from src.monitoring.clickstream_drift import load_terms

SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "clickstream_drift"


def setup():
    base = load_terms(SAMPLE / "terms.tsv")
    keywords = {keyword for keyword, _, _ in base}
    return base, keywords, load_overrides(SAMPLE / "terms_by_period.tsv"), load_moves(SAMPLE / "title_events.tsv")


def test_every_override_is_backed_by_a_logged_move():
    _, keywords, overrides, moves = setup()
    assert validate(overrides, keywords, moves) == []


def test_validation_catches_a_citation_not_in_the_log():
    _, keywords, overrides, moves = setup()
    bad = [Override(keyword="CD-i", period="2018-08", titles=("CD-i",), evidence=("2001-01-01:X->Y",))]
    problems = validate(bad, keywords, moves)
    assert any("not in title_events" in p for p in problems)


def test_2018_titles_for_renamed_keywords():
    base, _, overrides, _ = setup()
    terms = {k: titles for k, titles, _ in period_terms(base, overrides, "2018-08")}
    assert terms["CD-i"] == ["Philips_CD-i", "CD-i"]
    assert terms["Philips Norelco"] == ["Norelco"]
    assert terms["Health technology"] == ["Health_technology", "Health_technology_in_the_United_States"]
    assert terms["Signify N.V."] == ["Signify_(company)", "Philips_Lighting"]
    assert terms["Cassette tape"] == ["Compact_Cassette", "Cassette_tape"]
    assert terms["Ventilator"] == ["Medical_ventilator", "Ventilator", "Mechanical_ventilation"]
    assert terms["Hillhouse Investment"] == ["Hillhouse_Capital_Group", "Hillhouse_Capital"]


def test_2024_titles_use_current_names():
    base, _, overrides, _ = setup()
    terms = {k: titles for k, titles, _ in period_terms(base, overrides, "2024-08")}
    assert terms["CD-i"] == ["CD-i"]
    assert terms["Philips Norelco"] == ["Philips_Norelco"]
    assert terms["Signify N.V."] == ["Signify_N.V.", "Philips_Lighting"]


def test_unchanged_keywords_keep_base_titles():
    base, _, overrides, _ = setup()
    base_map = {k: t for k, t, _ in base}
    terms = {k: t for k, t, _ in period_terms(base, overrides, "2024-08")}
    assert terms["Philips"] == base_map["Philips"]
    assert terms["Respironics"] == base_map["Respironics"]


def test_all_periods_produce_a_full_term_list():
    base, _, overrides, _ = setup()
    for period in PERIODS:
        assert len(period_terms(base, overrides, period)) == len(base)


def test_unknown_period_is_an_error():
    base, _, overrides, _ = setup()
    with pytest.raises(ValueError):
        period_terms(base, overrides, "1999-01")


def test_citation_parser_rejects_malformed_text():
    with pytest.raises(ValueError):
        citation_to_move("2019-10-24 Philips_CD-i CD-i")
