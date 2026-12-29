"""Put the Philips events in order and show readership around each. Exploration, not a test.

Run from the repository root: python samples/events/timeline.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def shift(month, by):
    """The month `by` months after `month`, as YYYY-MM."""
    return str(pd.Period(month, "M") + by)


def timeline(events, views):
    """One row per event: views before, during and after, and whether another event is close."""
    months = [pd.Period(m, "M").ordinal for m in events["month"]]
    rows = []
    for i, event in enumerate(events.itertuples()):
        earlier = views.reindex([shift(event.month, -k) for k in range(1, 13)]).dropna()
        now = views.get(event.month)
        rows.append({
            "month": event.month, "event": event.event, "label": event.label,
            "before": views.get(shift(event.month, -1)), "during": now,
            "after": views.get(shift(event.month, 1)),
            "against_year": now / earlier.median() if len(earlier) == 12 else None,
            "close": any(abs(months[i] - other) <= 1 for j, other in enumerate(months) if j != i),
        })
    return pd.DataFrame(rows)


def main():
    """Write the timeline table and print the comparison by label."""
    events = pd.read_csv(ROOT / "samples" / "events" / "philips_events.csv").sort_values("month", kind="stable")
    trends = pd.read_csv(ROOT / "data" / "static" / "wikipedia_trends.csv")
    views = trends[trends["keyword"] == "Philips"].set_index("month")["per_million"]
    table = timeline(events, views)
    table.round(2).to_csv(ROOT / "samples" / "events" / "philips_timeline.csv", index=False)
    print(table.round(2).to_string(index=False))
    print(table.groupby("label")["against_year"].agg(["count", "median", "min", "max"]).round(2))
    alone = table[~table["close"]]
    print("no close event\n", alone.groupby("label")["against_year"].agg(["count", "median"]).round(2))
    print("range of views", views.index.min(), views.index.max())


if __name__ == "__main__":
    main()
