"""How big does a rise in page views have to be before we would notice it?

    python -m samples.validation.planted_jumps

For each topic, a month (or a six-month stretch) is compared with the median of the 12 months before
it. The alarm level is set on 2021-05 to 2023-12, so that about 5% of ordinary months pass it. Then
fake jumps are planted in 2024-01 to 2026-11, which the alarm level has not seen.

Rules set before the first run: a jump size is detectable if at least 80% of the planted jumps are
found. A topic's alarm is reliable if at most 5% of the unplanted test months set it off. Real jumps
in the test months also count as false alarms here, so that share is an upper limit.

This uses the views of the main titles only, as in the first run. The dashboard now adds redirects too.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from samples.validation.pageview_trends import saved_rows

RESULT = Path(__file__).with_name("planted_jumps_result.json")
START = "2020-05"  # hidden bots could not be separated before this month
SPLIT = "2024-01"
WINDOW = 12
SIZES = (1.1, 1.25, 1.5, 2.0, 3.0, 5.0)
QUANTILE, POWER, MAX_FALSE = 0.95, 0.80, 0.05


def scores(values: np.ndarray, length: int, jump: float = 1.0) -> np.ndarray:
    """Log ratio of each stretch to the median of the 12 months before it, with a jump planted in it."""
    ends = range(WINDOW + length, len(values) + 1)
    return np.array([math.log(values[end - length:end].mean() * jump / np.median(values[end - length - WINDOW:end - length]))
                     for end in ends])


def check(series: pd.Series, length: int) -> dict:
    """`series` is indexed by month (YYYY-MM) with no gaps. Each stretch is dated by its last month."""
    dates = np.array(series.index[WINDOW + length - 1:])
    # A test stretch must lie wholly after the split.
    first_test = series.index[list(series.index).index(SPLIT) + length - 1]
    plain = scores(series.to_numpy(float), length)
    alarm = float(np.quantile(plain[dates < SPLIT], QUANTILE))
    test = dates >= first_test
    found = {size: float((scores(series.to_numpy(float), length, size)[test] > alarm).mean()) for size in SIZES}
    false = float((plain[test] > alarm).mean())
    return {"alarm_ratio": round(math.exp(alarm), 3), "test_stretches": int(test.sum()), "false_alarms": round(false, 3),
            "reliable": false <= MAX_FALSE, "found": {str(size): round(share, 3) for size, share in found.items()},
            "smallest_detectable": next((size for size in SIZES if found[size] >= POWER), None)}


def run(trends: pd.DataFrame) -> list[dict]:
    rows = []
    recent = trends[trends["month"] >= START]
    months = sorted(recent["month"].unique())
    for keyword, frame in recent.groupby("keyword", sort=True):
        series = frame.set_index("month")["per_million"].reindex(months)
        if series.isna().any() or (series <= 0).any():
            rows.append({"keyword": keyword, "skipped": "months without views"})
            continue
        rows.append({"keyword": keyword, "median_views": int(frame["views"].median()),
                     "one_month": check(series, 1), "six_months": check(series, 6)})
    return rows


def main() -> None:
    rows = run(pd.DataFrame(saved_rows(with_redirects=False)))
    RESULT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("| Topic | Typical views a month | One month: smallest jump | False alarms | Six months: smallest jump | False alarms |")
    print("|---|---|---|---|---|---|")
    for row in sorted((r for r in rows if "skipped" not in r), key=lambda r: -r["median_views"]):
        cells = []
        for kind in ("one_month", "six_months"):
            size = row[kind]["smallest_detectable"]
            cells += [f"{size - 1:+.0%}" if size else "none", f"{row[kind]['false_alarms']:.0%}{'' if row[kind]['reliable'] else ' (too many)'}"]
        print(f"| {row['keyword']} | {row['median_views']:,} | " + " | ".join(cells) + " |")
    done = [r for r in rows if "skipped" not in r]
    for kind in ("one_month", "six_months"):
        print(kind, "| pooled false alarms", round(np.mean([r[kind]["false_alarms"] for r in done]), 3), "| reliable topics",
              sum(r[kind]["reliable"] for r in done), "of", len(done), "| found by size",
              {s: round(float(np.mean([r[kind]["found"][str(s)] for r in done])), 2) for s in SIZES})
    print("skipped:", [r["keyword"] for r in rows if "skipped" in r])


if __name__ == "__main__":
    main()
