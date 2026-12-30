"""Write data/static/wikipedia_attention.csv, the Wikipedia table the dashboard reads.

    python -m samples.validation.build_attention

Combines the committed results for the two sampling months and the scored blind month. Those stay as
recorded in `views`. Views through other names for the article go in their own column, `redirect_views`,
and `misdirected_views` holds the part of `views` that came through a main title while it led to a different
article. The dashboard shows views + redirect_views - misdirected_views.
"""
from __future__ import annotations

import csv
import json

from samples.validation import subject
from samples.validation.blind_test import BLIND_MONTH, sampling_month
from samples.validation.pageview_comparison import HERE, MONTHS

COLUMNS = ["keyword", "group", "month", "views", "edits", "redirect_views", "misdirected_views"]
OUTPUT = subject.DATA / "wikipedia_attention.csv"


def topic_groups() -> dict[str, str]:
    return subject.groups()


def misdirected_views() -> dict[tuple[str, str], int]:
    """Views including bots per topic and month that a main title sent to a different article."""
    from samples.validation.pageview_trends import RAW, titles  # it imports this module
    from samples.validation.redirect_targets import misdirected, was_away
    data = json.loads(RAW.read_text(encoding="utf-8"))["all-agents"]["titles"]
    found: dict[tuple[str, str], int] = {}
    for topic, names in misdirected().items():
        for name in set(names) & set(titles()[topic]):
            for month, views in data[name].items():
                if was_away(month, names[name]):
                    found[topic, month] = found.get((topic, month), 0) + views
    return found


def study_months() -> dict[str, dict]:
    """The Philips study: the two sampling months and the scored blind month, as recorded."""
    months = {month: sampling_month(month) for month in MONTHS}
    result = json.loads((HERE / "blind_result_2026_08.json").read_text(encoding="utf-8"))
    months[BLIND_MONTH] = result["values"]
    return months


def chosen_months() -> dict[str, dict]:
    """Another subject: views from the saved fetch, edits from `edits_YYYY_MM.json` (the history command's output)."""
    from samples.validation.pageview_trends import RAW, check_blind, titles  # it imports this module
    saved = json.loads(RAW.read_text(encoding="utf-8"))["all-agents"]["titles"]
    months = {}
    for month in subject.SETTINGS["table_months"]:
        check_blind(month)
        path = subject.FOLDER / f"edits_{month.replace('-', '_')}.json"
        if not path.exists():
            raise SystemExit(f"{path.name} is missing; make it with python -m src.data.mediawiki_history")
        edits = json.loads(path.read_text(encoding="utf-8"))["article_selected_matches"]
        months[month] = {topic: {"views": sum(saved.get(name, {}).get(month, 0) for name in names),
                                 "edits": edits.get(f"{topic}|revision|create", 0)}
                         for topic, names in titles().items()}
    return months


def rows() -> list[dict]:
    from samples.validation.dashboard_redirects import redirect_views  # it imports this module
    groups, extra, wrong = topic_groups(), redirect_views(all_agents=True), misdirected_views()
    months = chosen_months() if subject.CHOSEN else study_months()
    return [{"keyword": keyword, "group": groups[keyword], "month": month, "views": value["views"], "edits": value["edits"],
             "redirect_views": extra[keyword].get(month, 0), "misdirected_views": wrong.get((keyword, month), 0)}
            for month, values in months.items() for keyword, value in values.items()]


def main() -> None:
    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows())


if __name__ == "__main__":
    main()
