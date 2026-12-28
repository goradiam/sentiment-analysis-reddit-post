import json

import numpy as np
import pandas as pd

from samples.sentiment_review.run import HERE, LABELS, load, one_split


def test_probes_are_labelled_and_not_in_the_training_data():
    probes = pd.read_csv(HERE / "probes.csv")
    posts = pd.read_csv("data/static/reddit_posts.csv")
    assert set(probes["expected"]) <= set(LABELS)
    assert not set(probes["text"]) & set(posts["text"])


def test_saved_results_match_a_fresh_seed_42_run():
    saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    x, y = load()
    fresh = one_split(x, y, 42)
    assert saved["rows"] == len(y) == 24
    assert fresh["verdict"] == saved["seed_42"]["verdict"]
    assert np.isclose(fresh["accuracy"], saved["seed_42"]["accuracy"])
