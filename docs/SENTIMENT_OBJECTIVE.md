# The sentiment objective

This branch holds the sentiment goal: telling whether people are pleased or not, from text. **It is on hold, and must not be merged into `main` until real labelled comments exist.**

## Why it waits

The only labelled posts are 24 invented ones, so no F1 score from them can be trusted. Reddit posts may not be used, and collecting comments by hand is not possible at the moment.

## When it may go into `main`

All of these must be true:

1. There are at least 300 real comments that we have permission to use.
2. Two people labelled them separately, with an agreement (kappa) of at least 0.70. Rules: `LABELLING_RULES.md`.
3. A model was trained on data we are allowed to use (`SENTIMENT_DATA_OPTIONS.md`), was scored once on those comments, and beat the free word list (VADER).
4. The owner approves the merge.

## What to do when the comments exist

1. Merge `main` into this branch, so that it is up to date.
2. Check the labels: `python -m src.data.labelling --help`.
3. Train, score once and record the result.
4. Merge into `main` if the four conditions hold.

## What is here

| File | What it is for |
|---|---|
| `LABELLING_RULES.md` | How to collect and label the comments |
| `data/labelling/` | Blank templates. Real comments stay out of git |
| `src/data/labelling.py` | Checks the labels and the agreement |
| `SENTIMENT_DATA_OPTIONS.md` | Training data we may use, and data we may not |
| `SENTIMENT_LEXICONS.md` | Word lists and their licences |
| `SENTIMENT_MODEL_REVIEW.md` | Why the demo model is not good enough |

The classroom demo with invented posts is on the `learning` branch.
