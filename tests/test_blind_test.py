import json
from pathlib import Path

import pytest

from samples.validation import blind_test as bt

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "mediawiki_history_2018_08_sample.tsv"


def _month(edits, views):
    return {f"k{i:02d}": {"edits": e, "views": v} for i, (e, v) in enumerate(zip(edits, views))}


def test_baseline_reproduces_the_plan():
    result = bt.baseline()["2018_08_to_2024_08"]
    assert result["keywords"] == 29 and result["dropped_no_views"] == []
    assert result["test_1_primary"]["passed"] is True
    assert result["test_2"]["passed"] is False and result["test_2"]["needed"] == 14
    assert result["test_3"]["passed"] is True
    json.dumps(result)


def test_pass_counts_match_the_plan_table():
    table = {12: 10, 13: 10, 14: 11, 15: 12, 16: 12, 17: 13, 18: 13, 19: 14, 20: 15, 21: 15, 22: 16,
             23: 16, 24: 17, 25: 18, 26: 18, 27: 19, 28: 19, 29: 20}
    assert {n: bt.needed_agreements(n) for n in table} == table


def test_level_test_detects_a_link_and_rejects_the_reverse():
    views = list(range(100, 130))
    assert bt.level_test(list(range(30)), views)["passed"] is True
    reverse = bt.level_test(list(range(30, 0, -1)), views)
    assert reverse["passed"] is False and reverse["p_value"] > 0.99


def test_direction_test_ignores_unchanged_and_needs_enough_pairs():
    before, after = _month([1] * 14, [10] * 14), _month([2] * 13 + [1], [20] * 14)
    result = bt.direction_test(before, after)
    assert result["n"] == 13 and result["passed"] is True
    few = bt.direction_test(_month([1] * 5, [10] * 5), _month([2] * 5, [20] * 5))
    assert few["passed"] is None and few["needed"] is None


def test_excluded_and_missing_keywords_do_not_count():
    before = _month(range(20), range(100, 120))
    after = _month(range(20), range(200, 220))
    after["k03"]["views"] = None
    for month in (before, after):
        month["Philips"] = {"edits": 999, "views": 1}
    result = bt.run_tests(before, after)
    assert result["keywords"] == 19 and result["dropped_no_views"] == ["k03"]
    assert "Philips" in result["excluded_values"]


def test_count_edits_reads_the_real_fixture():
    result = bt.count_edits(FIXTURE, "2018-08")
    assert result["malformed"] == 0 and result["rows"] == 31
    assert result["edits"]["Respironics"] == 3


def test_count_edits_stops_on_malformed_rows(tmp_path):
    bad = tmp_path / "bad.tsv"
    bad.write_text(FIXTURE.read_text(encoding="utf-8") + "broken\trow\n", encoding="utf-8")
    with pytest.raises(ValueError, match="integrity"):
        bt.count_edits(bad, "2018-08")


def test_blind_month_is_refused_without_a_freeze(tmp_path, monkeypatch):
    plan = tmp_path / "plan.md"
    plan.write_text("**Freeze commit:** _not set_\n", encoding="utf-8")
    assert bt.freeze_commit(plan) is None
    monkeypatch.setattr(bt, "freeze_commit", lambda: None)
    with pytest.raises(SystemExit, match="no freeze commit"):
        bt.require_freeze("2026-08")
    with pytest.raises(SystemExit, match="neither"):
        bt.require_freeze("2026-03")
    assert bt.require_freeze("2018-08") is None


def test_changed_frozen_files_are_refused(monkeypatch):
    class Result:
        returncode, stdout, stderr = 0, "samples/clickstream_drift/terms.tsv\n", ""

    monkeypatch.setattr(bt, "freeze_commit", lambda: "a" * 40)
    monkeypatch.setattr(bt.subprocess, "run", lambda *a, **k: Result)
    with pytest.raises(SystemExit, match="frozen files changed"):
        bt.require_freeze("2026-08")


def test_outputs_are_never_overwritten(tmp_path):
    path = tmp_path / "out.json"
    bt._write_new(path, {"a": 1})
    with pytest.raises(FileExistsError):
        bt._write_new(path, {"a": 2})
