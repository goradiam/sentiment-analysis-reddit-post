import numpy as np
import pandas as pd
import pytest

from src.data.ingestion import static_frame
from src.data.preprocessing import preprocess
from src.models.baseline import word_list_accuracy, word_list_sentiment
from src.models.critic import review_cross_validated
from src.models.crossval import cross_validate, held_out_predictions, wilson_interval
from src.models.predict import predict
from src.models.train import build_model


class Memoriser:
    """Knows its training rows perfectly, and answers "neutral" for anything else."""

    def fit(self, x, y):
        self.seen, self.classes_ = dict(zip(x, y)), np.unique(y)
        return self

    def predict_proba(self, x):
        wanted = [self.seen.get(value, "neutral") for value in x]
        return np.array([[float(c == w) for c in self.classes_] for w in wanted])


def _result(**changes):
    base = {"accuracy": 0.9, "p_value": 0.01, "recall_by_class": {"negative": 0.9}, "rows": 300}
    return base | changes


LABELS = ["positive"] * 100 + ["neutral"] * 100 + ["negative"] * 100


def test_held_out_predictions_never_see_their_own_row():
    x = [f"post {i}" for i in range(15)]
    y = ["positive", "negative", "neutral"] * 5
    labels, _ = held_out_predictions(Memoriser, x, y)
    assert set(labels) == {"neutral"}


def test_too_few_rows_in_a_class_is_an_error():
    with pytest.raises(ValueError, match="at least 2 rows"):
        held_out_predictions(build_model, ["a b", "c d", "e f"], ["positive", "negative", "negative"])


def test_wilson_interval_matches_a_known_value():
    low, high = wilson_interval(0.5, 100)
    assert (round(low, 3), round(high, 3)) == (0.404, 0.596)


def test_static_data_accuracy_and_range():
    data = preprocess(static_frame())
    result = cross_validate(build_model, data["text_clean"], data["sentiment"], permutations=0)
    assert 0.55 < result["accuracy"] < 0.67
    assert result["accuracy_low"] < 0.45 and result["accuracy_high"] > 0.75
    assert result["p_value"] is None


def test_good_result_on_enough_rows_is_fully_satisfactory():
    assert review_cross_validated(_result(), LABELS, 0.6)["verdict"] == "fully_satisfactory"


@pytest.mark.parametrize("changes", [{"p_value": 0.2}, {"p_value": None}, {"accuracy": 0.3}])
def test_no_real_signal_fails(changes):
    assert review_cross_validated(_result(**changes), LABELS, 0.2)["verdict"] == "not_satisfactory"


@pytest.mark.parametrize("changes, baseline", [
    ({"recall_by_class": {"negative": 0.5}}, 0.6), ({"rows": 24}, 0.6), ({}, 0.95),
])
def test_weak_points_are_caveats(changes, baseline):
    assert review_cross_validated(_result(**changes), LABELS, baseline)["verdict"] == "satisfactory_with_caveats"


def test_word_list_baseline():
    assert word_list_sentiment("Total waste of money, terrible.") == "negative"
    assert word_list_sentiment("I love it!") == "positive"
    assert word_list_accuracy(["I love it!", "I hate it."], ["positive", "positive"]) == 0.5


def test_predict_warns_when_most_words_are_unknown():
    data = preprocess(static_frame())
    model = build_model().fit(data["text_clean"], data["sentiment"])
    unknown = predict("Total waste of money", model=model)
    assert unknown["known_word_share"] < 0.5 and "unreliable" in unknown["warning"]
    known = predict("The air purifier is quiet", model=model)
    assert known["known_word_share"] == 1.0 and known["warning"] is None
