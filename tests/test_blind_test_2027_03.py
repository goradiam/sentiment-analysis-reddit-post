"""The March 2027 blind test, on invented data. The last tests use saved open months only."""
import datetime
import json
import subprocess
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

    def missing():
        raise urllib.error.HTTPError("u", 404, "not there", {}, None)
    with pytest.raises(urllib.error.HTTPError):
        bt.patient(missing, sleep=waits.append)
    assert len(waits) == 1


@pytest.mark.parametrize("error", [urllib.error.HTTPError("u", 503, "down", {}, None), TimeoutError()])
def test_a_server_or_connection_failure_is_tried_again_then_raised(error):
    waits = []

    def broken():
        raise error
    with pytest.raises(type(error)):
        bt.patient(broken, sleep=waits.append)
    assert len(waits) == bt.ATTEMPTS - 1


def dump_line(entity, kind, page, namespace, wiki="enwiki", when="2026-11-05 10:00:00.0"):
    fields = [""] * bt.DUMP_FIELDS
    fields[0], fields[2], fields[3], fields[4], fields[28], fields[31] = wiki, entity, kind, when, page, namespace
    return "\t".join(fields)


def test_edits_are_counted_by_article_id(tmp_path):
    dump = tmp_path / f"2026-12.enwiki.{MONTH}.tsv"
    rows = [dump_line("revision", "create", "100", "0")] * 3 + [dump_line("revision", "create", "100", "1"),
                                                                dump_line("page", "move", "100", "0", when="")]
    dump.write_text("\n".join(rows) + "\n")
    assert bt.count_edits(dump, MONTH, {"T00": ["100"], "T01": ["101"]})["edits"] == {"T00": 3, "T01": 0}
    dump.write_text("\n".join(rows + ["cut off"]) + "\n")
    with pytest.raises(ValueError, match="integrity"):
        bt.count_edits(dump, MONTH, {"T00": ["100"]})


@pytest.mark.parametrize("name", ["2029-12.enwiki.2026-11.tsv", "2026-11.dewiki.2026-11.tsv",
                                  "2026-11.enwiki.2026-10.tsv", "old.2026-11.tsv"])
def test_an_edit_file_with_the_wrong_name_is_refused(tmp_path, name):
    with pytest.raises(SystemExit, match="file name"):
        bt.count_edits(tmp_path / name, MONTH, {})


@pytest.mark.parametrize("row, why", [({"wiki": "dewiki"}, "English"), ({"when": "1999-01-01 00:00:00.0"}, "outside")])
def test_an_edit_file_holding_other_data_is_refused(tmp_path, row, why):
    dump = tmp_path / f"{MONTH}.enwiki.{MONTH}.tsv"
    dump.write_text(dump_line("revision", "create", "100", "0", **row) + "\n")
    with pytest.raises(ValueError, match=why):
        bt.count_edits(dump, MONTH, {"T00": ["100"]})


def test_the_blind_edit_file_must_have_the_size_the_server_reports(place, tmp_path, monkeypatch):
    monkeypatch.setattr(bt, "guard", lambda month: None)
    monkeypatch.setattr(bt, "require_committed", lambda path: None)
    dump = tmp_path / "2027-03.enwiki.2027-03.tsv.bz2"
    dump.write_bytes(b"short")
    with pytest.raises(SystemExit, match="server's has 999"):
        bt.fetch_edits(bt.BLIND, dump, look_up=lambda url: {"bytes": 999})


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


def test_a_partial_file_that_this_code_did_not_write_is_not_trusted(place):
    bt.save(bt.folder(MONTH) / f"partial_{MONTH}.json", {"month": MONTH, "names": {"T00": {"100": 999999}}})
    with pytest.raises(SystemExit, match="Delete it"):
        bt.fetch_views(MONTH, MONTH, source_for=lambda _: Source(place), total_for=lambda _: 10)


def test_views_with_too_many_incomplete_lines_are_refused(place):
    source = Source(place)
    source.tally = [1000, 2]
    with pytest.raises(ValueError, match="incomplete"):
        bt.fetch_views(MONTH, MONTH, source_for=lambda _: source, total_for=lambda _: 10)


