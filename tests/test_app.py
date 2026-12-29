from pathlib import Path
from shutil import copytree, copy

import joblib
import pandas as pd
import pytest
from fastapi import HTTPException
from streamlit.testing.v1 import AppTest

from made_up import posts_frame
from src.data.preprocessing import preprocess
from src.models.train import build_model

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def workdir(tmp_path, monkeypatch):
    """A copy of what the app needs, so real files are not touched."""
    copytree(ROOT / "data" / "static", tmp_path / "data" / "static")
    copy(ROOT / "app.py", tmp_path / "app.py")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _run(folder):
    app = AppTest.from_file(str(folder / "app.py"), default_timeout=120).run()
    assert not app.exception, [error.value for error in app.exception]
    return app


def test_main_ships_only_real_data_and_no_sentiment(workdir):
    assert {path.name for path in (ROOT / "data" / "static").iterdir()} == {
        "wikipedia_attention.csv", "wikipedia_peak_notes.csv", "wikipedia_trends.csv"}
    app = _run(workdir)
    assert not app.tabs and not app.button and not app.text_area


def test_api_returns_the_warning_and_a_clear_503(workdir):
    from api.routes import prediction
    from api.schemas import PredictionRequest, PredictionResponse

    data = preprocess(posts_frame())
    (workdir / "artifacts").mkdir()
    joblib.dump(build_model().fit(data["text_clean"], data["sentiment"]), workdir / "artifacts" / "model.joblib")
    request = PredictionRequest(text="Total waste of money")
    body = PredictionResponse(**prediction(request))
    assert body.known_word_share < 0.5 and body.warning
    (workdir / "artifacts" / "model.joblib").unlink()
    with pytest.raises(HTTPException) as error:
        prediction(request)
    assert error.value.status_code == 503 and "src.models.train" in error.value.detail


def test_topic_groups_filter_the_table(workdir):
    app = _run(workdir)
    assert any("Most-read topics" in item.value for item in app.subheader)
    groups = next(box for box in app.multiselect if box.label == "Topic groups")
    groups.set_value(["consumer product"]).run()
    assert not app.exception
    assert set(app.dataframe[-1].value.index) == {"Philishave", "Philips Norelco"}


def test_trend_charts_follow_the_chosen_topics(workdir):
    app = _run(workdir)
    topics = next(box for box in app.multiselect if box.label == "Topics to compare")
    assert topics.value == ["Philips", "Respironics", "Sleep apnea"]
    topics.set_value(["Signify N.V."]).run()
    assert not app.exception
    topics.set_value([]).run()
    assert not app.exception


def test_wikipedia_table_matches_the_committed_results():
    from samples.validation.build_attention import OUTPUT, rows

    saved = pd.read_csv(OUTPUT)
    assert len(saved) == 93 and saved.to_dict("records") == rows()


def test_monthly_table_shows_views_including_other_names(workdir):
    saved = pd.read_csv(ROOT / "data" / "static" / "wikipedia_attention.csv")
    fda = saved[(saved["keyword"] == "FDA") & (saved["month"] == "2026-08")].iloc[0]
    assert fda["redirect_views"] > 0
    assert _run(workdir).dataframe[-1].value.loc["FDA", "2026-08"] == fda["views"] + fda["redirect_views"]


def test_monthly_table_leaves_out_views_that_went_to_another_article(workdir):
    saved = pd.read_csv(ROOT / "data" / "static" / "wikipedia_attention.csv").set_index(["keyword", "month"])
    assert set(saved[saved["misdirected_views"] > 0].index) == {
        ("Signify N.V.", "2018-08"), ("ASML Holding", "2018-08"), ("ASML Holding", "2024-08")}
    app = _run(workdir)
    table = app.dataframe[-1].value
    assert pd.isna(table.loc["Signify N.V.", "2018-08"]) and table.loc["ASML Holding", "2018-08"] == 14390
    assert table.loc["CPAP", "2018-08"] == 27274
    next(box for box in app.selectbox if box.label == "Month").set_value("2018-08").run()
    app.multiselect[0].set_value(["company"]).run()
    assert not app.exception


def test_peak_notes_are_shown_and_match_the_trend_table(workdir):
    notes = pd.read_csv(ROOT / "data" / "static" / "wikipedia_peak_notes.csv", keep_default_na=False)
    trends = pd.read_csv(ROOT / "data" / "static" / "wikipedia_trends.csv")
    assert len(notes.merge(trends, on=["keyword", "month"])) == len(notes)
    assert set(notes["status"]) <= {"likely", "not found", "article created"}
    assert all(note.source.startswith("https://") for note in notes.itertuples() if note.status == "likely")
    app = _run(workdir)
    assert any("June 2020 (likely cause)" in item.value for item in app.markdown)


@pytest.mark.parametrize("topic, created", [("Signify N.V.", "26 January 2021"), ("Feike Sijbesma", "16 March 2018")])
def test_chart_says_when_its_article_is_new(workdir, topic, created):
    app = _run(workdir)
    next(box for box in app.multiselect if box.label == "Topics to compare").set_value([topic]).run()
    assert not app.exception and any(f"created on {created}" in item.value for item in app.markdown)


def test_charts_state_the_period_they_cover(workdir, monkeypatch):
    import matplotlib.pyplot as plt
    labels, real = [], plt.Axes.set_xlabel
    monkeypatch.setattr(plt.Axes, "set_xlabel", lambda axis, text, **options: (labels.append(text), real(axis, text, **options))[1])
    app = _run(workdir)
    assert labels.count("Period covered: January 2018 to November 2026") == 3
    next(box for box in app.multiselect if box.label == "Topics to compare").set_value(["Signify N.V."]).run()
    assert labels[-1] == "Period covered: January 2021 to November 2026"
    assert any("The charts stop at November 2026" in item.value for item in app.caption)
