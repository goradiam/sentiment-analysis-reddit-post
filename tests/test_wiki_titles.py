import gzip

from src.data.wiki_titles import iter_rows, resolve_redirects, unescape_sql

PAGE_SQL = """INSERT INTO `page` VALUES
(1,0,'ASML_Holding',0,1,0,0.5,'20240101',NULL,100,10,'wikitext',NULL),
(2,0,'ASML',0,1,0,0.5,'20240101',NULL,100,10,'wikitext',NULL),
(3,0,'Test_it\\'s',0,1,0,0.5,'20240101',NULL,100,10,'wikitext',NULL),
(4,1,'Talk_page',0,1,0,0.5,'20240101',NULL,100,10,'wikitext',NULL);
"""
REDIRECT_SQL = """INSERT INTO `redirect` VALUES
(1,0,'ASML','',''),
(3,0,'Tests','',''),
(4,0,'Other','','');
"""


def write_fixture(tmp_path):
    page = tmp_path / "page.sql"
    page.write_text(PAGE_SQL, encoding="utf-8")
    redirect = tmp_path / "redirect.sql.gz"
    with gzip.open(redirect, "wt", encoding="utf-8") as fh:
        fh.write(REDIRECT_SQL)
    return page, redirect


def test_unescape_handles_quotes_and_backslashes():
    assert unescape_sql("Test_it\\'s") == "Test_it's"
    assert unescape_sql("a\\\\b") == "a\\b"


def test_iter_rows_reads_rows_on_every_line():
    rows = list(iter_rows(["INSERT INTO `x` VALUES", "(5,0,'Philips',1),", "(6,0,'CD-i',0)"]))
    assert rows == [(5, 0, "Philips"), (6, 0, "CD-i")]


def test_resolve_follows_redirect_and_reports_missing(tmp_path):
    page, redirect = write_fixture(tmp_path)
    resolved = resolve_redirects(["ASML_Holding", "Test_it's", "Not_a_page", "ASML"], page, redirect)
    assert resolved == {"ASML_Holding": "ASML", "Test_it's": "Tests", "ASML": None}
    assert "Not_a_page" not in resolved


def test_namespace_filter_ignores_talk_pages(tmp_path):
    page, redirect = write_fixture(tmp_path)
    assert resolve_redirects(["Talk_page"], page, redirect) == {}


def test_spaces_are_normalised_to_underscores(tmp_path):
    page, redirect = write_fixture(tmp_path)
    assert resolve_redirects(["ASML Holding"], page, redirect) == {"ASML_Holding": "ASML"}
