import json

from samples.validation import recheck_misdirected as rm


def test_differences_show_only_the_topics_that_changed():
    before, after = [{"t": "A", "x": 1}, {"t": "B", "x": 1}], [{"t": "A", "x": 1}, {"t": "B", "x": 2}]
    assert rm.differences(before, after, "t") == [{"topic": "B", "first": before[1], "now": after[1]}]


def test_saved_recheck_matches_a_fresh_run_and_only_two_topics_change():
    result = rm.recheck()
    assert result == json.loads(rm.RESULT.read_text(encoding="utf-8"))
    jumps = json.loads(rm.planted_jumps.RESULT.read_text(encoding="utf-8"))
    fields = json.loads(rm.neighbours.RESULT.read_text(encoding="utf-8"))
    assert {d["topic"] for d in rm.differences(jumps, result["planted_jumps"], "keyword")} == {"ASML Holding", "Signify N.V."}
    changed = rm.differences(fields, result["neighbours"], "topic")
    assert [d["topic"] for d in changed] == ["ASML Holding"] and changed[0]["first"]["verdict"] == changed[0]["now"]["verdict"]
