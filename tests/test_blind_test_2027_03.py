"""The March 2027 blind test, on invented data. The last tests use saved open months only."""
import datetime
import json
import urllib.error

import pandas as pd
import pytest

from samples.validation import blind_test_2027_03 as bt

MONTH = "2026-11"
USED = [*bt.window(MONTH), MONTH]


def invented(count=30):
    """Topics T00.., each with one article, one name and more views than the one before."""
    topics = {f"T{i:02d}": {"names": [f"T{i:02d}"], "articles": {str(100 + i): f"T{i:02d}"}} for i in range(count)}
    names = {t: spec["names"] for t, spec in topics.items()}
    views = {m: {"month": m, "total": 1_000_000,
                 "names": {f"T{i:02d}": {str(100 + i): 100 + i} for i in range(count)}} for m in USED}
    edits = {f"T{i:02d}": i for i in range(count)}
    levels = {t: 0.3 for t in topics}
    return topics, names, views, edits, levels


def run(topics, names, views, edits, levels):
    return bt.run_tests(MONTH, topics, names, views, edits, levels)


def test_all_four_pass_on_a_steady_invented_month():
    result = run(*invented())
    assert [result[k]["passed"] for k in ("test_1_primary", "test_2", "test_3", "test_4")] == [True] * 4
    assert result["topics"] == 30 and result["test_3"]["needed"] == 24
    assert result["test_1_primary"]["correlation"] == pytest.approx(1)


def test_alarms_count_real_jumps_and_a_doubling_is_noticed():
    topics, names, views, edits, levels = invented()
    for i in range(4):
        views[MONTH]["names"][f"T{i:02d}"] = {str(100 + i): 500}
    result = run(topics, names, views, edits, levels)
    assert result["test_2"]["alarms"] == ["T00", "T01", "T02", "T03"] and not result["test_2"]["passed"]


def test_a_name_with_a_new_use_is_not_counted():
    topics, names, views, edits, levels = invented()
    views[MONTH]["names"]["T05"] = {"105": 105, "999": 5_000}  # most readers of the name went to another page
    row = run(topics, names, views, edits, levels)["values"]["T05"]
    assert row["views"] == 105 and row["other_page_share"] == pytest.approx(5_000 / 5_105)


def test_a_renamed_article_keeps_its_count_once_the_new_name_is_added():
    topics, names, views, edits, levels = invented()
    events = {"T05": [{"logpage": 105, "timestamp": "2026-11-10T00:00:00Z", "params": {"target_title": "New name"}},
                      {"logpage": 555, "timestamp": "2026-11-11T00:00:00Z", "params": {"target_title": "Other page"}}],
              "New name": [{"logpage": 105, "timestamp": "2026-12-02T00:00:00Z", "params": {"target_title": "Too late"}}]}
    moved = bt.new_names(topics, MONTH, ask=lambda title: events.get(title, []))
    assert moved == {"T05": ["New_name"]}
    views[MONTH]["names"].update({"T05": {"105": 5}, "New_name": {"105": 100}})
    for m in bt.window(MONTH):
        views[m]["names"]["New_name"] = {}
    names["T05"] = names["T05"] + moved["T05"]
    assert run(topics, names, views, edits, levels)["values"]["T05"]["views"] == 105


@pytest.mark.parametrize("found, why", [({}, "no views"), ({"105": 80, "null": 20}, "no ID")])
def test_a_topic_is_dropped_and_named(found, why):
    topics, names, views, edits, levels = invented()
    views["2026-02"]["names"]["T05"] = found
    result = run(topics, names, views, edits, levels)
    assert why in result["dropped"]["T05"] and result["topics"] == 29 and "T05" not in result["values"]
    assert result["test_3"]["needed"] == 24


def test_too_few_topics_means_not_tested():
    topics, names, views, edits, levels = invented()
    for i in range(8):
        views[MONTH]["names"][f"T{i:02d}"] = {}
    result = run(topics, names, views, edits, levels)
    assert result["outcome"].startswith("not tested") and "test_1_primary" not in result


@pytest.fixture(name="place")
def _place(tmp_path, monkeypatch):
    topics, _, views, _, _ = invented(3)
    monkeypatch.setattr(bt, "DATA", tmp_path)
    bt.save(tmp_path / "topics.json", {"topics": topics})
    bt.save(bt.folder(MONTH) / "moves.json", {})
    return views[MONTH]["names"]


class Source:
    def __init__(self, names, fail_at=None):
        self.names, self.fail_at, self.asked = names, fail_at, []

    def find(self, wanted):
        name = wanted[1].decode()
        if name == self.fail_at:
            raise urllib.error.URLError("connection lost")
        self.asked.append(name)
        return [f"en.wikipedia {name} {page} desktop {views} x".encode() for page, views in self.names.get(name, {}).items()]


