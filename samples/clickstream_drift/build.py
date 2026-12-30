"""Sample CLI: keyword table and drift summary from Wikipedia clickstream dumps.

The logic lives in src/monitoring/clickstream_drift.py. Keywords are mapped to Wikipedia
page titles in terms.tsv. Dumps are not in the repository; put them in --dumps-dir.

Run from the repository root:
    python samples/clickstream_drift/build.py --dumps-dir data/clickstream
"""
from __future__ import annotations
import argparse
import csv
import json
import logging
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from samples.validation import subject  # noqa: E402
from src.data.title_periods import PERIODS, load_overrides, period_terms  # noqa: E402
from src.monitoring.clickstream_drift import (  # noqa: E402
    drift_report, load_terms, read_month, title_map,
)

# Sampling months only. The blind month is 2026-08 (docs/BLIND_MONTH_TEST_PLAN.md); 2026-03 is retired and unused.
DEFAULT_MONTHS = ["2018-08", "2024-08"]


def write_keyword_table(path: Path, terms, months: list[str], data) -> None:
    header = ["keyword", "group", "wikipedia_titles"]
    for month in months:
        header += [f"inbound_{month.replace('-', '_')}", f"outbound_{month.replace('-', '_')}"]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        ordered = sorted(terms, key=lambda t: -data[months[-1]].inbound.get(t[0], 0))
        for keyword, titles, group in ordered:
            row = [keyword, group, "|".join(titles)]
            for month in months:
                row += [data[month].inbound.get(keyword, 0), data[month].outbound.get(keyword, 0)]
            writer.writerow(row)
        totals = ["TOTAL_ALL_CLICKS", "", ""]
        for month in months:
            totals += [data[month].total, ""]
        writer.writerow(totals)


def write_summary(path: Path, report: dict, name: str = "Philips") -> None:
    months = report["months"]
    lines = ["# Clickstream drift summary", "",
             f"Inbound clicks per million total clicks in each month, for the {name} keyword set.", "",
             "| keyword | " + " | ".join(months) + " |",
             "|---|" + "---:|" * len(months)]
    for row in report["per_million_inbound"]:
        values = " | ".join(f"{row['per_million_inbound'][m]:.1f}" for m in months)
        lines.append(f"| {row['keyword']} | {values} |")
    lines += ["", "## Term-mix drift", "",
              "TVD and JSD compare each month's share of keyword traffic. 0 means identical mixes.", "",
              "| comparison | TVD | JSD |", "|---|---:|---:|"]
    for name, metrics in report["pairs"].items():
        lines.append(f"| {name} | {metrics['total_variation']:.3f} | {metrics['jensen_shannon']:.4f} |")
    lines += ["", "## Data quality", ""]
    for month, count in report["skipped_lines"].items():
        lines.append(f"- {month}: {count} lines skipped")
    for month, titles in report["unmatched_titles"].items():
        lines.append(f"- {month}: {len(titles)} mapped titles not found, e.g. {', '.join(titles[:5])}")
    lines += ["", "Caveat: clickstream keeps only links with enough traffic, and page titles change. "
              "A zero can be a missing title, not a real drop. Check the title mapping first."]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--dumps-dir", default="data/clickstream")
    parser.add_argument("--out-dir", default=str(subject.FOLDER if subject.CHOSEN else HERE))
    parser.add_argument("--months", nargs="+", default=DEFAULT_MONTHS)
    args = parser.parse_args()
    terms = load_terms(subject.TERMS)
    overrides = load_overrides(subject.OVERRIDES) if subject.OVERRIDES.exists() else []
    name = subject.FOLDER.name if subject.CHOSEN else "Philips"
    table = "clickstream_keywords.tsv" if subject.CHOSEN else "philips_keywords.tsv"
    terms_by_month = {}
    data = {}
    for month in args.months:
        # Months in the title map use their own titles; other months use terms.tsv.
        month_terms = period_terms(terms, overrides, month) if month in PERIODS else terms
        terms_by_month[month] = month_terms
        path = Path(args.dumps_dir) / f"clickstream-enwiki-{month}.tsv.gz"
        data[month] = read_month(path, title_map(month_terms), month=month)
        print(f"{month}: total clicks {data[month].total:,}")
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_keyword_table(out / table, terms, args.months, data)
    report = drift_report(terms, args.months, data, terms_by_month)
    (out / "drift_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_summary(out / "drift_summary.md", report, name)
    print(f"wrote {out / table}, drift_summary.md, drift_metrics.json")


if __name__ == "__main__":
    main()
