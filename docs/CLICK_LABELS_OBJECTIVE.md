# Click labels from behaviour

This branch holds the goal of making labelled data from what people clicked. **It is in the background and is not to be merged into `main`.**

**This repository is public, so this branch is public too.** It contains invented data only. Real click data must never be committed here or on any branch.

| What is here | |
|---|---|
| `src/data/click_labels.py` | Turns impressions into one labelled row per item shown |
| `samples/click_labels/` | An invented sample in the layout of the MIND news dataset |
| `samples/clickstream_drift/README.md` | The options considered and the decision |

**Where it stands:** it works on invented data only. MIND allows non-commercial research only, with no redistribution (`LICENCE_RISK_REGISTER.md`, item 2). Any real data stays on a private computer, in `data/mind/`, which git ignores.
