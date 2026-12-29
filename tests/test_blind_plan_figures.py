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
    assert round(first["2026-08"]["correlation"], 3) == 0.669 and round(first["2026-08"]["without_correction"], 3) == 0.670
    assert round(found["edits_2026_with_views_2024"], 2) == 0.67
    chances = [r[k] for r in first.values() for k in ("pass_chance", "pass_chance_by_group")]
    assert 0.60 < min(chances) < 0.66 and 0.99 < max(chances) <= 1


def test_plan_figures_for_the_other_tests(found):
    lowest = found["test_2_lowest"]
    assert round(lowest["2018-08"]["corrected"][1], 3) == 0.998 and round(lowest["2026-08"]["corrected"][1], 3) == 0.999
    assert found["test_2_below_95_not_corrected"] == ["CPAP", "Signify N.V."]
    assert lowest["2018-08"]["not_corrected"][0] == "Signify N.V." and round(lowest["2018-08"]["not_corrected"][1], 2) == 0.07
    assert found["test_3"] == {"months": 35, "at_most_3": 33, "mean": pytest.approx(1.57, abs=0.01), "most": 5}
    assert (round(found["test_4"]["lowest"], 2), round(found["test_4"]["highest"], 2)) == (0.86, 0.97)
    assert len(found["test_5"]) == 8 and (round(min(found["test_5"]), 2), round(max(found["test_5"]), 2)) == (0.95, 0.98)


def test_rank_match_ignores_topics_missing_from_either_month():
    assert bf.rank_match(pd.Series({"A": 1, "B": 2, "C": 3, "D": 9}), pd.Series({"A": 10, "B": 20, "C": 30})) == pytest.approx(1)
