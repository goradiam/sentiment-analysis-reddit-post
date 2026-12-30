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

The main titles that are redirects today are checked too. That was added after the first run.

A page history follows the page when it is moved, so it can describe another title. `LOGGED` gives the
names where that happened, dated from the move log and confirmed by the page IDs in
`redirect_page_ids.json`. The report lists every other name whose history and page ID disagree about the topic.

Views from before a name's first saved edit are reported separately. The page history cannot say
where they went: another page may have had the name before it was moved.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import time

from samples import subject
from samples.validation.dashboard_redirects import (
    HISTORY, MAX_ARTICLE_DAYS, SINCE, _load, _save, revisions_since_2018, saved_counted)
from samples.validation.pageview_comparison import HERE
from samples.validation.pageview_trends import RAW, titles
from samples.validation.redirect_views import (
    LISTS, MIN_GAIN, MIN_TREND_SHIFT, PAUSE, VIEWS, by_month, change, underscore)

END = "2026-12-01T00:00:00Z"
TARGETS = subject.file(HERE / "redirect_targets.json")
RESULT = subject.file(HERE / "redirect_targets_result.json")
# Move records for two Philips topics. They do not apply to another subject.
LOGGED = {} if subject.SUBJECT else {
    "ASML": [["2010-01-01T00:00:00Z", "ASML"], ["2018-05-24T00:00:00Z", "ASML_(disambiguation)"], ["2026-03-28T00:00:00Z", "ASML"]],
    "CPAP": [["2010-01-01T00:00:00Z", "CPAP_(disambiguation)"], ["2020-03-29T00:00:00Z", "Continuous_positive_airway_pressure"]],
}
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
    """Per topic, every title that is, was or leads to one of its articles.

    A title that was a separate article for a week or more since 2018 is not one of them, even if it
    leads to the topic now: names that pointed to it then led to that other article."""
    former = {name for name, seen in _load(HISTORY).items() if seen["article_days"] >= MAX_ARTICLE_DAYS}
    result = {}
    for topic, names in titles().items():
        articles = {lists["current_title"].get(name, name) for name in names}
        result[topic] = set(names) | articles | {t for a in articles for t in lists["to_section"].get(a, {})} - former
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


def wanted_names(lists: dict) -> list[str]:
    """The added names that were checked, and the main titles that are redirects today."""
    mains = [n for group in titles().values() for n in group if lists["current_title"].get(n, n) != n]
    return list(dict.fromkeys([*_load(HISTORY), *mains]))


def disagreements(history: dict, ids: dict, pages: dict, own: dict[str, set[str]]) -> list[dict]:
    """Names that led to a topic in some month by page history but not by page ID, or the reverse."""
    result = []
    for month, found in ids.items():
        for name, stretches in history.items():
            known = {p: v for p, v in found[name].items() if p != "null"}
            at = [page for start, page in stretches if start[:7] < month]
            if not known or not at or any(start[:7] == month for start, _ in stretches):
                continue
            by_id, by_history = pages[max(known, key=known.get)], (at[-1] or name).partition("#")[0]
            if any(name in group and (by_id in group) != (by_history in group) for group in own.values()):
                result.append({"name": name, "month": month, "history": by_history, "page_id": by_id})
    return result


def time_away(history: list[list], own: set[str], end: str) -> list[dict]:
    """The stretches elsewhere, or none if they add up to less than a week."""
    found = elsewhere(history, own, end)
    return found if sum(stretch["days"] for stretch in found) >= MAX_ARTICLE_DAYS else []


def was_away(month: str, stretches: list[dict]) -> bool:
    """Whether a name led elsewhere in a month, even for one day."""
    return any(s["start"][:7] <= month <= s["end"][:7] for s in stretches)


def misdirected() -> dict[str, dict[str, list[dict]]]:
    """Per topic, the names that led elsewhere and when. The dashboard leaves those months out."""
    history, own = _load(TARGETS) | LOGGED, same_topic_names(_load(LISTS))
    result: dict[str, dict[str, list[dict]]] = {}
    for topic, added in saved_counted().items():
        for name in titles()[topic] + added:
            away = time_away(history[name], own[topic], END) if name in history else []
            if away:
                result.setdefault(topic, {})[name] = away
    return result


def fetch() -> None:
    saved = _load(TARGETS)
    wanted = wanted_names(_load(LISTS))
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
    views = views | raw["titles"]
    for topic, added in saved_counted().items():
        names = list(dict.fromkeys(titles()[topic] + added))
        cleaned = dict(views)
        for name in names:
            if name not in history:
                continue  # an article today, or under 500 views in all
            first = history[name][0][0][:7]
            before = sum(v for month, v in views[name].items() if month < first)
            if before and name in added:  # a main title was the article itself before it moved
                early.append({"topic": topic, "name": name, "first_edit": history[name][0][0][:10], "views_before": before})
            away = time_away(history[name], own[topic], end)
            if not away:
                continue
            kept = {month: v for month, v in views[name].items() if not was_away(month, away)}
            cleaned[name] = kept
            moved.append({"topic": topic, "name": name, "elsewhere": away, "views": sum(views[name].values()),
                          "views_elsewhere": sum(views[name].values()) - sum(kept.values())})
        if cleaned == views:
            continue
        now, clean = by_month(names, views), by_month(names, cleaned)
        loss = 1 - sum(clean.values()) / sum(now.values())
        old, new = change(now, raw["total"]), change(clean, raw["total"])
        shift = abs(new - old) if new is not None else None  # no figure left counts as affected
        topics.append({"topic": topic, "views_removed": round(loss, 4), "change_now": round(old, 4),
                       "change_cleaned": None if new is None else round(new, 4),
                       "affected": loss >= MIN_GAIN or shift is None or shift >= MIN_TREND_SHIFT})
    return {"led_elsewhere": sorted(moved, key=lambda r: -r["views_elsewhere"]), "topics": topics,
            "before_first_edit": sorted(early, key=lambda r: -r["views_before"])}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fetch", action="store_true")
    if parser.parse_args(argv).fetch:
        fetch()
        return
    history = _load(TARGETS)
    missing = set(wanted_names(_load(LISTS))) - set(history)
    if missing:
        raise SystemExit(f"{len(missing)} names have no saved history yet; run --fetch")
    result = report(_load(LISTS), _load(VIEWS), _load(RAW)["user"], history | LOGGED, END)
    result["history_and_page_id_disagree"] = disagreements(
        history, _load(subject.file(HERE / "redirect_page_ids.json")), _load(subject.file(HERE / "redirect_pages.json")),
        same_topic_names(_load(LISTS)))
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
