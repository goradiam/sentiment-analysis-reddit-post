import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from samples.validation.mediawiki_validation import BASKET_SIZE, MIN_CREATES, control_basket  # noqa: E402

MONTHS = ("2018-08", "2024-08")


def _creates(titles):
    return {m: Counter({t: MIN_CREATES + i for i, t in enumerate(titles)}) for m in MONTHS}


def test_basket_excludes_keyword_titles_and_philips():
    titles = ["Philips_Lighting", "Grundig", "Respironics", "Philips_CD-i", "Cannabidiol", "Andy_Murray"]
    basket = control_basket(_creates(titles), {"Grundig", "Respironics"})
    assert "Grundig" not in basket and "Respironics" not in basket
    assert "Philips_Lighting" not in basket and "Philips_CD-i" not in basket
    assert set(basket) == {"Cannabidiol", "Andy_Murray"}


def test_basket_needs_enough_creates_in_both_months():
    creates = _creates(["Andy_Murray"])
    creates["2024-08"]["Andy_Murray"] = MIN_CREATES - 1
    assert control_basket(creates, set()) == []


def test_basket_is_deterministic_and_capped():
    titles = [f"Article_{i:03d}" for i in range(80)]
    first = control_basket(_creates(titles), set())
    assert first == control_basket(_creates(titles), set())
    assert len(first) == BASKET_SIZE
