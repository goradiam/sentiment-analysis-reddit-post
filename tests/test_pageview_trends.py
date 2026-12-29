import io
import json
from email.message import Message
from urllib.error import HTTPError

import pandas as pd
import pytest

from samples.validation import pageview_trends as trends


def test_a_range_that_reaches_the_blind_month_is_refused():
    trends.check_blind("2027-02")
    for last in ("2027-03", "2027-08"):
        with pytest.raises(SystemExit):
            trends.check_blind(last)


def test_months_cross_year_ends():
    assert trends.months("2018-11", "2019-02") == ["2018-11", "2018-12", "2019-01", "2019-02"]
    assert len(trends.months()) == 107


def test_missing_months_are_left_out_and_titles_are_summed(monkeypatch):
    monkeypatch.setattr(trends, "titles", lambda: {"Philips": ["New", "Old"]})
    monkeypatch.setattr(trends, "months", lambda: ["2018-01", "2018-02", "2018-03"])
    raw = {"user": {"total": {"2018-01": 1_000_000, "2018-02": 2_000_000, "2018-03": 1},
                          "titles": {"New": {"2018-02": 5}, "Old": {"2018-01": 4, "2018-02": 3}}}}
    found = [(r["month"], r["views"], r["per_million"]) for r in trends.rows(raw)]
    assert found == [("2018-01", 4, 4.0), ("2018-02", 8, 4.0)]


def test_redirect_views_are_added_only_where_the_article_has_data(monkeypatch):
    monkeypatch.setattr(trends, "titles", lambda: {"Philips": ["New"]})
    monkeypatch.setattr(trends, "months", lambda: ["2018-01", "2018-02"])
    raw = {"user": {"total": {"2018-01": 1_000_000, "2018-02": 1_000_000}, "titles": {"New": {"2018-02": 5}}}}
    found = trends.rows(raw, redirects={"Philips": {"2018-01": 9, "2018-02": 2}})
    assert [(r["month"], r["views"], r["per_million"]) for r in found] == [("2018-02", 7, 7.0)]


def test_totals_wait_when_rate_limited():
    headers, waits, calls = Message(), [], []
    headers["Retry-After"] = "12"

    def opener(request, timeout):
        calls.append(request)
        if len(calls) == 1:
            raise HTTPError(request.full_url, 429, "slow down", headers, None)
        return io.BytesIO(json.dumps({"items": [{"timestamp": "2018010100", "views": 9}]}).encode())

    assert trends.fetch_totals("user", opener, waits.append) == {"2018-01": 9}
    assert waits == [13]


def test_saved_table_matches_the_raw_data_and_the_august_results():
    saved = pd.read_csv(trends.OUTPUT)
    raw = json.loads(trends.RAW.read_text(encoding="utf-8"))
    assert saved.to_dict("records") == trends.saved_rows()
    plain = pd.DataFrame(trends.rows(raw))
    everything = pd.DataFrame(trends.rows(raw, "all-agents"))
    assert len(plain) == len(everything) and (plain["views"] <= everything["views"]).all()
    assert saved[saved["keyword"] == "Signify N.V."]["month"].min() == "2021-01"
    corrected = {"Signify N.V.", "ASML Holding"}  # a main title led elsewhere for part of the time
    both = saved.merge(plain, on=["keyword", "month"], how="outer")
    both = both[~both["keyword"].isin(corrected)]
    assert (both["views_x"] >= both["views_y"]).all()
    augusts = pd.read_csv("data/static/wikipedia_attention.csv").merge(everything, on=["keyword", "month"])
    assert len(augusts) == 93
    assert (augusts["views_x"] == augusts["views_y"]).all()


def test_misdirected_months_of_a_main_title_are_left_out(monkeypatch):
    from samples.validation import redirect_targets
    monkeypatch.setattr(redirect_targets, "misdirected", lambda: {"T": {"Old": [{"start": "2018-02-03", "end": "2018-03-01"}]}})
    raw = {"user": {"total": {}, "titles": {"Old": {"2018-01": 1, "2018-02": 2, "2018-03": 3, "2018-04": 4}, "New": {"2018-02": 5}}}}
    assert trends.without_misdirected(raw)["user"]["titles"] == {"Old": {"2018-01": 1, "2018-04": 4}, "New": {"2018-02": 5}}
