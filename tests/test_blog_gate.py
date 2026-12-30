"""The sample in samples/blog_gate: the quality check judges a model trained on invented posts."""
from pathlib import Path

import pandas as pd
import pytest

from src.models.gate import VerdictTooLow, check_verdict, read_verdict
from src.models.train import train_model

POSTS = Path(__file__).parent / "fixtures" / "made_up_posts.csv"


def test_the_gate_judges_a_model_trained_on_the_sample(tmp_path):
    metrics = train_model(pd.read_csv(POSTS), tmp_path / "model.joblib")
    verdict = read_verdict(tmp_path / "audit.json")
    assert verdict == metrics["verdict"]
    check_verdict(verdict, "not_satisfactory")
    with pytest.raises(VerdictTooLow):  # 24 posts are too few to be fully satisfactory
        check_verdict(verdict, "fully_satisfactory")
