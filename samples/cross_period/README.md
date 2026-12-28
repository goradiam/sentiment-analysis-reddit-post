# Sample: cross-period check

Trains the sentiment baseline on one half of the labelled posts and tests it on the other half, then swaps the halves. Halves are split by date, the same split the dashboard uses.

For each direction the run reports:
- accuracy and macro F1 on the held-out half
- a placebo check: the same model trained on shuffled labels, averaged over 20 seeds, with its standard deviation
- the critic verdict from `src/models/critic.py`
- the predicted sentiment mix on the test half

It also reports which text-shape features drift between the two halves (Kolmogorov-Smirnov test).

Run from the repository root:

```text
PYTHONPATH=. python samples/cross_period/run.py --output reports/cross_period.json
```

The logic lives in `src/models/evaluate.py` (`cross_period_check`) and the placebo averaging in `src/models/critic.py` (`placebo_summary`). Training and CI use a stricter check, `review_cross_validated`. This sample keeps the older holdout rule, which random labels can pass, so do not read its verdict as proof of quality.

Limits:
- The dataset has 24 labelled posts, so each test half has 12. Results vary a lot with the split.
- A single placebo shuffle is unstable at this size, so the placebo is averaged over 20 shuffles and its spread is reported.
