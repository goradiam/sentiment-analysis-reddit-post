from pathlib import Path

import pytest

from src.data.mediawiki_history import (
    Event, count_keywords, keyword_variants, parse_row, per_million, revision_creates,
)

TERMS = Path(__file__).resolve().parents[1] / "samples" / "clickstream_drift" / "terms.tsv"


def row(entity, etype, page_id, title_hist, title_now, comment="x", namespace=0):
    """Build a row with the fields the module reads, at their schema positions."""
    fields = [""] * 32
    fields[0] = "enwiki"
    fields[2] = entity
    fields[3] = etype
    fields[4] = "2018-08-25 00:00:00.0"
    fields[5] = comment
    fields[28] = str(page_id) if page_id is not None else ""
    fields[29] = title_hist
    fields[30] = title_now
    fields[31] = str(namespace)
    return "\t".join(fields) + "\n"


def test_parse_row_reads_the_documented_positions():
    event = parse_row(row("revision", "create", 953786, "Philips", "Philips"))
    assert event == Event("revision", "create", 953786, "Philips", "Philips", 0)


def test_parse_row_returns_none_for_short_rows():
    assert parse_row("enwiki\t\trevision\tcreate\n") is None


def test_parse_row_handles_missing_page_id():
    assert parse_row(row("user", "create", None, "", "")).page_id is None


def test_variants_cover_underscore_and_space_forms():
    variants = keyword_variants(TERMS)
    assert variants["Compact_disc"] == "Compact disc"
    assert variants["Compact disc"] == "Compact disc"
    assert variants["PSV_Eindhoven"] == "PSV Eindhoven"


def test_title_and_page_id_counts_differ_when_a_title_belongs_to_another_page():
    variants = {"Philips": "Philips"}
    lines = [
        row("revision", "create", 100, "Philips", "Philips"),
        row("revision", "create", 999, "Philips", "Philips"),
    ]
    by_title, by_page_id = count_keywords(lines, variants, {100: "Philips"})
    assert by_title[("Philips", "revision", "create")] == 2
    assert by_page_id[("Philips", "revision", "create")] == 1


def test_entities_other_than_page_and_revision_are_ignored():
    variants = {"Philips": "Philips"}
    lines = [row("user", "create", 100, "Philips", "Philips")]
    by_title, by_page_id = count_keywords(lines, variants, {100: "Philips"})
    assert not by_title and not by_page_id


def test_a_comment_equal_to_a_title_does_not_match():
    variants = {"Philips": "Philips"}
    lines = [row("revision", "create", 5, "Other", "Other", comment="Philips")]
    by_title, _ = count_keywords(lines, variants, {})
    assert not by_title


def test_move_events_are_counted_separately_from_creates():
    variants = {"Health_technology": "Health technology", "Health technology": "Health technology"}
    lines = [
        row("page", "move", 7, "Health_technology", "Health_technology_in_the_United_States"),
        row("revision", "create", 7, "Health_technology", "Health_technology"),
    ]
    by_title, _ = count_keywords(lines, variants, {7: "Health technology"})
    assert by_title[("Health technology", "page", "move")] == 1
    assert by_title[("Health technology", "revision", "create")] == 1


def test_revision_creates_counts_only_revision_create_events():
    lines = [
        row("revision", "create", 1, "A", "A"),
        row("revision", "create", 2, "B", "B"),
        row("page", "create", 3, "C", "C"),
        row("user", "create", None, "", ""),
    ]
    assert revision_creates(lines) == 2


def test_denominator_counts_article_namespace_only():
    lines = [
        row("revision", "create", 1, "A", "A", namespace=0),
        row("revision", "create", 2, "Talk:A", "Talk:A", namespace=1),
        row("revision", "create", 3, "User:A", "User:A", namespace=2),
    ]
    assert revision_creates(lines) == 1
    assert revision_creates(lines, namespace=None) == 3


def test_namespace_is_read_from_its_position():
    event = parse_row(row("revision", "create", 9, "X", "X", namespace=4))
    assert event.namespace == 4


def test_per_million_normalises_counts():
    assert per_million(25, 4_601_984) == pytest.approx(5.4324, rel=1e-4)
    assert per_million(0, 5_465_097) == 0


def test_per_million_rejects_zero_denominator():
    with pytest.raises(ValueError):
        per_million(1, 0)


