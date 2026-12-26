# Sample: clickstream drift for Philips-related pages

Tracks how traffic to Philips-related Wikipedia pages changes between months, using the monthly clickstream dumps.

Files:
- `terms.tsv`: each keyword, the Wikipedia titles it maps to, and its group. Titles change over time (for example `ASML` vs `ASML_Holding`, `Philips_Lighting` vs `Signify_N.V.`), so check this mapping before reading a zero as a real drop.
- `build.py`: counts inbound and outbound clicks per keyword and month, then writes the outputs below.
- `philips_keywords.tsv`: counts for 2018-08, 2024-08 and 2026-03, sorted by 2026-03 inbound clicks, with a final `TOTAL_ALL_CLICKS` row.
- `drift_summary.md` and `drift_metrics.json`: inbound clicks per million total clicks, plus total variation (TVD) and Jensen-Shannon divergence (JSD) between months.

Run from the repository root after downloading the dumps (about 350-500 MB each, not committed):

```text
mkdir -p data/clickstream
# download clickstream-enwiki-2018-08.tsv.gz, clickstream-enwiki-2024-08.tsv.gz and
# clickstream-enwiki-2026-03.tsv.gz from https://dumps.wikimedia.org/other/clickstream/
python samples/clickstream_drift/build.py --dumps-dir data/clickstream
```

Interpretation limits: clickstream shows where readers go, not what people think of the company, so these numbers are attention data, not sentiment. Only links with enough traffic are included.
