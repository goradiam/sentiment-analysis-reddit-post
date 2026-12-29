# Sample: click-labelled dataset in the MIND schema

> **Note:** everything here is invented. No MIND data is used.

A small click-labelled dataset with MIND's file layout, for learning the labelling step. The data is **synthetic**: real MIND data is not used because of its licence, so the generator makes news and impressions in the same format.

Files:
- `data/news.tsv`: 36 synthetic articles in three categories.
- `data/behaviors.tsv`: 600 impressions, each listing five articles as `newsID-1` (clicked) or `newsID-0` (shown, not clicked).
- `labelled_clicks.tsv`: one row per shown item, with user, article, position, category and the `clicked` label.
- `summary.md`: click-through rate by category and by position.

The labelling step is the part to learn. Each impression is expanded into one row per shown item, so an article that was shown and skipped becomes a 0 instead of being left out. Without those rows you'd only have positives.

Run from the repository root:

```text
python samples/click_labels/build_sample.py
```

The click rule is synthetic. Users prefer one category, and clicks fall with position. The position effect shows up in the summary. The category preference is per user, so it doesn't appear in the category table.

The labelling logic is in `src/data/click_labels.py`. Real MIND files are not in the repo and must not be committed.

## Sources

| What | Source | Note |
|---|---|---|
| File layout | [MIND dataset page](https://msnews.github.io/) | Only the layout is copied |
| MIND licence | Microsoft Research License Terms, linked on that page | Non-commercial research only, no redistribution. Our rule: `docs/LICENCE_RISK_REGISTER.md`, item 2 |
| All rows and click rates in this folder | `build_sample.py` | Invented. They say nothing about real readers |