def test_cli_writes_counts_and_rates(tmp_path):
    import json
    from src.data.mediawiki_history import main

    dump = tmp_path / "month.tsv"
    dump.write_text(
        row("revision", "create", 100, "Philips", "Philips")
        + row("revision", "create", 999, "Philips", "Philips")
        + row("revision", "create", 5, "Other", "Other"),
        encoding="utf-8",
    )
    page_ids = tmp_path / "ids.json"
    page_ids.write_text(json.dumps({"Philips": 100}), encoding="utf-8")
    out = tmp_path / "out.json"
    assert main(["--dump", str(dump), "--terms", str(TERMS), "--page-ids", str(page_ids), "--out", str(out), "--month", "2018-08"]) == 0
    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["revision_create_denominator"] == 3
    assert result["article_title_matches"]["Philips|revision|create"] == 2
    assert result["article_page_id_matches"]["Philips|revision|create"] == 1
    assert result["article_page_id_matches"]["Philips|revision|create"] == 1
    assert result["discussion_title_matches_all_namespaces"]["Philips|revision|create"] == 2


def test_cli_requires_all_inputs():
    from src.data.mediawiki_history import main
    with pytest.raises(SystemExit):
        main(["--dump", "x.tsv"])


def test_resolve_page_ids_follows_redirects_and_omits_missing_titles():
    from src.data.mediawiki_history import resolve_page_ids

    def fake_fetch(params):
        return {"query": {
            "redirects": [{"from": "ASML Holding", "to": "ASML"}],
            "pages": [{"title": "ASML", "pageid": 42}, {"title": "Philips", "pageid": 7},
                      {"title": "Nowhere", "missing": True}],
        }}

    keywords = {"ASML Holding": "ASML_Holding", "Philips": "Philips", "Gone": "Nowhere"}
    assert resolve_page_ids(keywords, fetch=fake_fetch) == {"ASML Holding": 42, "Philips": 7}


def test_resolve_page_ids_batches_titles():
    from src.data.mediawiki_history import resolve_page_ids

    calls = []

    def fake_fetch(params):
        calls.append(params["titles"].split("|"))
        return {"query": {"pages": []}}

    keywords = {f"k{i}": f"T{i}" for i in range(120)}
    resolve_page_ids(keywords, fetch=fake_fetch, batch=50)
    assert [len(c) for c in calls] == [50, 50, 20]


FIXTURE = Path(__file__).resolve().parent / "fixtures" / "mediawiki_history_2018_08_sample.tsv"


def test_real_dump_rows_fixture_counts():
    """Counts on real August 2018 rows (user and comment fields blanked)."""
    from src.data.mediawiki_history import count_keywords, keyword_variants, revision_creates

    variants = keyword_variants(TERMS)
    page_ids = {23550: "Philips", 147968: "Respironics"}
    with FIXTURE.open(encoding="utf-8") as fh:
        by_title, by_page_id = count_keywords(fh, variants, page_ids)
    assert by_title[("Philips", "revision", "create")] == 5
    assert by_page_id[("Philips", "revision", "create")] == 4
    assert by_page_id[("Respironics", "revision", "create")] == 2
    with FIXTURE.open(encoding="utf-8") as fh:
        assert revision_creates(fh) == 23  # article namespace; three talk-page creates excluded
    with FIXTURE.open(encoding="utf-8") as fh:
        assert revision_creates(fh, namespace=None) == 26


def test_count_keywords_restricts_to_namespace():
    from src.data.mediawiki_history import count_keywords
    lines = [
        row("revision", "create", 100, "Philips", "Philips", namespace=0),
        row("revision", "create", 100, "Talk:Philips", "Talk:Philips", namespace=1),
    ]
    variants = {"Philips": "Philips"}
    article, _ = count_keywords(lines, variants, {100: "Philips"}, namespace=0)
    everything, _ = count_keywords(lines, variants, {100: "Philips"})
    assert article[("Philips", "revision", "create")] == 1
    assert everything[("Philips", "revision", "create")] == 1


