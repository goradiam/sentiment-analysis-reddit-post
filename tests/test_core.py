import pandas as pd
from src.data.preprocessing import clean_text, preprocess
from src.data.ingestion import demo_frame
from src.models.train import train_model
from src.models.predict import predict


def test_clean_text_removes_urls_and_mentions():
    assert clean_text("Hello @user https://example.com") == "hello user url"


def test_demo_model_trains_and_predicts(tmp_path):
    model_path = tmp_path / "model.joblib"
    metrics = train_model(demo_frame(), model_path, permutations=3)
    assert metrics["samples"] == 10
    from src.models.predict import load_model
    result = predict("This product is amazing", model=load_model(model_path))
    assert result["sentiment"] in {"positive", "neutral", "negative"}