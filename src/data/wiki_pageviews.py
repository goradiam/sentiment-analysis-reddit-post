"""Monthly pageview client for the Wikimedia REST API, with the rate-limit rules built in.

See docs/WIKIPEDIA_DATA.md, section 3, for the endpoint and rate-limit notes.

Rules this module follows (from the Wikimedia rate-limit policy and project experience):
- The monthly endpoint takes YYYYMMDDHH timestamps. The end timestamp is inclusive and must
  fall in the last month being requested. Using the first day of the last month returns one
  day's views, which made March 2026 look like a large drop.
- Requests are made one at a time. A 429 response is retried after the Retry-After delay.
- Clients should send a User-Agent with contact details. The caller supplies it, and it is not
  defaulted, so no personal or project details are sent without a decision.
"""
from __future__ import annotations
import calendar
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable

BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia"
DEFAULT_RETRY_AFTER = 60
MAX_ATTEMPTS = 6


class PageviewError(RuntimeError):
    """Raised when the API cannot return data after the allowed attempts."""


class ArticleMissing(PageviewError):
    """Raised for a 404: the title did not exist under that name in the requested range."""


def month_bounds(first: str, last: str) -> tuple[str, str]:
    """Turn YYYY-MM bounds into the start and inclusive end timestamps the API expects."""
    year, month = (int(x) for x in first.split("-"))
    start = f"{year:04d}{month:02d}0100"
    last_year, last_month = (int(x) for x in last.split("-"))
    last_day = calendar.monthrange(last_year, last_month)[1]
    end = f"{last_year:04d}{last_month:02d}{last_day:02d}00"
    return start, end


def build_url(title: str, start: str, end: str, access: str = "all-access",
              agent: str = "all-agents") -> str:
    """Build a monthly per-article URL. Validates that the end timestamp is a month's last day."""
    if len(start) != 10 or len(end) != 10 or not (start.isdigit() and end.isdigit()):
        raise ValueError("monthly timestamps must be YYYYMMDDHH")
    if end[6:8] == "01":
        raise ValueError(f"end {end} is the first day of its month; use the last day")
    encoded = urllib.parse.quote(title.replace(" ", "_"), safe="")
    return f"{BASE}/{access}/{agent}/{encoded}/monthly/{start}/{end}"


def _retry_after(headers) -> int:
    value = headers.get("Retry-After") if headers is not None else None
    try:
        return max(1, int(value))
    except (TypeError, ValueError):
        return DEFAULT_RETRY_AFTER


def fetch_monthly(title: str, first: str, last: str, user_agent: str, *,
                  opener: Callable = urllib.request.urlopen,
                  sleep: Callable[[float], None] = time.sleep,
                  access: str = "all-access", agent: str = "all-agents") -> dict[str, int]:
    """Return {YYYY-MM: views} for the months from `first` to `last`, inclusive.

    `user_agent` is required and should include contact details.
    Raises ArticleMissing for a 404 and PageviewError after repeated 429 responses.
    """
    if not user_agent:
        raise ValueError("a User-Agent with contact details is required")
    start, end = month_bounds(first, last)
    url = build_url(title, start, end, access=access, agent=agent)
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    for _ in range(MAX_ATTEMPTS):
        try:
            with opener(request, timeout=60) as response:
                payload = json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise ArticleMissing(f"{title}: no article in {first}..{last}") from error
            if error.code != 429:
                raise PageviewError(f"{title}: HTTP {error.code}") from error
            sleep(_retry_after(error.headers))
            continue
        return {f"{item['timestamp'][:4]}-{item['timestamp'][4:6]}": item["views"]
                for item in payload["items"]}
    raise PageviewError(f"{title}: still rate-limited after {MAX_ATTEMPTS} attempts")
