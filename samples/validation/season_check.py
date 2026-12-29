"""Does it matter whether the next blind month is a March or an August?

    python -m samples.validation.season_check

The sampling months are Augusts. If readership had strong seasons, a March would be an unfair
comparison. This uses only the saved trend table, which stops at November 2026.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from samples.validation.pageview_trends import OUTPUT


def ranking_match(table: pd.DataFrame, first: str, second: str) -> float:
    """Spearman correlation of the topics' views in two months."""
    both = table[[first, second]].dropna().rank()
    return float(both[first].corr(both[second]))


def march_ratio(table: pd.DataFrame, years: range) -> pd.DataFrame:
    """Per topic and year, March's share of views against the middle of the Augusts before and after."""
    return pd.DataFrame({y: table[f"{y}-03"] / np.sqrt(table[f"{y - 1}-08"] * table[f"{y}-08"]) for y in years})


def check(trends: pd.DataFrame) -> dict:
    table = trends.pivot(index="keyword", columns="month", values="per_million")
    ratios = march_ratio(table, range(2019, 2027))
    typical = ratios.median(axis=1)
    return {**{name: round(float(np.mean([ranking_match(table, f"{y - 2}-08", f"{y}-{month}") for y in range(2020, 2027)])), 3)
               for name, month in (("ranking_match_march", "03"), ("ranking_match_august", "08"))},
            "typical_march_ratio": round(float(ratios.stack().median()), 2),
            "over_20_percent_off": {topic: round(float(v), 2) for topic, v in typical.items() if abs(v - 1) > 0.2}}


if __name__ == "__main__":
    print(check(pd.read_csv(OUTPUT)))
