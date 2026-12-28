import json

import numpy as np
import pandas as pd

from samples.validation import planted_jumps as pj


def _noisy(seed=1):
    months = [f"{y}-{m:02d}" for y in range(2020, 2027) for m in range(1, 13)][4:83]
    return pd.Series(np.exp(np.random.default_rng(seed).normal(0, 0.1, len(months))), index=months)


def test_score_recovers_a_planted_jump():
    flat = np.full(30, 7.0)
    assert np.allclose(pj.scores(flat, 1), 0) and np.allclose(np.exp(pj.scores(flat, 6, 1.5)), 1.5)


def test_big_jumps_are_found_and_small_ones_are_not():
    result = pj.check(_noisy(), 1)
    assert result["found"]["2.0"] == 1.0 and result["found"]["1.1"] < 0.8 and result["false_alarms"] < 0.2


def test_test_stretches_do_not_reach_back_before_the_split():
    assert pj.check(_noisy(), 1)["test_stretches"] == 35 and pj.check(_noisy(), 6)["test_stretches"] == 30


def test_saved_jump_result_matches_a_fresh_run():
    assert pj.run(pd.DataFrame(pj.saved_rows(with_redirects=False))) == json.loads(pj.RESULT.read_text(encoding="utf-8"))
