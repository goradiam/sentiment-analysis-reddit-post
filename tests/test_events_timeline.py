"""The event timeline, on invented views."""
import pandas as pd

from samples.events.timeline import ROOT, timeline


def test_order_neighbours_and_change_against_the_year():
    months = [str(pd.Period("2020-01", "M") + i) for i in range(20)]
    views = pd.Series(10.0, index=months)
    views["2021-03"] = 15.0
    events = pd.DataFrame({"month": ["2020-02", "2021-03", "2021-04"], "event": ["a", "b", "c"],
                           "label": ["neutral", "bad", "good"]})
    table = timeline(events, views)
    assert pd.isna(table["against_year"][0]) and table["against_year"][1] == 1.5
    assert table["close"].tolist() == [False, True, True]
    assert table["before"][2] == 15.0


def test_the_saved_events_use_the_four_labels_in_date_order():
    events = pd.read_csv(ROOT / "samples" / "events" / "philips_events.csv")
    assert set(events["label"]) <= {"good", "bad", "neutral", "unclear"}
    assert events["month"].tolist() == sorted(events["month"])
