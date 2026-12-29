import pandas as pd
import pytest

from samples.validation import blind_plan_figures as bf


@pytest.fixture(scope="module", name="found")
def _found():
    return bf.figures()


def test_plan_figures_for_the_primary_test(found):
    first = found["test_1"]
    assert [(m, round(r["correlation"], 2), r["topics"]) for m, r in first.items()] == [
        ("2018-08", 0.55, 29), ("2024-08", 0.78, 30), ("2026-08", 0.67, 30)]
    assert [round(r["edited_topics_only"], 2) for r in first.values()] == [0.04, 0.09, 0.68]
    assert round(found["edits_2026_with_views_2024"], 2) == 0.67
    chances = [r[k] for r in first.values() for k in ("pass_chance", "pass_chance_by_group")]
    assert 0.60 < min(chances) < 0.66 and 0.99 < max(chances) <= 1


def test_counting_by_article_id_gives_the_same_primary_result(found):
    counted = found["by_article_id"]
    assert [(m, round(r["correlation"], 3), r["topics"]) for m, r in counted.items()] == [("2018-08", 0.548, 29), ("2026-08", 0.669, 30)]
    assert max(r["typical_loss"] for r in counted.values()) < 0.012 and max(r["largest_loss"] for r in counted.values()) < 0.028
    assert max(r["most_without_id"] for r in counted.values()) < 0.03


def test_an_article_id_leaves_out_a_list_of_meanings_with_our_name():
    # "CPAP" was a list of meanings in 2018-08 and had 3,191 views; the article had its own.
    assert bf.article_ids()["CPAP"] == {"7727600"} and len(bf.article_ids()["Ventilator"]) == 2
    assert bf._load(bf.IDS)["2018-08"]["CPAP"].get("7727600", 0) == 0


def test_plan_figures_for_the_other_tests(found):
    assert found["test_2"] == {"months": 35, "at_most_3": 33, "mean": pytest.approx(1.57, abs=0.01), "most": 5,
                               "marches": {"2024-03": 5, "2025-03": 0, "2026-03": 1}}
    assert (round(found["test_3"]["lowest"], 2), round(found["test_3"]["highest"], 2)) == (0.86, 0.97)
    assert len(found["test_4"]) == 8 and (round(min(found["test_4"]), 2), round(max(found["test_4"]), 2)) == (0.95, 0.98)


def test_rank_match_ignores_topics_missing_from_either_month():
    assert bf.rank_match(pd.Series({"A": 1, "B": 2, "C": 3, "D": 9}), pd.Series({"A": 10, "B": 20, "C": 30})) == pytest.approx(1)
