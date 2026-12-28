# Article sample: actor-critic loop for model runs

Sample code inspired by the Netflix write-up on an agentic workflow for observational causal inference (InfoQ, 18 Aug 2026). It keeps the article's structure and drops the LLM.

- **Actor:** proposes four TF-IDF settings (unigrams vs bigrams, two vocabulary sizes) and fits a logistic regression for each.
- **Critic:** audits every run with repeated cross-validation, a shuffled-label test and the verdict rules in `src/models/critic.py`.
- **Selection:** the best run is the highest verdict, then the highest macro F1. The full record is written to a JSON file.

Run from the repository root:

```text
PYTHONPATH=. python samples/article_pipeline/run_sample.py --output reports/sample_runs.json
```

## What it shows on the bundled data

All four specs get the same verdict (`satisfactory_with_caveats`), with cross-validated macro F1 from 0.56 to 0.66. Single words score highest, so the loop picks that candidate. With 24 rows these gaps are well within the noise, so they are not a reason to change the model.

## Limits

- No LLM, no notebook execution, no playbooks. The article's agents write specs, notebooks and critiques; this sample only varies parameters.
- The critic's checks are simple rules. They catch a model that does no better than chance or the majority class; they do not check causal assumptions or data quality.
