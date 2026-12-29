"""Do the planted-jump and neighbour checks still hold without the misdirected views?

    python -m samples.validation.recheck_misdirected

Both checks first ran with every view of the main titles. "ASML" and "Philips Lighting" led to other
articles for part of that time (see `redirect_targets.py`). This runs them again without those months.
The rules, topics, neighbours and limits are the same, and still only the main titles count, so any
difference comes from the correction. The first results stay as recorded.
"""
from __future__ import annotations

import json

import pandas as pd

from samples.validation import neighbours, planted_jumps
from samples.validation.pageview_comparison import HERE
from samples.validation.pageview_trends import RAW, rows, without_misdirected

RESULT = HERE / "recheck_misdirected_result.json"


def differences(before: list[dict], after: list[dict], name: str) -> list[dict]:
    """The rows that changed, first and now, matched on the column that names the topic."""
    first = {row[name]: row for row in before}
    return [{"topic": row[name], "first": first[row[name]], "now": row} for row in after if row != first[row[name]]]


def recheck() -> dict:
    raw = without_misdirected(json.loads(RAW.read_text(encoding="utf-8")))
    chosen, views = (json.loads(path.read_text(encoding="utf-8")) for path in (neighbours.CHOSEN, neighbours.VIEWS))
    return {"planted_jumps": planted_jumps.run(pd.DataFrame(rows(raw))),
            "neighbours": neighbours.report(chosen, views, raw["user"])}


def main() -> None:
    result = recheck()
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for check, module, name in (("planted_jumps", planted_jumps, "keyword"), ("neighbours", neighbours, "topic")):
        before = json.loads(module.RESULT.read_text(encoding="utf-8"))
        changed = differences(before, result[check], name)
        print(check, "| topics that changed:", len(changed), "of", len(before))
        for row in changed:
            for when in ("first", "now"):
                print("  ", row["topic"], when, {k: v for k, v in row[when].items() if k not in ("changes", name)})


if __name__ == "__main__":
    main()
