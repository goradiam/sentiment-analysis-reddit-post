"""CI gate: fail the build when the critic verdict is below a minimum.

Reads the audit record written by training (artifacts/audit.json) and compares its verdict
with the minimum allowed. The verdict order is defined in critic.VERDICTS, worst first.

Run from the repository root:
    python -m src.models.gate --audit artifacts/audit.json --minimum satisfactory_with_caveats
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

from src.models.critic import VERDICTS


class VerdictTooLow(RuntimeError):
    """Raised when the audited verdict is below the required minimum."""


def read_verdict(audit_path: str | Path) -> str:
    """Return the verdict recorded in an audit file. Raises if it is missing or unknown."""
    record = json.loads(Path(audit_path).read_text(encoding="utf-8"))
    verdict = record.get("verdict")
    if verdict not in VERDICTS:
        raise ValueError(f"audit {audit_path} has no known verdict: {verdict!r}")
    return verdict


def check_verdict(verdict: str, minimum: str) -> None:
    """Raise VerdictTooLow if `verdict` ranks below `minimum`."""
    if minimum not in VERDICTS:
        raise ValueError(f"unknown minimum verdict: {minimum!r}")
    rank = {name: index for index, name in enumerate(VERDICTS)}
    if rank[verdict] < rank[minimum]:
        raise VerdictTooLow(f"verdict {verdict!r} is below the required minimum {minimum!r}")


def main() -> int:
    """Command-line entry point. Returns 0 when the gate passes, 1 when it fails."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", default="artifacts/audit.json")
    parser.add_argument("--minimum", default="satisfactory_with_caveats", choices=VERDICTS)
    args = parser.parse_args()
    verdict = read_verdict(args.audit)
    try:
        check_verdict(verdict, args.minimum)
    except VerdictTooLow as error:
        print(f"GATE FAILED: {error}", file=sys.stderr)
        return 1
    print(f"gate passed: verdict {verdict!r} meets minimum {args.minimum!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