def test_a_failed_download_is_not_zero_and_a_rerun_carries_on(place):
    with pytest.raises(urllib.error.URLError):
        bt.fetch_views(MONTH, MONTH, source_for=lambda _: Source(place, fail_at="T01"), total_for=lambda _: 10)
    here = bt.folder(MONTH)
    assert not (here / f"views_{MONTH}.json").exists()
    assert list(bt.load(here / f"partial_{MONTH}.json")["names"]) == ["T00"]
    again = Source({k: v for k, v in place.items() if k != "T02"})
    bt.fetch_views(MONTH, MONTH, source_for=lambda _: again, total_for=lambda _: 10)
    saved = bt.load(here / f"views_{MONTH}.json")
    assert again.asked == ["T01", "T02"] and saved["names"]["T02"] == {} and saved["total"] == 10
    assert not (here / f"partial_{MONTH}.json").exists()
    with pytest.raises(SystemExit, match="exists"):
        bt.fetch_views(MONTH, MONTH, source_for=lambda _: again, total_for=lambda _: 10)


def test_rate_limits_wait_as_told_and_other_errors_are_raised():
    waits, calls = [], []

    def limited():
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.HTTPError("u", 429, "slow down", {"Retry-After": "7"}, None)
        return "ok"
    assert bt.patient(limited, sleep=waits.append) == "ok" and waits == [8]

    def broken():
        raise urllib.error.HTTPError("u", 503, "down", {}, None)
    with pytest.raises(urllib.error.HTTPError):
        bt.patient(broken, sleep=waits.append)


def dump_line(entity, kind, page, namespace):
    fields = [""] * bt.DUMP_FIELDS
    fields[2], fields[3], fields[28], fields[31] = entity, kind, page, namespace
    return "\t".join(fields)


def test_edits_are_counted_by_article_id(tmp_path):
    dump = tmp_path / f"2026-12.enwiki.{MONTH}.tsv"
    rows = [dump_line("revision", "create", "100", "0")] * 3 + [dump_line("revision", "create", "100", "1"),
                                                                dump_line("page", "move", "100", "0")]
    dump.write_text("\n".join(rows) + "\n")
    assert bt.count_edits(dump, MONTH, {"T00": ["100"], "T01": ["101"]})["edits"] == {"T00": 3, "T01": 0}
    with pytest.raises(SystemExit, match="file name"):
        bt.count_edits(dump, "2026-10", {})
    dump.write_text("\n".join(rows + ["cut off"]) + "\n")
    with pytest.raises(ValueError, match="integrity"):
        bt.count_edits(dump, MONTH, {"T00": ["100"]})


def test_the_blind_month_is_refused_without_a_freeze_and_before_it_ends(monkeypatch, tmp_path):
    monkeypatch.setattr(bt, "LOG", tmp_path / "log.md")
    for step in (lambda: bt.fetch_moves(bt.BLIND), lambda: bt.fetch_views(bt.BLIND, "2026-08"),
                 lambda: bt.evaluate(bt.BLIND)):
        with pytest.raises(SystemExit, match="no freeze commit"):
            step()
    monkeypatch.setattr(bt, "require_freeze", lambda: "0" * 40)
    with pytest.raises(SystemExit, match="not over"):
        bt.guard(bt.BLIND, today=datetime.date(2027, 3, 31))
    bt.guard(bt.BLIND, today=datetime.date(2027, 4, 1))
    with pytest.raises(SystemExit, match="after the blind month"):
        bt.guard("2027-04")


def test_march_views_need_the_moves_and_all_twelve_earlier_months_committed(monkeypatch, tmp_path):
    monkeypatch.setattr(bt, "DATA", tmp_path)
    monkeypatch.setattr(bt, "guard", lambda month: None)
    bt.save(tmp_path / "topics.json", {"topics": invented(1)[0]})
    committed = set()

    def require(path):
        if path.name not in committed:
            raise SystemExit(f"refused: {path.name}")
    monkeypatch.setattr(bt, "require_committed", require)
    with pytest.raises(SystemExit, match="moves.json"):
        bt.fetch_views(bt.BLIND, bt.BLIND)
    committed.update(["moves.json", *(f"views_{m}.json" for m in bt.window(bt.BLIND)[:-1])])
    with pytest.raises(SystemExit, match="views_2027-02.json"):
        bt.fetch_views(bt.BLIND, bt.BLIND)


@pytest.mark.parametrize("month, expected, topics", [("2018-08", 0.548, 29), ("2026-08", 0.669, 30)])
def test_article_ids_give_the_known_primary_result_on_open_months(month, expected, topics):
    specs = bt.load(bt.ROOT / "samples" / "validation" / "march_2027" / "topics.json")["topics"]
    looked_up = json.loads((bt.ROOT / "samples" / "validation" / "redirect_page_ids.json").read_text())[month]
    attention = pd.read_csv(bt.ROOT / "data" / "static" / "wikipedia_attention.csv")
    edits = attention[attention["month"] == month].set_index("keyword")["edits"]
    data = {"total": 1, "names": looked_up}
    now = {t: bt.summarise(s, [n for n in s["names"] if n in looked_up], data)["views"] for t, s in specs.items()}
    kept = [t for t in specs if now[t]]
    assert len(kept) == topics
    assert bt.rank_match([edits[t] for t in kept], [now[t] for t in kept]) == pytest.approx(expected, abs=0.0005)
