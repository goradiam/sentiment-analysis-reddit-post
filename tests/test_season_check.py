import pandas as pd

from samples.validation import season_check as sc


def test_a_seasonal_topic_is_found_and_a_steady_one_is_not():
    table = pd.DataFrame({"2019-08": [10, 10], "2020-03": [5, 10], "2020-08": [10, 10]}, index=["Seasonal", "Steady"])
    assert sc.march_ratio(table, range(2020, 2021))[2020].to_dict() == {"Seasonal": 0.5, "Steady": 1.0}


def test_the_figures_in_the_blind_month_document():
    assert sc.check(pd.read_csv(sc.OUTPUT)) == {
        "ranking_match_march": 0.953, "ranking_match_august": 0.956,
        "typical_march_ratio": 1.0, "over_20_percent_off": {"PSV Eindhoven": 0.56}}
