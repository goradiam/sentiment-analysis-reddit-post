import random
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "samples" / "click_labels"))

import build_sample as bs  # noqa: E402
from src.data.click_labels import (  # noqa: E402
    MalformedImpression, label_behaviors, load_mind, parse_impressions, parse_token,
)


def behaviours(rows):
    return pd.DataFrame(rows, columns=["impression_id", "user_id", "time", "history", "impressions"])


def news_frame():
    return pd.DataFrame([
        {"news_id": "N1", "category": "sports", "subcategory": "", "title": "", "abstract": "", "url": "",
         "title_entities": "", "abstract_entities": ""},
        {"news_id": "N2", "category": "tech", "subcategory": "", "title": "", "abstract": "", "url": "",
         "title_entities": "", "abstract_entities": ""},
    ])


def test_parse_token_reads_id_and_label():
    assert parse_token("N12345-1") == ("N12345", 1)
    assert parse_token("N9-0") == ("N9", 0)


@pytest.mark.parametrize("token", ["N12-2", "12-1", "N12", "N12-1-1", "N12- 1", ""])
def test_parse_token_rejects_bad_tokens(token):
    with pytest.raises(MalformedImpression):
        parse_token(token)


def test_parse_impressions_keeps_display_order():
    assert parse_impressions("N2-0 N1-1 N3-0") == [("N2", 0), ("N1", 1), ("N3", 0)]


def test_parse_impressions_rejects_empty_cell():
    with pytest.raises(MalformedImpression):
        parse_impressions("   ")


def test_each_shown_item_becomes_a_row_with_position_and_label():
    frame = behaviours([["1", "U1", "t", "", "N1-1 N2-0"]])
    labelled, report = label_behaviors(frame, news_frame(), strict=True)
    assert labelled["position"].tolist() == [1, 2]
    assert labelled["clicked"].tolist() == [1, 0]
    assert labelled["news_category"].tolist() == ["sports", "tech"]
    assert report.clean and report.rows == 2


def test_bad_rows_are_counted_and_skipped_when_not_strict():
    frame = behaviours([
        ["1", "U1", "t", "", "N1-1 bogus"],
        ["2", "U2", "t", "", "N2-0"],
        ["2", "U3", "t", "", "N2-1"],
    ])
    labelled, report = label_behaviors(frame, news_frame())
    assert report.malformed_tokens == 1
    assert report.duplicate_impression_ids == 1
    assert not report.clean
    # Impression 1 is dropped whole, because one bad token rejects its cell.
    # The duplicated id 2 is reported but both of its rows are kept in non-strict mode.
    assert labelled["impression_id"].tolist() == ["2", "2"]
    assert labelled["user_id"].tolist() == ["U2", "U3"]


def test_unknown_news_id_gets_missing_category_not_empty_string():
    frame = behaviours([["1", "U1", "t", "", "N99-1"]])
    labelled, report = label_behaviors(frame, news_frame())
    assert report.unknown_news_ids == 1
    assert pd.isna(labelled["news_category"].iloc[0])


def test_strict_mode_raises_on_problems():
    with pytest.raises(MalformedImpression):
        label_behaviors(behaviours([["1", "U1", "t", "", "N1-x"]]), news_frame(), strict=True)
    with pytest.raises(MalformedImpression):
        label_behaviors(behaviours([["1", "U1", "t", "", "N99-1"]]), news_frame(), strict=True)


def test_missing_columns_are_an_error():
    with pytest.raises(ValueError):
        label_behaviors(pd.DataFrame({"impression_id": ["1"]}))


def test_load_mind_accepts_files_without_and_with_header(tmp_path):
    news_no_header = tmp_path / "news_plain.tsv"
    news_no_header.write_text("N1\tsports\t\tT\tA\tu\t[]\t[]\n", encoding="utf-8")
    behav_header = tmp_path / "behaviors.tsv"
    behav_header.write_text("impression_id\tuser_id\ttime\thistory\timpressions\n1\tU1\tt\t\tN1-1\n",
                            encoding="utf-8")
    news, behaviors = load_mind(news_no_header, behav_header)
    assert news["news_id"].tolist() == ["N1"]
    assert behaviors["impressions"].tolist() == ["N1-1"]


def test_sample_generator_output_is_clean_and_deterministic():
    rng = random.Random(3)
    news = bs.make_news(rng)
    behaviors = bs.make_behaviors(news, rng, n_impressions=50)
    labelled, report = label_behaviors(behaviors, news, strict=True)
    assert report.clean and len(labelled) == 50 * 5
    again = bs.make_behaviors(bs.make_news(random.Random(3)), random.Random(3), n_impressions=50)
    assert behaviors.equals(again)
