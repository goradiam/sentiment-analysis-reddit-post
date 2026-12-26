# Article sample: actor-critic loop for model runs

Sample code inspired by the Netflix write-up on an agentic workflow for observational causal inference (InfoQ, 18 Aug 2026). It keeps the article's structure and drops the LLM.

- **Actor:** proposes four TF-IDF settings (unigrams vs bigrams, two vocabulary sizes) and fits a logistic regression for each.
- **Critic:** audits every run with the placebo check (shuffled labels) and the verdict rules in `src/models/critic.py`.
- **Selection:** the best run is the highest verdict, then the highest macro F1. The full record is written to a JSON file.

Run from the repository root:

```text
PYTHONPATH=. python samples/article_pipeline/run_sample.py --output reports/sample_runs.json
```

## What it shows on the bundled data

All four specs get the same macro F1 (0.82) and the same verdict (`satisfactory_with_caveats`). The 24-row dataset is too small to separate these settings, so the loop picks the first candidate. That is the expected result here and a reason to prefer more labelled data before tuning.

## Limits

- No LLM, no notebook execution, no playbooks. The article's agents write specs, notebooks and critiques; this sample only varies parameters.
- The critic's checks are simple rules. They catch a model that does no better than chance or the majority class; they do not check causal assumptions or data quality.