def test_selection_prefers_the_active_non_redirect_page():
    from src.data.mediawiki_history import monthly_candidates, select_article_pages

    def page_row(page_id, title, redirect, created):
        fields = row("revision", "create", page_id, title, title).rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = redirect
        fields[37] = created
        return "\t".join(fields) + "\n"

    lines = [
        page_row(10, "NXP", "true", "2005-01-01 00:00:00.0"),                 # old redirect
        page_row(11, "NXP_Semiconductors", "false", "2010-01-01 00:00:00.0"),  # article
        page_row(11, "NXP_Semiconductors", "false", "2010-01-01 00:00:00.0"),
    ]
    titles = {"NXP": ("NXP Semiconductors", "NXP"), "NXP_Semiconductors": ("NXP Semiconductors", "NXP_Semiconductors")}
    assert select_article_pages(monthly_candidates(lines, titles)) == {("NXP Semiconductors", "NXP_Semiconductors"): [11]}


def test_count_selected_counts_only_the_chosen_page():
    from src.data.mediawiki_history import count_selected
    lines = [
        row("revision", "create", 11, "NXP_Semiconductors", "NXP_Semiconductors"),
        row("revision", "create", 99, "NXP_Semiconductors", "NXP_Semiconductors"),
    ]
    counts = count_selected(lines, {("NXP Semiconductors", "NXP_Semiconductors"): [11]})
    assert counts[("NXP Semiconductors", "revision", "create")] == 1


def test_each_title_of_a_keyword_keeps_its_own_article():
    from src.data.mediawiki_history import count_selected, monthly_candidates, select_article_pages

    def padded(line):
        fields = line.rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = "false"
        fields[37] = "2003-07-05 00:00:00.0"
        return "\t".join(fields) + "\n"

    lines = [
        row("revision", "create", 261803, "Ventilator", "Ventilator"),
        row("revision", "create", 261803, "Ventilator", "Ventilator"),
        row("revision", "create", 279711, "Mechanical_ventilation", "Mechanical_ventilation"),
    ]
    lines = [padded(line) for line in lines]
    titles = {"Ventilator": ("Ventilator", "Ventilator"),
              "Mechanical_ventilation": ("Ventilator", "Mechanical_ventilation")}
    selected = select_article_pages(monthly_candidates(lines, titles))
    assert selected == {("Ventilator", "Ventilator"): [261803], ("Ventilator", "Mechanical_ventilation"): [279711]}
    counts = count_selected(lines, selected)
    assert counts[("Ventilator", "revision", "create")] == 3


def test_deleted_pages_are_not_selected():
    from src.data.mediawiki_history import count_selected, monthly_candidates, select_article_pages

    def padded(line, deleted):
        fields = line.rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = "false"
        fields[36] = "true" if deleted else "false"
        fields[37] = "2018-08-04 20:07:28.0"
        return "\t".join(fields) + "\n"

    lines = [
        padded(row("revision", "create", 77777, "Philips_Respironics", "Philips_Respironics"), deleted=True),
        padded(row("revision", "create", 147968, "Respironics", "Respironics"), deleted=False),
    ]
    titles = {"Respironics": ("Respironics", "Respironics"),
              "Philips_Respironics": ("Respironics", "Philips_Respironics")}
    selected = select_article_pages(monthly_candidates(lines, titles), "2018-08")
    assert selected == {("Respironics", "Respironics"): [147968]}
    assert count_selected(lines, selected)[("Respironics", "revision", "create")] == 1


def test_cli_headline_uses_selected_pages(tmp_path):
    import json
    from src.data.mediawiki_history import main

    def padded(line, deleted=False):
        fields = line.rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = "false"
        fields[36] = "true" if deleted else "false"
        fields[37] = "2018-08-04 20:07:28.0"
        return "\t".join(fields) + "\n"

    dump = tmp_path / "2018-08.enwiki.tsv"
    dump.write_text(
        padded(row("revision", "create", 100, "Philips", "Philips"))
        + padded(row("revision", "create", 101, "Philips", "Philips"), deleted=True)
        + padded(row("revision", "create", 102, "Philips", "Philips"))
        + padded(row("revision", "create", 5, "Other", "Other")),
        encoding="utf-8",
    )
    page_ids = tmp_path / "ids.json"
    page_ids.write_text(json.dumps({"Philips": 100}), encoding="utf-8")
    out = tmp_path / "out.json"
    assert main(["--dump", str(dump), "--terms", str(TERMS), "--page-ids", str(page_ids), "--out", str(out)]) == 0
    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["month"] == "2018-08"
    assert result["selected_pages"] == {"Philips|Philips": [100, 102]}
    assert result["article_selected_matches"]["Philips|revision|create"] == 2
    assert result["article_selected_revision_create_per_million"]["Philips"] == pytest.approx(2e6 / 4)


