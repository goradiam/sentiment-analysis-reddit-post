from samples.validation import dashboard_redirects as dr

NOW = "2026-12-28T00:00:00Z"


def _rev(stamp, text):
    return {"timestamp": f"{stamp}T00:00:00Z", "content": text}


def test_a_page_that_was_always_a_redirect_has_no_article_days():
    assert dr.article_days([_rev("2020-01-01", "#REDIRECT [[A]]"), _rev("2010-01-01", "#redirect [[B]]")], NOW) == 0


def test_article_time_before_2018_is_ignored():
    pages = [_rev("2018-01-11", "#REDIRECT [[A]]"), _rev("2015-01-01", "An article"), _rev("2014-01-01", "Older text")]
    assert dr.article_days(pages, NOW) == 10


def test_a_current_article_counts_up_to_today():
    assert dr.article_days([_rev("2026-12-18", "Text"), _rev("2016-01-01", "#REDIRECT [[A]]")], NOW) == 10


def test_former_articles_and_section_redirects_are_left_out(monkeypatch):
    monkeypatch.setattr(dr, "extra_titles", lambda lists: {"T": {"Alias": False, "Once_article": False, "Part": True,
                                                                "Blanked_once": False, "Tiny": False}})
    big = {"2018-01": 1000}
    views = {"Alias": big, "Once_article": big, "Part": big, "Blanked_once": big, "Tiny": {"2018-01": 3}}
    history = {"Alias": {"article_days": 0}, "Once_article": {"article_days": 7}, "Blanked_once": {"article_days": 0.2}}
    assert dr.counted({}, views, history) == {"T": ["Alias", "Blanked_once", "Tiny"]}
