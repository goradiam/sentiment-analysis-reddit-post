"""Every figure quoted in docs/BLIND_TEST_PLAN_2027_03.md, from open months only.

    python -m samples.validation.blind_plan_figures

Uses the saved data, which stops at November 2026. Views are the dashboard's: without known bots, with
other names added, and without the months in which a name led to a different article. For the two months
with saved page IDs, they are also counted by article ID, as the plan will do in March 2027.
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

from samples.validation.build_attention import OUTPUT as ATTENTION
from samples.validation.pageview_trends import NEXT_BLIND_MONTH, RAW, rows, saved_rows, titles
from samples.validation.planted_jumps import QUANTILE, SPLIT, START, WINDOW, scores
from samples.validation.redirect_page_ids import IDS, PAGES
from samples.validation.redirect_targets import _load
from samples.validation.redirect_views import LISTS

LEFT_OUT = "PSV Eindhoven"  # its views follow the football season
NO_ALARM = "Signify N.V."  # its article began in 2021, too late for an alarm level
EDIT_MONTHS = ("2018-08", "2024-08", "2026-08")
SEED, SAMPLES, LEVEL = 42, 2000, 0.50


def rank_match(first: pd.Series, second: pd.Series) -> float:
    """Spearman correlation over the topics that have both."""
    both = pd.concat([first, second], axis=1).dropna().rank()
    return float(np.corrcoef(both.iloc[:, 0], both.iloc[:, 1])[0, 1])


def pass_chance(edits: pd.Series, views: pd.Series, groups: pd.Series | None = None) -> float:
    """Share of bootstrap samples of the topics, or of whole topic groups, that reach the pass level."""
    both = pd.concat([edits, views], axis=1).dropna()
    parts = [[name] for name in both.index] if groups is None else [list(g) for g in both.groupby(groups.loc[both.index]).groups.values()]
    rng, passed = np.random.default_rng(SEED), 0
    for _ in range(SAMPLES):
        drawn = both.loc[[name for i in rng.integers(len(parts), size=len(parts)) for name in parts[i]]].rank()
        passed += np.corrcoef(drawn.iloc[:, 0], drawn.iloc[:, 1])[0, 1] >= LEVEL
    return passed / SAMPLES


def article_ids() -> dict[str, set[str]]:
    """Per topic, the page ID of its article. Ventilator has two articles."""
    number, now = {title: page for page, title in _load(PAGES).items()}, _load(LISTS)["current_title"]
    return {topic: {number[now.get(name, name)] for name in names} for topic, names in titles().items()}


def by_article(month: str) -> pd.DataFrame:
    """Per topic: views that reached its article, and the share of views saved without a page ID."""
    from samples.validation.dashboard_redirects import saved_counted  # it imports modules that import this data
    looked_up, added, result = _load(IDS)[month], saved_counted(), {}
    for topic, wanted in article_ids().items():
        found = pd.Series([(page, views) for name in dict.fromkeys(titles()[topic] + added[topic])
                           for page, views in looked_up.get(name, {}).items()], dtype=object)
        total = sum(views for _, views in found)
        right = sum(views for page, views in found if page in wanted)
        if right:
            result[topic] = {"views": right, "no_id": sum(v for page, v in found if page == "null") / total}
    return pd.DataFrame(result).T.drop(LEFT_OUT)


def alarms(shares: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Per open test month: topics whose alarm goes off, and the share in which a doubling sets it off."""
    recent = shares[[m for m in shares if m >= START]]
    above = {}
    for topic, series in recent.iterrows():
        dates = np.array(series.index[WINDOW:])
        score = scores(series.to_numpy(float), 1)
        above[topic] = pd.Series(score - np.quantile(score[dates < SPLIT], QUANTILE), index=dates)
    table = pd.DataFrame(above)
    table = table[table.index >= SPLIT]
    return (table > 0).sum(axis=1), (table + math.log(2) > 0).mean(axis=1)


def figures() -> dict:
    trends = pd.DataFrame(saved_rows())
    if trends["month"].max() >= NEXT_BLIND_MONTH:
        raise SystemExit("the saved data reaches the blind month")
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    views, shares = (trends.pivot(index="keyword", columns="month", values=c).drop(LEFT_OUT) for c in ("views", "per_million"))
    plain = pd.DataFrame(rows(raw)).pivot(index="keyword", columns="month", values="views").drop(LEFT_OUT)
    attention = pd.read_csv(ATTENTION)
    edits = attention.pivot(index="keyword", columns="month", values="edits").drop(LEFT_OUT)
    groups = attention.drop_duplicates("keyword").set_index("keyword")["group"]
    first = {}
    for month in EDIT_MONTHS:
        some = edits[month][edits[month] > 0]
        first[month] = {"topics": int(views[month].notna().sum()), "correlation": rank_match(edits[month], views[month]),
                        "main_titles_only": rank_match(edits[month], plain[month]),
                        "edited_topics_only": rank_match(some, views[month]), "edited_topics": len(some),
                        "pass_chance": pass_chance(edits[month], views[month]),
                        "pass_chance_by_group": pass_chance(edits[month], views[month], groups)}
    counted = {}
    for month in ("2018-08", "2026-08"):
        table = by_article(month)
        kept = (table["views"] / views[month]).dropna()
        counted[month] = {"topics": len(table), "correlation": rank_match(edits[month], table["views"]),
                          "typical_loss": 1 - kept.median(), "largest_loss": 1 - kept.min(), "most_without_id": table["no_id"].max()}
    count, doubled = alarms(shares.drop(NO_ALARM))
    return {"test_1": first, "edits_2026_with_views_2024": rank_match(edits["2026-08"], views["2024-08"]),
            "by_article_id": counted,
            "test_2": {"months": len(count), "at_most_3": int((count <= 3).sum()), "mean": float(count.mean()), "most": int(count.max()),
                       "marches": {m: int(n) for m, n in count.items() if m.endswith("-03")}},
            "test_3": {"lowest": float(doubled.min()), "highest": float(doubled.max())},
            "test_4": [rank_match(shares[f"{y - 1}-08"], shares[f"{y}-03"]) for y in range(2019, 2027)]}


if __name__ == "__main__":
    print(json.dumps(figures(), indent=1, ensure_ascii=False, default=lambda x: x.item()))
