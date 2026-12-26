import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "samples" / "click_labels"))

import build_sample as bs  # noqa: E402


def make(seed=7):
    rng = random.Random(seed)
    news = bs.make_news(rng)
    behaviors = bs.make_behaviors(news, rng, n_impressions=50)
    return news, behaviors


def test_impression_tokens_follow_mind_format():
    _, behaviors = make()
    for impressions in behaviors["impressions"]:
        tokens = impressions.split()
        assert len(tokens) == 5
        for token in tokens:
            news_id, label = token.rsplit("-", 1)
            assert news_id.startswith("N") and label in {"0", "1"}


def test_labelling_expands_each_impression_once_per_item():
    news, behaviors = make()
    labelled = bs.label_rows(behaviors, news)
    assert len(labelled) == len(behaviors) * 5
    assert set(labelled["clicked"]) <= {0, 1}
    assert labelled.groupby("impression_id")["position"].apply(list).iloc[0] == [1, 2, 3, 4, 5]


def test_generation_is_deterministic():
    a = make(seed=3)[1]
    b = make(seed=3)[1]
    assert a.equals(b)


def test_news_ids_are_unique_and_categories_are_known():
    news, _ = make()
    assert news["news_id"].is_unique
    assert set(news["category"]) <= set(bs.CATEGORIES)
