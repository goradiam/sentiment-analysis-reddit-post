# Sample: click-labelled dataset in the MIND schema

A small click-labelled dataset with MIND's file layout, for learning the labelling step. The data is **synthetic**: the real MIND download isn't reachable from this environment, so the generator makes news and impressions in the same format.

Files:
- `build_sample.py`: generates the data and labels it.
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

The labelling logic lives in `src/data/click_labels.py`. To label real MIND files, download them from https://msnews.github.io/ under the Microsoft Research licence, then call `load_mind` and `label_behaviors` on their `news.tsv` and `behaviors.tsv`. The licence doesn't allow redistributing the data, so don't commit it.
