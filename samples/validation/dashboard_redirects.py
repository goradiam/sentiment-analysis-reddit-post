"""Which redirects the dashboard adds to each topic, and their views.

    python -m samples.validation.dashboard_redirects --history   # was each redirect ever an article?
    python -m samples.validation.dashboard_redirects --fetch     # views including bots, for the monthly table

A view through an old or alternative name counts for the topic, unless
- the name leads to one section of the article, or
- the name was an article of its own for a week or more since January 2018, so that some of its
  views were for a different page.

Months in which a name led to a different article are left out; `redirect_targets.py` finds them.

Names with fewer than 500 views since 2018 are added without the second check. Together they are
under 0.4% of any topic's views.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import time

from samples.validation import subject
from samples.validation.pageview_comparison import USER_AGENT
from samples.validation.redirect_views import LISTS, PAUSE, VIEWS, ask, by_month, extra_titles
from src.data.wiki_pageviews import ArticleMissing, fetch_monthly

HISTORY, ALL_AGENTS = subject.FOLDER / "redirect_history.json", subject.FOLDER / "redirect_views_all_agents.json"
MIN_VIEWS, MAX_ARTICLE_DAYS = 500, 7
SINCE = subject.SETTINGS["first"] + "-01T00:00:00Z"
TABLE_MONTHS = tuple(subject.SETTINGS["table_months"])
REDIRECT = re.compile(r"^\s*#\s*redirect", re.IGNORECASE)


def article_days(revisions: list[dict], now: str) -> float:
    """Days since 2018 on which the page was not a redirect. Takes the newest revision first."""
    def day(stamp: str) -> datetime.datetime:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    total, end = 0.0, now
    for revision in revisions:
        start = max(revision["timestamp"], SINCE)
        if not REDIRECT.match(revision["content"]):
            total += (day(end) - day(start)).total_seconds() / 86400
        if revision["timestamp"] <= SINCE:
            break
        end = revision["timestamp"]
    return round(total, 1)


def revisions_since_2018(title: str) -> list[dict]:
    """Every revision since 2018, and the one that was live when 2018 began."""
    base = {"action": "query", "format": "json", "formatversion": 2, "prop": "revisions", "titles": title,
            "rvprop": "timestamp|content", "rvslots": "main", "rvlimit": 50}
    found: list[dict] = []
    more: dict = {}
    while True:
        data = ask(base | more)
        for r in data["query"]["pages"][0].get("revisions", []):
            # A hidden revision has no text. It is treated as an article, which leaves the title out.
            found.append({"timestamp": r["timestamp"], "content": r["slots"]["main"].get("content", "")})
        if "continue" not in data or found[-1]["timestamp"] <= SINCE:
            return found
        more = data["continue"]
        time.sleep(PAUSE)


def _load(path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _save(path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")


def same_topic(lists: dict) -> dict[str, list[str]]:
    return {topic: [t for t, section in group.items() if not section] for topic, group in extra_titles(lists).items()}


def counted(lists: dict, views: dict, history: dict) -> dict[str, list[str]]:
    """Per topic, the redirects whose views are added."""
    def keep(title: str) -> bool:
        if sum(views[title].values()) < MIN_VIEWS:
            return True
        return history[title]["article_days"] < MAX_ARTICLE_DAYS
    return {topic: [t for t in group if keep(t)] for topic, group in same_topic(lists).items()}


def saved_counted() -> dict[str, list[str]]:
    return counted(_load(LISTS), _load(VIEWS), _load(HISTORY))


def redirect_views(all_agents: bool = False) -> dict[str, dict[str, int]]:
    """Views to add per topic and month, with bots for the monthly table and without them for the trends."""
    from samples.validation.redirect_targets import misdirected, was_away  # it imports this module
    views, away = _load(ALL_AGENTS if all_agents else VIEWS), misdirected()
    missing = [name for names in saved_counted().values() for name in names if name not in views]
    if missing:  # otherwise a half-finished fetch would count them as zero views
        raise SystemExit(f"{len(missing)} redirects have no saved views yet; run dashboard_redirects --fetch")
    return {topic: by_month(names, {name: {month: v for month, v in views.get(name, {}).items()
                                           if not was_away(month, away.get(topic, {}).get(name, []))} for name in names})
            for topic, names in saved_counted().items()}


def check_history() -> None:
    history, views = _load(HISTORY), _load(VIEWS)
    wanted = [t for g in same_topic(_load(LISTS)).values() for t in g if sum(views[t].values()) >= MIN_VIEWS]
    for title in wanted:
        if title in history:
            continue
        time.sleep(PAUSE)
        revisions = revisions_since_2018(title)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        history[title] = {"article_days": article_days(revisions, now), "oldest_seen": revisions[-1]["timestamp"][:10]}
        _save(HISTORY, history)
        print(len(history), "of", len(wanted), title, history[title], flush=True)


def fetch() -> None:
    saved = _load(ALL_AGENTS)
    wanted = [t for g in saved_counted().values() for t in g]
    for title in wanted:
        if title in saved:
            continue
        time.sleep(PAUSE)
        try:
            found = fetch_monthly(title, TABLE_MONTHS[0], TABLE_MONTHS[-1], USER_AGENT, agent="all-agents")
        except ArticleMissing:
            found = {}
        saved[title] = {month: found[month] for month in TABLE_MONTHS if month in found}
        _save(ALL_AGENTS, saved)
        print(len(saved), "of", len(wanted), title, flush=True)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args(argv)
    if args.history:
        check_history()
    if args.fetch:
        fetch()


if __name__ == "__main__":
    main()
