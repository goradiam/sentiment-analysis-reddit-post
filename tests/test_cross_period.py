from src.data.ingestion import static_frame
from src.models.critic import VERDICTS, PLACEBO_SEEDS
from src.models.evaluate import cross_period_check, split_by_date


def test_split_is_chronological_and_covers_every_row():
    frame = static_frame()
    first, second = split_by_date(frame)
    assert len(first) + len(second) == len(frame)
    assert first["created_at"].max() <= second["created_at"].min()


def test_both_directions_are_audited_with_seeded_placebo():
    result = cross_period_check(static_frame())
    for key in ("train_first_test_second", "train_second_test_first"):
        assert result[key]["verdict"] in VERDICTS
        assert result[key]["placebo"]["seeds"] == len(PLACEBO_SEEDS)
        assert result[key]["train_rows"] + result[key]["test_rows"] == 24
    assert result["first_half"]["dates"][1] <= result["second_half"]["dates"][0]
