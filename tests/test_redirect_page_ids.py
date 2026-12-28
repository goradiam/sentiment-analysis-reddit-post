import bz2
import random

import pytest

from samples.validation import redirect_page_ids as rp


@pytest.fixture(scope="module", name="archive")
def _archive():
    """A sorted file of several bzip2 blocks, with one title whose lines fill more than a block."""
    rng = random.Random(1)
    lines = [f"en.wikipedia T{i:06d} {i} desktop {i % 97 + 1} {rng.getrandbits(200):x}" for i in range(0, 60000, 2)]
    lines += [f"en.wikipedia T030000 {n} mobile-web 1 {rng.getrandbits(200):x}" for n in range(15000)]
    broken = ["en.wikipedia T011000x", "a_title_with", "line_breaks null mobile-app 1 A1"]
    lines = sorted(lines, key=lambda line: line.split(" ")[1])
    tail = [f"zz.wikipedia Z{i:06d} 1 desktop 1 {rng.getrandbits(200):x}" for i in range(20000)]
    text = "\n".join(["aa.wikipedia A 1 desktop 1 A1", *lines[:5501], *broken, *lines[5501:], *tail]) + "\n"
    return bz2.compress(text.encode()), lines


def test_every_title_is_found_whole_wherever_it_lies(archive):
    data, lines = archive
    for chunk in (400_000, 700_000):
        source = rp.SortedFile(lambda at, n: data[at:at + n], len(data), chunk)
        for number in (2, 11000, 29998, 30000, 30002, 45678, 59990):
            title = f"T{number:06d}"
            found = source.find((rp.WIKI, title.encode()))
            assert [line.decode() for line in found] == [line for line in lines if line.split(" ")[1] == title]
        assert source.find((rp.WIKI, b"T000003")) == []


def test_a_title_at_the_very_end_is_refused_not_guessed(archive):
    data, _ = archive
    with pytest.raises(ValueError):
        rp.SortedFile(lambda at, n: data[at:at + n], len(data)).find((b"zz.wikipedia", b"Z019999"))


def test_views_are_added_per_page():
    rows = [b"en.wikipedia X 7 desktop 3 A3", b"en.wikipedia X 7 mobile-web 2 B2", b"en.wikipedia X null mobile-app 1 A1"]
    assert rp.by_page(rows) == {"7": 5, "null": 1}


def test_report_finds_a_name_that_led_elsewhere(monkeypatch):
    monkeypatch.setattr(rp, "titles", lambda: {"T": ["Own"]})
    monkeypatch.setattr(rp, "extra_titles", lambda lists: {"T": {"Alias": False}})
    monkeypatch.setattr(rp, "same_topic_names", lambda lists: {"T": {"Own", "Alias"}})
    monkeypatch.setattr(rp, "_load", lambda path: {"Alias": {}})
    ids = {"2018-08": {"Own": {"1": 9}, "Alias": {"2": 6, "1": 3}}, "2026-08": {"Own": {"1": 9}, "Alias": {"1": 5, "null": 1}}}
    logs = {"Own": [], "Alias": [{"date": "2020-03-29", "action": "move", "page": 2, "to": "List"}]}
    api = {"Own": {"2018-08": 9, "2026-08": 9}, "Alias": {"2018-08": 9, "2026-08": 7}}
    result = rp.report(ids, {"1": "Own", "2": "List"}, logs, api, {})
    assert [(r["name"], r["month"], r["led_to"], r["views_elsewhere"]) for r in result["led_elsewhere"]] == [("Alias", "2018-08", "List", 6)]
    assert [(r["name"], r["month"]) for r in result["views_do_not_match"]] == [("Alias", "2026-08")]
    assert result["events_to_look_at"][0]["page_is_now"] == "List" and result["checked"] == 4
