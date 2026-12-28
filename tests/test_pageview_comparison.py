from samples.validation.pageview_comparison import DRIFT, combined, compare, keyword_titles

M = ("2018-08", "2024-08")


def _views(a, b):
    return {M[0]: a, M[1]: b}


def test_real_mapping_combines_old_and_new_titles():
    titles = keyword_titles(DRIFT / "terms.tsv", DRIFT / "terms_by_period.tsv")
    assert titles["CD-i"] == ["CD-i", "Philips_CD-i"]
    assert titles["Cassette tape"] == ["Cassette_tape", "Compact_Cassette"]
    assert set(titles["ASML Holding"]) == {"ASML_Holding", "ASML"}


def test_combined_ignores_missing_titles_but_keeps_all_missing_as_none():
    views = {"New": _views(None, 50), "Old": _views(40, None)}
    assert combined(["New", "Old"], views, M[0]) == 40
    assert combined(["New"], views, M[0]) is None


def test_rename_no_longer_looks_like_growth():
    views = {"New": _views(10, 80), "Old": _views(90, 5)}
    counts = {M[0]: {"counts": {"k": 9}}, M[1]: {"counts": {"k": 2}}}
    assert compare({"k": ["New"]}, views, counts)[0]["same_direction"] is False
    row = compare({"k": ["New", "Old"]}, views, counts)[0]
    assert row["views"] == [100, 85] and row["same_direction"] is True


def test_no_direction_when_edits_are_equal_or_views_missing():
    views = {"A": _views(1, 2), "B": _views(None, 2)}
    counts = {m: {"counts": {}} for m in M}
    assert compare({"a": ["A"]}, views, counts)[0]["same_direction"] is None
    counts[M[1]] = {"counts": {"b": 3}}
    assert compare({"b": ["B"]}, views, counts)[0]["same_direction"] is None
