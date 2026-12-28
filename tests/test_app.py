from pathlib import Path
from shutil import copytree, copy

import joblib
import pandas as pd
import pytest
from fastapi import HTTPException
from streamlit.testing.v1 import AppTest

from src.data.ingestion import static_frame
from src.data.preprocessing import preprocess
from src.models.train import build_model

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def workdir(tmp_path, monkeypatch):
    """A copy of what the app needs, with a trained model, so real artifacts are not touched."""
    copytree(ROOT / "data" / "static", tmp_path / "data" / "static")
    (tmp_path / "artifacts").mkdir()
    data = preprocess(static_frame())
    joblib.dump(build_model().fit(data["text_clean"], data["sentiment"]), tmp_path / "artifacts" / "model.joblib")
    copy(ROOT / "app.py", tmp_path / "app.py")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _run(folder):
    app = AppTest.from_file(str(folder / "app.py"), default_timeout=120).run()
    assert not app.exception, [error.value for error in app.exception]
    return app, {metric.label: metric.value for metric in app.metric}


def test_dashboard_shows_the_range_and_baseline(workdir):
    app, metrics = _run(workdir)
    assert "Teaching demo" in app.warning[0].value
    assert {"Likely range", "Word-list baseline", "Predicted negative"} <= set(metrics)


def test_dashboard_accepts_posts_without_labels(workdir):
    raw = workdir / "data" / "raw"
    raw.mkdir()
    pd.DataFrame({"text": ["The app is easy to use.", "It leaks water.", "Where is the manual?"]}).to_csv(
        raw / "philips_social.csv", index=False)
    app, metrics = _run(workdir)
    assert "no labels" in app.warning[0].value
    assert metrics["Posts analyzed"] == "3" and "Accuracy" not in metrics


def test_api_returns_the_warning_and_a_clear_503(workdir):
    from api.routes import prediction
    from api.schemas import PredictionRequest, PredictionResponse

    request = PredictionRequest(text="Total waste of money")
    body = PredictionResponse(**prediction(request))
    assert body.known_word_share < 0.5 and body.warning
    (workdir / "artifacts" / "model.joblib").unlink()
    with pytest.raises(HTTPException) as error:
        prediction(request)
    assert error.value.status_code == 503 and "src.models.train" in error.value.detail


def test_wikipedia_tab_filters_topics(workdir):
    app, _ = _run(workdir)
    assert any("Which Philips-related topics" in item.value for item in app.subheader)
    groups = next(box for box in app.multiselect if box.label == "Topic groups")
    groups.set_value(["consumer product"]).run()
    assert not app.exception
    assert set(app.dataframe[-1].value.index) == {"Philishave", "Philips Norelco"}


def test_trend_charts_follow_the_chosen_topics(workdir):
    app, _ = _run(workdir)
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


def test_peak_notes_are_shown_and_match_the_trend_table(workdir):
    notes = pd.read_csv(ROOT / "data" / "static" / "wikipedia_peak_notes.csv", keep_default_na=False)
    trends = pd.read_csv(ROOT / "data" / "static" / "wikipedia_trends.csv")
    assert len(notes.merge(trends, on=["keyword", "month"])) == len(notes)
    assert set(notes["status"]) <= {"likely", "not found"}
    assert all(note.source.startswith("https://") for note in notes.itertuples() if note.status == "likely")
    app, _ = _run(workdir)
    assert any("June 2020 (likely cause)" in item.value for item in app.markdown)
