"""Write data/static/wikipedia_attention.csv, the Wikipedia table the dashboard reads.

    python -m samples.validation.build_attention

Combines the committed results for the two sampling months and the scored blind month. Those stay as
recorded in `views`. Views through other names for the article go in their own column, `redirect_views`,
and the dashboard shows the sum.
"""
from __future__ import annotations

import csv
import json

from samples.validation.blind_test import BLIND_MONTH, ROOT, sampling_month
from samples.validation.pageview_comparison import DRIFT, HERE, MONTHS

COLUMNS = ["keyword", "group", "month", "views", "edits", "redirect_views"]
OUTPUT = ROOT / "data" / "static" / "wikipedia_attention.csv"


def topic_groups() -> dict[str, str]:
    with (DRIFT / "terms.tsv").open(encoding="utf-8") as fh:
        return {row[0]: row[2] for row in csv.reader(fh, delimiter="\t") if len(row) >= 3}


def rows() -> list[dict]:
    from samples.validation.dashboard_redirects import redirect_views  # it imports this module
    groups, extra = topic_groups(), redirect_views(all_agents=True)
    months = {month: sampling_month(month) for month in MONTHS}
    result = json.loads((HERE / "blind_result_2026_08.json").read_text(encoding="utf-8"))
    months[BLIND_MONTH] = result["values"]
    return [{"keyword": keyword, "group": groups[keyword], "month": month, "views": value["views"], "edits": value["edits"],
             "redirect_views": extra[keyword].get(month, 0)}
            for month, values in months.items() for keyword, value in values.items()]


def main() -> None:
    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows())


if __name__ == "__main__":
    main()
