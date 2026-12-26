import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from samples.cross_period.run import PLACEBO_SEEDS, run  # noqa: E402
from src.data.ingestion import static_frame  # noqa: E402
from src.models.critic import VERDICTS  # noqa: E402


def test_both_directions_are_audited_and_halves_are_disjoint():
    result = run(static_frame())
    for key in ("train_first_test_second", "train_second_test_first"):
        assert result[key]["verdict"] in VERDICTS
        assert result[key]["placebo_seeds"] == len(PLACEBO_SEEDS)
        assert result[key]["train_rows"] + result[key]["test_rows"] == 24
    assert result["first_half"]["dates"][1] < result["second_half"]["dates"][0]
