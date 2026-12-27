import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "samples" / "clickstream_drift"))

import build  # noqa: E402
from src.monitoring import clickstream_drift as cd  # noqa: E402

ROWS = [
    "Philips\tASML_Holding\tlink\t10",
    "other-search\tPhilips\texternal\t30",
    "Philips_(company)\tEindhoven\tlink\t5",
    "Main_Page\tASML\tlink\t20",
    "bad line",
    "Unrelated\tOther\tlink\t1000",
]
MAP = {"Philips": "Philips", "Philips_(company)": "Philips", "ASML_Holding": "ASML",
       "ASML": "ASML", "Eindhoven": "Eindhoven"}


def test_count_clicks_inbound_outbound_and_total():
    counts = cd.count_clicks(ROWS, MAP)
    assert counts.total == 10 + 30 + 5 + 20 + 1000
    assert counts.inbound == {"ASML": 30, "Philips": 30, "Eindhoven": 5}
    assert counts.outbound == {"Philips": 15}


def test_read_month_reads_gzip(tmp_path):
    path = tmp_path / "clickstream-enwiki-2000-01.tsv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        clean = [r for r in ROWS if r != "bad line"] * 3
        fh.write("\n".join(clean) + "\n")
    counts = cd.read_month(path, MAP)
    assert counts.inbound["ASML"] == 90


def test_identical_mixes_have_zero_drift():
    p = {"a": 0.5, "b": 0.5}
    assert cd.total_variation(p, p) == 0
    assert cd.jensen_shannon(p, p) == 0


def test_disjoint_mixes_have_maximum_drift():
    p = {"a": 1.0, "b": 0.0}
    q = {"a": 0.0, "b": 1.0}
    assert cd.total_variation(p, q) == 1.0
    assert abs(cd.jensen_shannon(p, q) - 1.0) < 1e-9


def test_terms_file_loads_and_maps_titles():
    terms = build.load_terms(build.HERE / "terms.tsv")
    titles = {t for _, ts, _ in terms for t in ts}
    assert "Philips_Electronics" in titles and "Philips_(company)" not in titles
    assert "ASML" in titles and "Philips_Lighting" in titles
