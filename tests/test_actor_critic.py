from src.models.actor_critic import CANDIDATE_SPECS, choose_best, run_candidates


def test_candidate_specs_cover_four_tfidf_settings():
    assert len(CANDIDATE_SPECS) == 4
    assert {tuple(spec["ngram_range"]) for spec in CANDIDATE_SPECS} == {(1, 1), (1, 2), (1, 3)}


def test_choose_best_prefers_verdict_then_macro_f1():
    runs = [
        {"verdict": "satisfactory_with_caveats", "macro_f1": 0.9, "spec": "a"},
        {"verdict": "fully_satisfactory", "macro_f1": 0.5, "spec": "b"},
        {"verdict": "fully_satisfactory", "macro_f1": 0.7, "spec": "c"},
    ]
    assert choose_best(runs)["spec"] == "c"


def test_choose_best_keeps_the_first_of_equal_runs():
    runs = [
        {"verdict": "satisfactory_with_caveats", "macro_f1": 0.8, "spec": "first"},
        {"verdict": "satisfactory_with_caveats", "macro_f1": 0.8, "spec": "second"},
    ]
    assert choose_best(runs)["spec"] == "first"


def test_run_candidates_on_static_data_is_deterministic_and_audited():
    from src.data.ingestion import static_frame

    first = run_candidates(static_frame(), permutations=3)
    second = run_candidates(static_frame(), permutations=3)
    assert [run["macro_f1"] for run in first] == [run["macro_f1"] for run in second]
    assert len(first) == len(CANDIDATE_SPECS)
    for run in first:
        assert "verdict" in run and "p_value" in run
        assert run["verdict"] in ("not_satisfactory", "satisfactory_with_caveats", "fully_satisfactory")
