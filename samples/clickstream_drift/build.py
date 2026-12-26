"""Build a keyword table and drift summary from Wikipedia clickstream dumps.

Sample use case: track how the share of traffic to Philips-related Wikipedia pages
changes between months. Keywords are mapped to Wikipedia page titles in terms.tsv.
Clickstream rows are (prev, curr, type, n): inbound counts rows where curr is the
page, outbound counts rows where prev is the page.

The dumps are not part of the repository. Download them from
https://dumps.wikimedia.org/other/clickstream/YYYY-MM/clickstream-enwiki-YYYY-MM.tsv.gz
and place them in --dumps-dir (default data/clickstream/).

Run from the repository root:
    python samples/clickstream_drift/build.py --dumps-dir data/clickstream
"""
from __future__ import annotations
import argparse
import csv
import gzip
import json
import math
from collections.abc import Iterable
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_MONTHS = ["2018-08", "2024-08", "2026-03"]


def load_terms(path: Path) -> list[tuple[str, list[str], str]]:
    """Read terms.tsv: keyword, pipe-separated Wikipedia titles, group."""
    terms = []
    with path.open(encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if not row:
                continue
            keyword, titles, group = row
            terms.append((keyword, titles.split("|"), group))
    return terms


def count_clicks(lines: Iterable[str], title_to_keyword: dict[str, str]) -> dict:
    """Return total clicks and per-keyword inbound and outbound counts."""
    total = 0
    inbound: dict[str, int] = {}
    outbound: dict[str, int] = {}
    for line in lines:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 4:
            continue
        prev, curr, _, n = parts
        clicks = int(n)
        total += clicks
        if curr in title_to_keyword:
            key = title_to_keyword[curr]
            inbound[key] = inbound.get(key, 0) + clicks
        if prev in title_to_keyword:
            key = title_to_keyword[prev]
            outbound[key] = outbound.get(key, 0) + clicks
    return {"total": total, "inbound": inbound, "outbound": outbound}


def read_month(path: Path, title_to_keyword: dict[str, str]) -> dict:
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        return count_clicks(fh, title_to_keyword)


def inbound_shares(counts: dict, keywords: list[str]) -> dict[str, float]:
    """Each keyword's share of the month's inbound keyword traffic."""
    denom = sum(counts["inbound"].get(k, 0) for k in keywords) or 1
    return {k: counts["inbound"].get(k, 0) / denom for k in keywords}


def total_variation(p: dict[str, float], q: dict[str, float]) -> float:
    return 0.5 * sum(abs(p[k] - q[k]) for k in p)


def jensen_shannon(p: dict[str, float], q: dict[str, float]) -> float:
    mix = {k: (p[k] + q[k]) / 2 for k in p}

    def kl(a: dict[str, float], b: dict[str, float]) -> float:
        return sum(a[k] * math.log2(a[k] / b[k]) for k in a if a[k] > 0 and b[k] > 0)

    return 0.5 * kl(p, mix) + 0.5 * kl(q, mix)


def per_million(counts: dict, keyword: str) -> float:
    return counts["inbound"].get(keyword, 0) / counts["total"] * 1e6 if counts["total"] else 0.0


def month_column(month: str) -> str:
    return month.replace("-", "_")


def write_keyword_table(path: Path, terms, months: list[str], data: dict[str, dict]) -> None:
    header = ["keyword", "group", "wikipedia_titles"]
    for month in months:
        header += [f"inbound_{month_column(month)}", f"outbound_{month_column(month)}"]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        ordered = sorted(terms, key=lambda t: -data[months[-1]]["inbound"].get(t[0], 0))
        for keyword, titles, group in ordered:
            row = [keyword, group, "|".join(titles)]
            for month in months:
                row += [data[month]["inbound"].get(keyword, 0), data[month]["outbound"].get(keyword, 0)]
            writer.writerow(row)
        totals = ["TOTAL_ALL_CLICKS", "", ""]
        for month in months:
            totals += [data[month]["total"], ""]
        writer.writerow(totals)


def drift_report(terms, months: list[str], data: dict[str, dict]) -> dict:
    keywords = [t[0] for t in terms]
    shares = {m: inbound_shares(data[m], keywords) for m in months}
    pairs = {}
    for i, a in enumerate(months):
        for b in months[i + 1:]:
            pairs[f"{a}_vs_{b}"] = {
                "total_variation": round(total_variation(shares[a], shares[b]), 4),
                "jensen_shannon": round(jensen_shannon(shares[a], shares[b]), 4),
            }
    movers = []
    for keyword in keywords:
        rates = {m: round(per_million(data[m], keyword), 2) for m in months}
        movers.append({"keyword": keyword, "per_million_inbound": rates})
    movers.sort(key=lambda r: -abs(r["per_million_inbound"][months[-1]] - r["per_million_inbound"][months[0]]))
    return {"months": months, "pairs": pairs, "per_million_inbound": movers,
            "total_clicks": {m: data[m]["total"] for m in months}}


def write_summary(path: Path, report: dict) -> None:
    months = report["months"]
    lines = ["# Clickstream drift summary", "",
             "Inbound clicks per million total clicks in each month, for the Philips keyword set.", "",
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
    lines += ["", "Caveat: clickstream keeps only links with enough traffic, and page titles change. "
              "A zero can be a missing title, not a real drop. Check the title mapping first."]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dumps-dir", default="data/clickstream")
    parser.add_argument("--out-dir", default=str(HERE))
    parser.add_argument("--months", nargs="+", default=DEFAULT_MONTHS)
    args = parser.parse_args()
    terms = load_terms(HERE / "terms.tsv")
    title_to_keyword = {title: keyword for keyword, titles, _ in terms for title in titles}
    data = {}
    for month in args.months:
        path = Path(args.dumps_dir) / f"clickstream-enwiki-{month}.tsv.gz"
        data[month] = read_month(path, title_to_keyword)
        print(f"{month}: total clicks {data[month]['total']:,}")
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_keyword_table(out / "philips_keywords.tsv", terms, args.months, data)
    report = drift_report(terms, args.months, data)
    (out / "drift_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_summary(out / "drift_summary.md", report)
    print(f"wrote {out / 'philips_keywords.tsv'}, drift_summary.md, drift_metrics.json")


if __name__ == "__main__":
    main()
