import json

import pytest

from samples.validation import redirect_views as rv

MONTHS = [f"{y}-{m:02d}" for y in range(2018, 2027) for m in range(1, 13)][:107]


def _setup(monkeypatch, extras, base=100):
    monkeypatch.setattr(rv, "titles", lambda: {"Topic": ["New", "Old"]})
    lists = {"current_title": {"New": "New", "Old": "New"}, "to_section": {"New": {"Old": False, **extras}}}
    raw = {"total": {m: 1_000_000 for m in MONTHS}, "titles": {"New": {m: base for m in MONTHS}, "Old": {}}}
    return lists, raw


def test_known_titles_are_not_counted_twice(monkeypatch):
    lists, _ = _setup(monkeypatch, {"Nickname": False, "Part": True})
    assert rv.extra_titles(lists) == {"Topic": {"Nickname": False, "Part": True}}


def test_small_steady_redirects_do_not_affect_a_topic(monkeypatch):
    lists, raw = _setup(monkeypatch, {"Nickname": False, "Part": True})
    row = rv.report(lists, {"Nickname": {m: 4 for m in MONTHS}, "Part": {m: 50 for m in MONTHS}}, raw)[0]
    assert (row["gain"], row["section_gain"], row["affected"]) == (0.04, 0.5, False)
    assert row["change_before"] == row["change_after"] == 0


def test_a_redirect_that_bends_the_trend_is_flagged(monkeypatch):
    lists, raw = _setup(monkeypatch, {"Former": False})
    row = rv.report(lists, {"Former": {m: 10 for m in MONTHS if m < "2019-01"}}, raw)[0]
    assert row["gain"] < 0.05 and row["change_after"] == pytest.approx(-0.0909, abs=1e-4) and row["affected"]


def test_missing_views_stop_the_report(monkeypatch):
    lists, raw = _setup(monkeypatch, {"Nickname": False})
    with pytest.raises(SystemExit, match="--fetch"):
        rv.report(lists, {}, raw)


def test_saved_redirect_result_matches_the_saved_data():
    lists, views, raw = (json.loads(p.read_text(encoding="utf-8")) for p in (rv.LISTS, rv.VIEWS, rv.RAW))
    assert rv.report(lists, views, raw["user"]) == json.loads(rv.RESULT.read_text(encoding="utf-8"))
