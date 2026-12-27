import io
import json
import urllib.error

import pytest

from src.data.wiki_pageviews import (
    ArticleMissing, PageviewError, build_url, fetch_monthly, month_bounds,
)

UA = "test-client/1.0 (contact: example)"


def test_month_bounds_end_is_last_day_of_last_month():
    assert month_bounds("2018-08", "2026-03") == ("2018080100", "2026033100")
    assert month_bounds("2024-02", "2024-02") == ("2024020100", "2024022900")


def test_build_url_rejects_first_day_end():
    with pytest.raises(ValueError, match="first day"):
        build_url("Philips", "2026030100", "2026030100")


def test_build_url_encodes_titles_and_keeps_underscores():
    url = build_url("Philips (family)", "2026030100", "2026033100")
    assert url.endswith("/Philips_%28family%29/monthly/2026030100/2026033100")


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def payload(*months):
    items = [{"timestamp": f"{m}0100", "views": v} for m, v in months]
    return json.dumps({"items": items}).encode()


def test_fetch_monthly_parses_months_in_order():
    seen = {}

    def opener(request, timeout):
        seen["url"] = request.full_url
        seen["ua"] = request.get_header("User-agent")
        return FakeResponse(payload(("201808", 118269), ("202603", 50265)))

    result = fetch_monthly("Philips", "2018-08", "2026-03", UA, opener=opener)
    assert result == {"2018-08": 118269, "2026-03": 50265}
    assert seen["url"].endswith("/Philips/monthly/2018080100/2026033100")
    assert seen["ua"] == UA


def test_fetch_monthly_waits_for_retry_after_then_succeeds():
    calls = []
    waits = []

    def opener(request, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.HTTPError(request.full_url, 429, "Too Many", {"Retry-After": "41"}, None)
        return FakeResponse(payload(("202408", 4146)))

    result = fetch_monthly("Signify_N.V.", "2024-08", "2024-08", UA, opener=opener, sleep=waits.append)
    assert result == {"2024-08": 4146}
    assert waits == [41]


def test_fetch_monthly_gives_up_after_repeated_429():
    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 429, "Too Many", {"Retry-After": "1"}, None)

    with pytest.raises(PageviewError, match="still rate-limited"):
        fetch_monthly("ASML", "2024-08", "2024-08", UA, opener=opener, sleep=lambda s: None)


def test_fetch_monthly_reports_missing_article():
    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)

    with pytest.raises(ArticleMissing):
        fetch_monthly("Signify", "2018-08", "2018-08", UA, opener=opener)


def test_fetch_monthly_requires_user_agent():
    with pytest.raises(ValueError, match="User-Agent"):
        fetch_monthly("Philips", "2018-08", "2018-08", "", opener=lambda r, timeout: None)
