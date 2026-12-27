"""Command-line entry point for the actor-critic sample.

The loop lives in src/models/actor_critic.py. This script runs it on the bundled static
dataset and writes the full record (best run plus every run) to a JSON file.

Run from the repository root:
    PYTHONPATH=. python samples/article_pipeline/run_sample.py --output reports/sample_runs.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.data.ingestion import static_frame
from src.models.actor_critic import choose_best, run_candidates


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/sample_runs.json")
    args = parser.parse_args()
    runs = run_candidates(static_frame())
    best = choose_best(runs)
    record = {"best": best, "runs": runs}
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(record, indent=2), encoding="utf-8")
    for run in runs:
        print(f"{run['spec']}  macro_f1={run['macro_f1']:.3f}  placebo={run['placebo_macro_f1']:.3f}  {run['verdict']}")
    print(f"best: {best['spec']} -> {best['verdict']}")


if __name__ == "__main__":
    main()
