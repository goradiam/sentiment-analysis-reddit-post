"""Reuse trial: run the pipeline on five renewable-energy topics, without changing the pipeline.

    python -m samples.reuse_trial.run

Every line in `point_at_trial` is a place where the pipeline could not be told to use other topics,
so this script has to overwrite a setting inside it. Fetches resume where they stopped.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from samples.validation import (build_attention, dashboard_redirects, pageview_trends, redirect_targets,
                                redirect_views)
from samples.validation.pageview_comparison import keyword_titles

HERE = Path(__file__).resolve().parent
TERMS = HERE / "terms.tsv"


def titles() -> dict[str, list[str]]:
    empty = HERE / "terms_by_period.tsv"
    return keyword_titles(TERMS, empty)


def groups() -> dict[str, str]:
    with TERMS.open(encoding="utf-8") as fh:
        return {row[0]: row[2] for row in csv.reader(fh, delimiter="\t")}


def point_at_trial() -> None:
    (HERE / "terms_by_period.tsv").write_text("keyword\tperiod\ttitles\tevidence\n", encoding="utf-8")
    for module in (pageview_trends, redirect_views, redirect_targets):
        module.titles = titles
    pageview_trends.topic_groups = groups
    pageview_trends.RAW = redirect_targets.RAW = HERE / "views_raw.json"
    for module in (redirect_views, dashboard_redirects, redirect_targets):
        module.LISTS, module.VIEWS = HERE / "redirects.json", HERE / "redirect_views.json"
    dashboard_redirects.HISTORY = redirect_targets.HISTORY = HERE / "redirect_history.json"
    redirect_targets.TARGETS = HERE / "redirect_targets.json"
    redirect_targets.LOGGED = {}  # the built-in entries are move records for two Philips topics


def main() -> None:
    point_at_trial()
    pageview_trends.fetch()
    lists = redirect_views.list_redirects()
    redirect_views.LISTS.write_text(json.dumps(lists, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    redirect_views.fetch(lists)
    dashboard_redirects.check_history()
    redirect_targets.fetch()
    table = pageview_trends.saved_rows()
    with (HERE / "trends.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    print("rows", len(table))


if __name__ == "__main__":
    main()
