"""Did the names whose views we add always lead to the same topic?

    python -m samples.validation.redirect_targets --fetch   # read each name's page history, resuming
    python -m samples.validation.redirect_targets           # write the result

Rules set before the first run:
- A name led elsewhere if, for a week or more since January 2018, it pointed to a page that is not the
  topic's article, one of its titles, or another name for it.
- The figures are then recalculated without that name's views in every month it led elsewhere, even
  for one day.
- A topic is affected if its views change by 5% or more, or its 2018 to 2026 change moves by 5 points
  or more. These are the limits used when the redirects were first counted.

Views from before a name's first saved edit are reported separately. The page history cannot say
where they went: another page may have had the name before it was moved.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import time

from samples.validation.dashboard_redirects import (
    HISTORY, MAX_ARTICLE_DAYS, SINCE, _load, _save, revisions_since_2018, saved_counted)
from samples.validation.pageview_comparison import HERE
from samples.validation.pageview_trends import RAW, titles
from samples.validation.redirect_views import (
    LISTS, MIN_GAIN, MIN_TREND_SHIFT, PAUSE, VIEWS, by_month, change, underscore)

TARGETS, RESULT = HERE / "redirect_targets.json", HERE / "redirect_targets_result.json"
LINK = re.compile(r"#\s*redirect\s*:?\s*\[\[\s*:?([^\]|]+)", re.IGNORECASE)


def target(text: str) -> str | None:
    """The page a redirect points to, with its section, or None if the text is not a redirect.

    A redirect up for discussion has a notice above it, so the link may come later in the text."""
    found = LINK.search(text)
    if not found:
        return None
    page, mark, section = found.group(1).strip().partition("#")
    page = underscore(page.strip())
    return page[:1].upper() + page[1:] + mark + section.strip()


def spans(revisions: list[dict]) -> list[list]:
    """[date it began, target] for each change of target, oldest first. Takes the newest revision first."""
    result: list[list] = []
    for revision in reversed(revisions):
        found = target(revision["content"])
        if not result or result[-1][1] != found:
            result.append([revision["timestamp"], found])
    return result


def same_topic_names(lists: dict) -> dict[str, set[str]]:
    """Per topic, every title that is, was or leads to one of its articles."""
    result = {}
    for topic, names in titles().items():
        articles = {lists["current_title"].get(name, name) for name in names}
        result[topic] = set(names) | articles | {t for a in articles for t in lists["to_section"].get(a, {})}
    return result


def elsewhere(history: list[list], own: set[str], end: str) -> list[dict]:
    """The stretches since 2018 in which a name pointed to a page outside the topic."""
    def day(stamp: str) -> datetime.datetime:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    result = []
    for (start, page), (stop, _) in zip(history, history[1:] + [[end, None]]):
        start = max(start, SINCE)
        if stop <= start or page is None or page.partition("#")[0] in own:
            continue
        result.append({"target": page, "start": start[:10], "end": stop[:10],
                       "days": round((day(stop) - day(start)).total_seconds() / 86400, 1)})
    return result


def fetch() -> None:
    saved = _load(TARGETS)
    wanted = list(_load(HISTORY))
    for title in wanted:
        if title in saved:
            continue
        time.sleep(PAUSE)
        saved[title] = spans(revisions_since_2018(title))
        _save(TARGETS, saved)
        print(len(saved), "of", len(wanted), title, [s[1] for s in saved[title]], flush=True)


def report(lists: dict, views: dict, raw: dict, history: dict, end: str) -> dict:
    """Names that led elsewhere, views with no known target, and each affected topic's figures."""
    own, moved, early, topics = same_topic_names(lists), [], [], []
    for topic, names in saved_counted().items():
        cleaned = dict(views)
        for name in names:
            if name not in history:
                continue  # under 500 views in all, not checked
            first = history[name][0][0][:7]
            before = sum(v for month, v in views[name].items() if month < first)
            if before:
                early.append({"topic": topic, "name": name, "first_edit": history[name][0][0][:10], "views_before": before})
            away = elsewhere(history[name], own[topic], end)
            if sum(stretch["days"] for stretch in away) < MAX_ARTICLE_DAYS:
                continue
            kept = {month: v for month, v in views[name].items()
                    if not any(s["start"][:7] <= month <= s["end"][:7] for s in away)}
            cleaned[name] = kept
            moved.append({"topic": topic, "name": name, "elsewhere": away, "views": sum(views[name].values()),
                          "views_elsewhere": sum(views[name].values()) - sum(kept.values())})
        if cleaned == views:
            continue
        base = by_month(titles()[topic], raw["titles"])
        now, clean = ({m: base[m] + extra.get(m, 0) for m in base} for extra in (by_month(names, views), by_month(names, cleaned)))
        loss = 1 - sum(clean.values()) / sum(now.values())
        old, new = change(now, raw["total"]), change(clean, raw["total"])
        shift = abs(new - old) if old is not None and new is not None else 0
        topics.append({"topic": topic, "views_removed": round(loss, 4), "change_now": round(old, 4), "change_cleaned": round(new, 4),
                       "affected": loss >= MIN_GAIN or shift >= MIN_TREND_SHIFT})
    return {"led_elsewhere": sorted(moved, key=lambda r: -r["views_elsewhere"]), "topics": topics,
            "before_first_edit": sorted(early, key=lambda r: -r["views_before"])}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fetch", action="store_true")
    if parser.parse_args(argv).fetch:
        fetch()
        return
    history = _load(TARGETS)
    missing = set(_load(HISTORY)) - set(history)
    if missing:
        raise SystemExit(f"{len(missing)} names have no saved history yet; run --fetch")
    result = report(_load(LISTS), _load(VIEWS), _load(RAW)["user"], history, "2026-12-01T00:00:00Z")
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
