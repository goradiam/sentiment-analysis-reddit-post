import gzip
import json

import pytest

from samples.validation import neighbours as nb

MONTHS = [f"{y}-{m:02d}" for y in (2018, 2026) for m in range(1, 12)]
RAW = {"total": {m: 1_000_000 for m in MONTHS}, "titles": {}}


def _series(before, after):
    return {m: before if m < "2020" else after for m in MONTHS}


def _report(monkeypatch, own, others):
    monkeypatch.setattr(nb, "titles", lambda: {"Topic": ["Topic"]})
    raw = RAW | {"titles": {"Topic": _series(100, own)}}
    return nb.report({"Topic": list(others)}, others, raw)[0]


def test_clicks_count_links_in_both_directions(tmp_path):
    path = tmp_path / "c.tsv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write("A\tTopic\tlink\t30\nTopic\tA\tlink\t12\nother-search\tTopic\texternal\t99\nB\tC\tlink\t50\nbroken\n")
    assert nb.clicks(str(path), {"T": ["Topic"]}) == {"T": {"A": 42}}


def test_rank_needs_both_months_and_skips_tracked_titles():
    assert nb.rank({"A": 10, "B": 80, "C": 10}, {"A": 90, "B": 5, "D": 5}, {"C"}) == ["A", "B"]
    assert nb.rank({"A": 1, "B": 1}, {"A": 1, "B": 1}, {"A"}) == ["B"]


def test_people_redirects_and_lookup_pages_are_left_out():
    pages = [{"title": "Snoring"}, {"title": "Some Person", "categories": [{"title": "Category:1956 births"}]},
             {"title": "Old name", "redirect": True}, {"title": "Phillips", "pageprops": {"disambiguation": ""}},
             {"title": "Gone", "missing": True}, {"title": "Late Person"},
             {"title": "Late Person", "categories": [{"title": "Category:Living people"}]}]
    assert nb.suitable(pages) == {"Snoring"}


@pytest.mark.parametrize("own, verdict", [(50, "fell more than its field"), (85, "moved with its field"), (150, "rose more than its field")])
def test_verdict_uses_the_spread_of_neighbours(monkeypatch, own, verdict):
    others = {f"N{i}": _series(100, 80 + i) for i in range(12)}
    assert _report(monkeypatch, own, others)["verdict"] == verdict


def test_new_articles_do_not_count_as_neighbours(monkeypatch):
    others = {f"N{i}": _series(100, 90) for i in range(9)} | {"New": {m: 90 for m in MONTHS if m > "2020"}}
    row = _report(monkeypatch, 90, others)
    assert row["neighbours"] == 9 and row["verdict"] == "too few neighbours"


def test_saved_result_matches_the_saved_views():
    chosen, views, result = (json.loads(p.read_text(encoding="utf-8")) for p in (nb.CHOSEN, nb.VIEWS, nb.RESULT))
    raw = json.loads(nb.RAW.read_text(encoding="utf-8"))["user"]
    assert nb.report(chosen, views, raw) == result
