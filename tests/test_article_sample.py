import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "samples" / "article_pipeline"))

from src.models.actor_critic import CANDIDATE_SPECS, choose_best, run_candidates  # noqa: E402
from src.data.ingestion import demo_frame  # noqa: E402
from src.models.critic import VERDICTS  # noqa: E402


def test_sample_loop_audits_every_candidate():
    runs = run_candidates(demo_frame(), permutations=3)
    assert len(runs) == len(CANDIDATE_SPECS)
    assert all(run["verdict"] in VERDICTS for run in runs)


def test_best_run_prefers_higher_verdict():
    runs = [
        {"verdict": "satisfactory_with_caveats", "macro_f1": 0.9, "spec": {}},
        {"verdict": "fully_satisfactory", "macro_f1": 0.5, "spec": {"x": 1}},
    ]
    assert choose_best(runs)["verdict"] == "fully_satisfactory"
