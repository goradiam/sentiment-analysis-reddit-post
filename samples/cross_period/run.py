"""Sample CLI for the cross-period check. The logic lives in src/models/evaluate.py.

Run from the repository root:
    PYTHONPATH=. python samples/cross_period/run.py --output reports/cross_period.json
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from src.data.ingestion import static_frame
from src.models.evaluate import cross_period_check


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/cross_period.json")
    args = parser.parse_args()
    result = cross_period_check(static_frame())
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    for key in ("train_first_test_second", "train_second_test_first"):
        r = result[key]
        print(f"{key}: acc={r['accuracy']:.2f} macro_f1={r['macro_f1']:.2f} "
              f"placebo={r['placebo']['mean']:.2f}±{r['placebo']['sd']:.2f} verdict={r['verdict']}")
    print("drifted text features:", result["drifted_features"] or "none")


if __name__ == "__main__":
    main()
