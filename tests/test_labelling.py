import pandas as pd
import pytest

from src.data import labelling as lab


def _comments(n=20):
    return pd.DataFrame({"comment_id": [f"c{i:03d}" for i in range(n)], "writer": [f"w{i % 10:02d}" for i in range(n)],
                         "product_type": "kettle", "text": [f"comment number {i}" for i in range(n)],
                         "permission": "yes"})


def _labels(code, values):
    return pd.DataFrame({"comment_id": [f"c{i:03d}" for i in range(len(values))], "labeller": code,
                         "label": values, "note": ""})


def test_templates_have_the_expected_columns():
    assert lab.read("data/labelling/comments_template.csv", lab.COMMENT_COLUMNS).empty
    assert lab.read("data/labelling/labels_template.csv", lab.LABEL_COLUMNS).empty


def test_good_comments_have_no_problems():
    assert lab.check_comments(_comments()) == []


@pytest.mark.parametrize("column, value, expected", [
    ("permission", "", "no signed permission: c003"), ("text", "Comment number 4!", "repeated text: c003, c004"),
    ("text", "", "empty text: c003"), ("comment_id", "c004", "repeated or missing comment_id: c004, c004"),
    ("text", "write to me@example.com", "possible personal details: c003"),
    ("text", "ask u/someone about it", "possible personal details: c003"),
    ("text", "call 020 7946 0958 now", "possible personal details: c003"),
])
def test_comment_problems_are_named(column, value, expected):
    frame = _comments()
    frame.loc[3, column] = value
    assert expected in lab.check_comments(frame)


def test_ordinary_numbers_are_not_personal_details():
    frame = _comments()
    frame.loc[3, "text"] = "Paid 129.99 for the HD9650 in 2024, 5 stars"
    assert lab.check_comments(frame) == []


def test_too_few_writers_and_too_many_comments():
    frame = _comments(40).assign(writer="w01")
    problems = lab.check_comments(frame)
    assert any("40 comments" in p for p in problems) and any("only 1 writers" in p for p in problems)


def test_label_problems():
    labels = _labels("w02", ["positive", "great", "neutral"])
    problems = lab.check_labels(labels, _comments())
    assert "not a valid label: c001" in problems and "labelled by its own writer: c002" in problems


def test_agreement_and_disputes():
    first = _labels("a", ["positive", "negative", "neutral", "positive"])
    second = _labels("b", ["positive", "negative", "neutral", "mixed"])
    result = lab.agreement(first, second)
    assert result["same"] == 0.75 and result["to_settle"] == ["c003"] and 0.6 < result["kappa"] < 0.7
    assert lab.agreement(_labels("a", ["neutral"] * 3), _labels("b", ["neutral"] * 3))["kappa"] is None


def test_command_passes_good_files_and_hides_text(tmp_path, capsys):
    values = ["positive", "neutral", "negative", "mixed"] * 5
    paths = [str(tmp_path / name) for name in ("c.csv", "a.csv", "b.csv")]
    for frame, path in zip((_comments(), _labels("x1", values), _labels("x2", values)), paths):
        frame.to_csv(path, index=False)
    assert lab.main(["--comments", paths[0], "--labels", paths[1], paths[2]]) == 0
    assert lab.main(["--comments", paths[0], "--labels", paths[1], paths[1]]) == 1
    assert "comment number" not in capsys.readouterr().out
