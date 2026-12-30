# A model for the quality check to judge (sample only)

The quality check comes from the actor and critic idea in the Netflix blog (`docs/BLOG_SOURCES.md`).
`main` has the training step and the gate, but no data to feed them. This sample feeds them the 24
**invented** posts in `tests/fixtures/made_up_posts.csv`. Its figures say nothing about real opinion.

This stays on its own branch. It is not to be merged into `main`.

## Run

```bash
python -m src.models.train --input tests/fixtures/made_up_posts.csv --output artifacts/model.joblib
python -m src.models.gate --audit artifacts/audit.json --minimum satisfactory_with_caveats
```

## Result on 2026-12-30

Verdict `satisfactory_with_caveats`, so the gate **passes** at its default minimum, although:

| Check | Result |
|---|---|
| Beats guessing the most common class | Yes |
| Beats shuffled labels | Yes |
| Beats the free word list | **No** (accuracy 0.61 against 0.63) |
| Finds most negative posts | **No** |
| Enough posts, overall and per class | **No** |

So the default minimum lets through a model that a free word list beats. Before real use, either require
`fully_satisfactory`, or make "beats the word list" a check that must pass. Nothing was changed here.

## When real data exists

Give `--input` a CSV with `text` and `sentiment` columns. Wikipedia views and edits cannot supply these:
they count attention and have no labels. The `sentiment` branch lists what real labels must meet.
