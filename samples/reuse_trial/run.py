"""Reuse trial: run the data steps on five renewable-energy topics.

    SUBJECT=samples/reuse_trial python -m samples.reuse_trial.run

Fetches resume where they stopped.
"""
from __future__ import annotations

import csv
import json

from samples import subject
from samples.validation import dashboard_redirects, pageview_trends, redirect_targets, redirect_views


def main() -> None:
    if not subject.SUBJECT:
        raise SystemExit("set SUBJECT=samples/reuse_trial")
    pageview_trends.fetch()
    lists = redirect_views.list_redirects()
    redirect_views.LISTS.write_text(json.dumps(lists, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    redirect_views.fetch(lists)
    dashboard_redirects.check_history()
    redirect_targets.fetch()
    table = pageview_trends.saved_rows()
    with pageview_trends.OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    print("rows", len(table))


if __name__ == "__main__":
    main()