def test_month_is_read_from_the_dump_name():
    from src.data.mediawiki_history import month_from_name
    assert month_from_name("/data/2024-08.enwiki.tsv.bz2") == "2024-08"
    with pytest.raises(ValueError):
        month_from_name("dump.tsv")


def test_exempt_deleted_pages_are_still_selected():
    from src.data.mediawiki_history import DELETED_EXEMPT_PAGES, monthly_candidates, select_article_pages

    def padded(line, deleted):
        fields = line.rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = "false"
        fields[36] = "true" if deleted else "false"
        fields[37] = "2018-08-04 20:07:28.0"
        return "\t".join(fields) + "\n"

    assert 58070624 in DELETED_EXEMPT_PAGES and 58267156 in DELETED_EXEMPT_PAGES
    lines = [padded(row("revision", "create", 58070624, "Philips_Respironics", "Philips_Respironics"), deleted=True)]
    titles = {"Philips_Respironics": ("Respironics", "Philips_Respironics")}
    assert select_article_pages(monthly_candidates(lines, titles), "2018-08") == {("Respironics", "Philips_Respironics"): [58070624]}
    other = [padded(row("revision", "create", 999, "Other", "Other"), deleted=True)]
    assert select_article_pages(monthly_candidates(other, {"Other": ("Other", "Other")}), "2018-08") == {}


def test_cli_resolve_subcommand_writes_page_ids(tmp_path, monkeypatch):
    import json
    import src.data.mediawiki_history as mh

    monkeypatch.setattr(mh, "resolve_page_ids", lambda keywords: {"Philips": 7})
    out = tmp_path / "ids.json"
    assert mh.cli(["resolve", "--terms", str(TERMS), "--out", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8")) == {"Philips": 7}


def test_cli_without_resolve_still_counts(tmp_path):
    import json
    import src.data.mediawiki_history as mh

    dump = tmp_path / "2018-08.tsv"
    dump.write_text(row("revision", "create", 100, "Philips", "Philips"), encoding="utf-8")
    page_ids = tmp_path / "ids.json"
    page_ids.write_text(json.dumps({"Philips": 100}), encoding="utf-8")
    out = tmp_path / "out.json"
    assert mh.cli(["--dump", str(dump), "--terms", str(TERMS), "--page-ids", str(page_ids), "--out", str(out), "--month", "2018-08"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["revision_create_denominator"] == 1


def test_resolve_writes_both_key_spellings(tmp_path, monkeypatch):
    import json
    import src.data.mediawiki_history as mh

    monkeypatch.setattr(mh, "resolve_page_ids", lambda keywords: {"Health technology": 3255966})
    out = tmp_path / "ids.json"
    assert mh.resolve_main(["--terms", str(TERMS), "--out", str(out)]) == 0
    written = json.loads(out.read_text(encoding="utf-8"))
    assert written["Health technology"] == 3255966
    assert written["Health_technology"] == 3255966


def test_selection_switches_change_only_their_rule():
    from src.data.mediawiki_history import monthly_candidates, select_article_pages

    def padded(line, deleted=False, created="2018-08-04 20:07:28.0"):
        fields = line.rstrip("\n").split("\t")
        fields += [""] * (40 - len(fields))
        fields[35] = "false"
        fields[36] = "true" if deleted else "false"
        fields[37] = created
        return "\t".join(fields) + "\n"

    lines = [
        padded(row("revision", "create", 1, "Philips", "Philips"), deleted=True),
        padded(row("revision", "create", 2, "Philips", "Philips"), created="2018-08-02 00:00:00.0"),
        padded(row("revision", "create", 3, "Philips", "Philips"), created="2010-01-01 00:00:00.0"),
    ]
    titles = {"Philips": ("Philips", "Philips")}
    candidates = monthly_candidates(lines, titles)
    key = ("Philips", "Philips")
    # Page 1 is deleted, page 2 is this month's article, page 3 is an older page with the title.
    assert select_article_pages(candidates, "2018-08")[key] == [2]
    assert select_article_pages(candidates, "2018-08", skip_deleted=False)[key] == [1, 2]
    assert select_article_pages(candidates, "2018-08", same_month_recreations=False)[key] == [2]
