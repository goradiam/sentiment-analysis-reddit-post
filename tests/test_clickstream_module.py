import gzip

import pytest

from src.monitoring.clickstream_drift import (
    ClickstreamError, count_clicks, drift_report, load_terms, read_month, title_map,
)
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = ROOT / "samples" / "clickstream_drift" / "terms.tsv"
MAP = {"Philips": "Philips", "Philips_(company)": "Philips", "ASML_Holding": "ASML", "ASML": "ASML"}
ROWS = [
    "Philips\tASML_Holding\tlink\t10",
    "other\tPhilips\texternal\t30",
    "Main_Page\tASML\tlink\t20",
    "bad line",
    "x\tPhilips\tlink\tnot_a_number",
    "x\tPhilips\tlink\t-4",
]


def test_skipped_lines_are_counted_not_hidden():
    counts = count_clicks(ROWS, MAP, month="t")
    assert counts.report.malformed_lines == 1
    assert counts.report.bad_counts == 2
    assert counts.inbound == {"ASML": 10 + 20, "Philips": 30}
    assert counts.total == 60


def test_read_month_rejects_missing_file(tmp_path):
    with pytest.raises(ClickstreamError, match="not found"):
        read_month(tmp_path / "nope.tsv.gz", MAP)


def test_read_month_rejects_too_many_bad_lines(tmp_path):
    path = tmp_path / "bad.tsv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write("\n".join(["junk"] * 5 + ["Philips\tASML\tlink\t1"]) + "\n")
    with pytest.raises(ClickstreamError, match="skipped"):
        read_month(path, MAP)


def test_read_month_rejects_empty_dump(tmp_path):
    path = tmp_path / "empty.tsv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write("")
    with pytest.raises(ClickstreamError, match="no click rows"):
        read_month(path, MAP)


def test_terms_reject_title_shared_by_two_keywords(tmp_path):
    path = tmp_path / "terms.tsv"
    path.write_text("A\tX|Y\tg\nB\tX\tg\n", encoding="utf-8")
    with pytest.raises(ClickstreamError, match="mapped to both"):
        load_terms(path)


def test_terms_reject_wrong_column_count(tmp_path):
    path = tmp_path / "terms.tsv"
    path.write_text("A\tX\n", encoding="utf-8")
    with pytest.raises(ClickstreamError, match="3 columns"):
        load_terms(path)


def test_report_lists_unmatched_titles():
    terms = load_terms(TERMS)
    counts = {"m": count_clicks(["Philips\tASML\tlink\t5"], title_map(terms), month="m")}
    report = drift_report(terms, ["m"], counts)
    assert "Philips_Lighting" in report["unmatched_titles"]["m"]
    assert report["skipped_lines"]["m"] == 0