def write_run(tmp_path, monkeypatch, month):
    """A whole invented run of `month`, ready to evaluate."""
    topics, _, views, edits, levels = invented()
    monkeypatch.setattr(bt, "DATA", tmp_path)
    used = {month, bt.REFERENCE, *bt.window(month)}
    bt.save(tmp_path / "topics.json", {"topics": topics})
    bt.save(tmp_path / "alarm_levels.json", levels)
    bt.save(bt.folder(month) / "moves.json", {})
    for m in used:
        bt.save(bt.folder(month) / f"views_{m}.json", {**views[USED[0]], "month": m})
    counted = dict.fromkeys(("file", "bytes", "sha256", "rows", "malformed"), 1)
    bt.save(bt.folder(month) / f"edits_{month}.json", {"month": month, "edits": edits, **counted})
    return bt.folder(month)


def test_a_result_records_its_inputs_and_needs_exactly_the_listed_names(tmp_path, monkeypatch):
    here = write_run(tmp_path, monkeypatch, MONTH)
    result = bt.evaluate(MONTH)
    assert result["run"]["inputs"]["moves.json"] == bt.digest(here / "moves.json")
    assert len(result["run"]["inputs"]) == len(bt.view_files(MONTH)) + 2 and result["shares"]["T00"][MONTH]
    (here / "result.json").unlink()
    short = bt.load(here / f"views_{MONTH}.json")
    del short["names"]["T00"]
    bt.save(here / f"views_{MONTH}.json", short)
    with pytest.raises(SystemExit, match="exactly the listed names"):
        bt.evaluate(MONTH)


def test_without_usable_edits_the_other_three_tests_still_run(tmp_path, monkeypatch):
    here = write_run(tmp_path, monkeypatch, MONTH)
    with pytest.raises(SystemExit, match="exists"):
        bt.evaluate(MONTH, edits_not_usable=True)
    (here / f"edits_{MONTH}.json").unlink()
    result = bt.evaluate(MONTH, edits_not_usable=True)
    assert result["test_1_primary"]["passed"] is None and "not_scored" not in result
    assert [result[k]["passed"] for k in ("test_2", "test_3", "test_4")] == [True] * 3


def test_edits_cannot_be_given_up_on_before_the_deadline(monkeypatch):
    monkeypatch.setattr(bt, "guard", lambda month: None)
    with pytest.raises(SystemExit, match="may still become usable"):
        bt.evaluate(bt.BLIND, edits_not_usable=True, today=datetime.date(2027, 7, 31))


@pytest.fixture(name="repo")
def _repo(tmp_path, monkeypatch):
    """A small git repository holding stand-ins for the frozen files."""
    monkeypatch.setattr(bt, "ROOT", tmp_path)
    monkeypatch.setattr(bt, "LOG", tmp_path / "log.md")

    def commit(message, date="2027-02-01T00:00:00", **files):
        for name, text in files.items():
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text(text)
        env = {"GIT_COMMITTER_DATE": date, "PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                                     "commit", "-qm", message]):
            subprocess.run(["git", *args], cwd=tmp_path, env=env, check=True)
        return bt.git("rev-parse", "HEAD").stdout.strip()
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    return commit


def test_the_freeze_holds_until_a_fix_is_logged(repo):
    frozen = repo("freeze", **{name: "one" for name in bt.FROZEN})
    line = f"**Freeze commit:** `{frozen}`\n"
    bt.LOG.write_text(line)
    with pytest.raises(SystemExit, match="log.md"):  # the log itself must be committed
        bt.require_freeze()
    repo("log")
    assert bt.require_freeze() == frozen
    fixed = repo("fix", **{bt.FROZEN[1]: "two"})
    with pytest.raises(SystemExit, match="changed since"):
        bt.require_freeze()
    repo("say why", **{"log.md": line + f"**Fix commit:** `{fixed}` a new column in the edit file\n"})
    assert bt.require_freeze() == frozen and bt.fix_commits() == [fixed]


def test_a_freeze_made_too_late_is_refused(repo):
    frozen = repo("freeze", date="2027-03-05T00:00:00", **{name: "one" for name in bt.FROZEN})
    repo("log", **{"log.md": f"**Freeze commit:** `{frozen}`\n"})
    with pytest.raises(SystemExit, match="after 2027-02-28"):
        bt.require_freeze()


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
