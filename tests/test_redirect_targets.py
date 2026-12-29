from samples.validation import redirect_targets as rt


def _rev(stamp, text):
    return {"timestamp": f"{stamp}T00:00:00Z", "content": text}


def test_targets_are_read_in_every_common_form():
    assert rt.target("#REDIRECT [[compact disc]]") == "Compact_disc"
    assert rt.target("# redirect: [[ :FDA#History | x]]") == "FDA#History"
    assert rt.target("{{rfd|notice}}\n#REDIRECT [[A]]\n{{end}}") == "A"
    assert rt.target("An article about [[A]]") is None


def test_spans_keep_only_changes_of_target():
    pages = [_rev("2020-01-03", "#REDIRECT [[B]]"), _rev("2020-01-02", "#redirect [[A]] "), _rev("2020-01-01", "#REDIRECT [[A]]")]
    assert rt.spans(pages) == [["2020-01-01T00:00:00Z", "A"], ["2020-01-03T00:00:00Z", "B"]]


def test_only_time_outside_the_topic_since_2018_counts():
    history = [["2010-01-01T00:00:00Z", "Other"], ["2018-01-11T00:00:00Z", "Own#Part"], ["2020-01-01T00:00:00Z", "Else"]]
    found = rt.elsewhere(history, {"Own"}, "2020-01-06T00:00:00Z")
    assert [(s["target"], s["start"], s["days"]) for s in found] == [("Other", "2018-01-01", 10.0), ("Else", "2020-01-01", 5.0)]


def test_months_that_led_elsewhere_are_removed(monkeypatch):
    monkeypatch.setattr(rt, "titles", lambda: {"T": ["Own"]})
    monkeypatch.setattr(rt, "saved_counted", lambda: {"T": ["Alias", "Tiny"]})
    lists = {"current_title": {}, "to_section": {"Own": {"Alias": False, "Tiny": False}}}
    views = {"Alias": {"2018-02": 50, "2018-03": 50, "2026-02": 50}, "Tiny": {"2018-02": 1}}
    months = [f"{y}-{m:02d}" for y in (2018, 2026) for m in range(1, 12)]
    raw = {"titles": {"Own": dict.fromkeys(months, 100)}, "total": dict.fromkeys(months, 1000)}
    history = {"Alias": [["2018-03-05T00:00:00Z", "Else"], ["2018-03-20T00:00:00Z", "Own"]]}
    result = rt.report(lists, views, raw, history, "2026-12-01T00:00:00Z")
    assert result["led_elsewhere"][0]["views_elsewhere"] == 50
    assert result["before_first_edit"] == [{"topic": "T", "name": "Alias", "first_edit": "2018-03-05", "views_before": 50}]
    assert len(result["topics"]) == 1 and result["topics"][0]["change_now"] < result["topics"][0]["change_cleaned"]


def test_a_main_title_that_led_elsewhere_can_leave_no_base_figure(monkeypatch):
    monkeypatch.setattr(rt, "titles", lambda: {"T": ["New", "Old"]})
    monkeypatch.setattr(rt, "saved_counted", lambda: {"T": []})
    months = [f"{y}-{m:02d}" for y in (2018, 2026) for m in range(1, 12)]
    raw = {"titles": {"New": {"2026-01": 9000}, "Old": dict.fromkeys(months, 1)}, "total": dict.fromkeys(months, 1000)}
    history = {"Old": [["2010-01-01T00:00:00Z", "Parent"], ["2021-01-26T00:00:00Z", "New"]]}
    topic = rt.report({"current_title": {"Old": "New"}, "to_section": {}}, {}, raw, history, "2026-12-01T00:00:00Z")["topics"][0]
    assert topic["change_cleaned"] is None and topic["affected"]


def test_histories_are_compared_with_page_ids():
    history = {"A": [["2010-01-01T00:00:00Z", "X#Part"]], "B": [["2010-01-01T00:00:00Z", None]], "C": [["2018-08-02T00:00:00Z", "X"]]}
    ids = {"2018-08": {"A": {"1": 5, "null": 9}, "B": {"1": 5}, "C": {"2": 1}}}
    found = rt.disagreements(history, ids, {"1": "X", "2": "Y"}, {"T": {"A", "B", "C", "X"}})
    assert found == []
    found = rt.disagreements(history, ids, {"1": "Z", "2": "Y"}, {"T": {"A", "B", "C", "X"}})
    assert found == [{"name": n, "month": "2018-08", "history": h, "page_id": "Z"} for n, h in (("A", "X"), ("B", "B"))]


def test_a_name_that_pointed_to_a_former_article_led_elsewhere():
    away = rt.misdirected()["CD-i"]["Green_Book_(CD-interactive_standard)"]
    assert [(s["target"], s["start"], s["end"]) for s in away] == [("Green_Book_(CD_standard)", "2018-01-01", "2019-10-10")]
