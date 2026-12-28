# Sentiment model review

> This reviews the classroom version, now on the [`learning`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/learning) branch. The posts, dashboard tabs and `samples/sentiment_review/` files it names are there, not on `main`. It is kept here because it explains why `main` has no sentiment feature.

Reviewed 2026-12-28.

> **Update, same day: findings 3, 5 and 6 and part of 1 and 4 are fixed.** The text below describes the code as it was reviewed, and its line numbers refer to that version.
>
> - Accuracy now comes from repeated cross-validation with a range: 61% (42% to 78%). The saved model uses all posts.
> - The gate compares the model with shuffled labels directly. On random labels it passes 12 of 200 runs (6%), down from about 1 in 4.
> - VADER is the baseline to beat (62%). The model does not beat it, and the audit says so.
> - The dashboard shows predictions made on unseen posts, accepts posts without labels, and marks the drift charts as teaching only.
> - The API and dashboard warn when the model knows fewer than half of the words.
>
> **Not fixed, because they need real data:** missed complaints, negation and questions, and meaningless confidence.

 Numbers come from `python -m samples.sentiment_review.run` (output in `samples/sentiment_review/results.json`), unless marked otherwise.

## Verdict

**The pipeline works as a teaching demo. The model is not usable for judging real Reddit posts, and its headline 83% accuracy should not be quoted.** The limit is the data: 24 invented posts. A different algorithm would not fix that.

| Question | Answer |
|---|---|
| Does it learn anything? | Yes, a little. 62% accuracy in cross-validation, against 33% typical for shuffled labels (p about 0.01) |
| Is 83% its real accuracy? | No. It is 5 right out of 6, on a favourable split |
| Does it spot complaints? | Poorly. It finds about half of the negative posts |
| Does its confidence mean anything? | No. It is 38% when right and 38% when wrong |
| Is it better than a free word list? | Not shown. VADER, with no training, gets 15 of 24 (62.5%) on the same posts |

## Findings, most serious first

### 1. The 83% comes from six posts

Training holds out 6 posts with seed 42 (`src/models/train.py:24`). Over 200 other split seeds, accuracy ranges from 33% to 83% (5th to 95th percentile) with a median of 67%. Only 18% of the splits score as well as seed 42 on macro F1. With 6 test posts, the margin of error is about 30 points either way.

### 2. It misses complaints, which are what the project wants to find

Cross-validated predictions, as a share of each true class:

| True class | Called negative | Called neutral | Called positive |
|---|---|---|---|
| Negative | **52%** | 20% | 28% |
| Neutral | 25% | **38%** | 37% |
| Positive | 7% | 4% | **89%** |

The model leans positive. More than a quarter of the complaints are reported as praise.

### 3. The CI gate lets a meaningless model through

With labels shuffled at random, the gate still passed **51 of 200** runs (about 1 in 4). It compares one score on 6 posts with an average placebo and asks for a gap of only 0.10. In the real setup, 32 of 200 split seeds fail the gate, so passing depends partly on the seed. A green CI run is not evidence of quality.

### 4. It does not know most words

In cross-validation, 48% of the words in a new post were never seen in training. Unknown words are ignored silently, and the API still returns a label.

On 16 sentences written for this review (`probes.csv`), it got **4 right**. These are illustrations, not a benchmark, and the expected labels are the reviewer's.

| Text | Predicted | Why |
|---|---|---|
| "The airfryer is not easy to clean." | positive | "not" does not cancel "easy to clean" |
| "Is the airfryer easy to clean?" | positive | The question mark is dropped, so it reads as praise |
| "Terrible battery life and awful customer service." | positive | Knows 1 of its 7 words |
| "Total waste of money." | neutral | Knows none of its words |

VADER got 11 of the same 16.

### 5. The dashboard can mislead

- **"Positive share" and "Negative share" count the hand-made labels, not predictions** (`app.py:78`). The dashboard stops if there is no label column, so it cannot analyse new posts.
- **"Avg. confidence" (47%) includes the posts the model was trained on**, where it is always right. On unseen posts it is 38%, close to the 33% of a three-way guess.
- **"Model drift" mostly compares predictions on training posts** (`app.py:67`), and both drift charts compare 12 posts with 12. Neither can show real drift.
- The evaluation tab shows accuracy to one decimal place without the range from finding 1. It does show that there are only 6 holdout rows.

### 6. Smaller issues

| Where | Issue |
|---|---|
| `src/models/train.py:28` | The saved model is trained on 18 of the 24 posts and is never refitted on all of them |
| `configs/*.yaml` | Not read by any code. `config.yaml` lists hashtags as model text, but the model ignores them |
| `api/routes.py:17` | The error says to run `make demo && make train`, but there is no Makefile |
| `api/routes.py:18` | The model file is reloaded from disk on every request |
| `src/models/actor_critic.py:67` | Picks the best settings using the same 6 posts it reports on, so its score is flattering |
| README, "Data source" | Calls the posts "realistic". They are invented, with one clear opinion each and no slang, typos or replies |

## What the numbers can and cannot support

**Can:** the code runs end to end, results repeat with a fixed seed, and there is some signal above chance within these 24 posts.

**Cannot:** any statement about accuracy on real posts, about how people feel about Philips, about sentiment changing over time, or about one model setting being better than another.

## Data needed

Labels must be made for this task. The Wikipedia counts measure attention, not feeling, so they cannot supply them.

| Test posts | Margin of error at 80% accuracy |
|---|---|
| 6 (now) | about 30 points |
| 100 | 8 points |
| 200 | 5.5 points |
| 400 | 4 points |

**Suggested first target: 600 real posts.** Keep 300 as a locked test set, about 100 per class, and use 300 for training. Then:

1. Write labelling rules first, covering mixed posts, questions and sarcasm.
2. Have two people label at least 100 of the same posts. If they often disagree, fix the rules before labelling more.
3. Split by thread or author, so near-copies do not land on both sides.
4. Settle permission first. Reddit's terms on collecting posts and training models on them were **not checked in this review**, and must be before any collection.

## Recommended order

1. **Make the current numbers honest** (no new data needed): report repeated cross-validation with a range, tighten the gate, correct the dashboard cards, and warn when most words are unknown.
2. **Add VADER as the baseline to beat.** It is MIT-licensed (`docs/SENTIMENT_LEXICONS.md`) and needs no training. If a trained model cannot beat it, use VADER.
3. **Get real labelled posts**, after checking the terms.
4. **Only then try a larger model**, such as the DistilBERT listed in the config.

## Limits of this review

- Everything rests on the same 24 posts, so the 62% is uncertain too.
- The VADER comparison was a one-off run with the `vaderSentiment` package and its standard cut-offs (0.05 either side of zero). It is not in `results.json`. The baseline now in `src/models/baseline.py` gives the same 15 of 24.
- The dashboard findings come from reading the code, not from using the app.
