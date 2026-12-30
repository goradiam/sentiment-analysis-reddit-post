# SocialPulse AI

A dashboard showing which Philips-related topics people read about on Wikipedia, built from real, openly licensed (CC0) data.

It measures **attention, not opinion**. Page views show that people looked, not whether they were pleased.

## Branches

| Branch | What it is for |
|---|---|
| `main` | Real data only: the Wikipedia tables, how they were built and checked, and reusable code |
| [`learning`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/learning) | The classroom version: 24 invented posts, a sentiment model trained on them, and the five-tab dashboard. A frozen copy from 28 December 2026 |
| [`sentiment`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/sentiment) | On hold: judging opinion from real comments. Not to be merged until real labelled comments exist |
| [`claude/march-2027-test-script`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/march-2027-test-script) | **Waiting.** The March 2027 test script. To be merged when frozen, by 28 February 2027 |
| [`claude/reuse-trial`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/reuse-trial) | **Not to be merged.** Trial of the pipeline on five renewable-energy topics |
| [`claude/blog-sample-gate`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/blog-sample-gate) | **Not to be merged.** Gives the quality check a model trained on invented posts |
| [`claude/event-sentiment`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/event-sentiment) | **Not merged.** Study of good and bad events on the Philips page |
| [`click-labels`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/click-labels) | **Parked, not to be merged.** Labels from reader behaviour, invented data |
| [`claude/click-label-sample`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/click-label-sample) | **Old, kept.** An earlier click-label sample |
| [`claude/cross-period-check`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/claude/cross-period-check) | **Old, kept.** An earlier cross-period check |

Any other `claude/` branch has already been merged into `main` and holds nothing new (as of 30 December 2026).

## Scope

`main` has no sentiment feature and no trained model. That goal has its own branch, `sentiment`, and comes back here only once real labelled comments exist. The general text code stays here and is tested.

**Reuse:** the original author has not given this code a licence, so it is not cleared for use in a product. See `docs/LICENCE_RISK_REGISTER.md`.

## Data

Everything in `data/static/` is real:

| File | What it holds | How to rebuild it |
|---|---|---|
| `wikipedia_attention.csv` | Page views and edits for 31 topics in August 2018, 2024 and 2026. Views through other names for an article are in their own column, `redirect_views`. `misdirected_views` is the part of `views` that went to a different article | `python -m samples.validation.build_attention` |
| `wikipedia_trends.csv` | Monthly page views from January 2018 to November 2026, without known bots, scaled to total Wikipedia traffic. Includes views through other names, except in months when a name led to a different article | `python -m samples.validation.pageview_trends --fetch` |
| `wikipedia_peak_notes.csv` | What is known about the largest peaks | Written by hand; evidence in `samples/validation/PEAKS.md` |

**Where the project stands and what is open:** `docs/CHECKPOINT.md`.

How the numbers were checked: `samples/validation/README.md` and `docs/BLIND_MONTH_TEST_PLAN.md`. Why a new blind month is needed: `docs/BLIND_MONTH_HISTORY.md`. Plan for the next one, March 2027: `docs/BLIND_TEST_PLAN_2027_03.md`. Known pitfalls: `docs/WIKIPEDIA_DATA.md`. Ideas tried and not tried: `docs/UNUSED_WIKIPEDIA_METHODS.md`.

### Sources

Every number in the tables above comes from Wikimedia. Its analytics datasets are CC0 (public domain) unless a page says otherwise: [Wikimedia's licence page](https://dumps.wikimedia.org/legal.html), checked on 2026-12-29.

| What | Source | Used for |
|---|---|---|
| Page views per name and month | [Wikimedia pageviews API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html) | All views in both tables |
| Edits | [MediaWiki history files](https://dumps.wikimedia.org/other/mediawiki_history/readme.html) | `edits` |
| The article each name led to | [Pageview complete files](https://dumps.wikimedia.org/other/pageview_complete/readme.html), and Wikipedia's page histories and move log | `misdirected_views`, and the months left out of the trends |
| Clicks between articles | [Clickstream files](https://dumps.wikimedia.org/other/clickstream/readme.html) | The peak notes only |

**How to read our explanations:** a number is a measurement. A reason for a peak is a hint, and only as strong as the source linked beside it. Where no cause was found, the note says so. The topic list was chosen by hand.

The tests use invented examples in `tests/fixtures/made_up_posts.csv`. Never use them to train or judge a real model.

## To do: explain the peaks

"Explain peaks" is **partly met**. Each item can be taken up on its own.

- [ ] Philips, August 2018: searched, no cause found.
- [ ] Philips, March 2023: searched, no cause found.
- [ ] Philips, June 2020: the cause given is only likely; confirm it.
- [ ] The other topics: their peaks have not been looked into, apart from noting when the Signify N.V. and Feike Sijbesma articles were created.

## Quick start

Run every command from the project folder. Create the virtual environment once per clone, and activate it in every new terminal.

### 1. Clone and create a virtual environment

**Windows (Command Prompt)**

```cmd
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
python -m venv .venv
.venv\Scripts\activate.bat
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS and Linux**

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
python3 -m venv .venv
source .venv/bin/activate
```

When the environment is active, your prompt shows `(.venv)`. To check it, run `python -c "import sys; print(sys.prefix)"`; the output should end in `.venv`.

### 2. Install, test and open the dashboard

```text
pip install -r requirements.txt
pytest
streamlit run app.py
```

Open `http://localhost:8501`. The dashboard reads the saved tables, so it needs no network access or credentials. Python 3.12 is the version used in CI.

### Troubleshooting

| Symptom | Fix |
|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run once in PowerShell: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| `ModuleNotFoundError: No module named 'streamlit'` (or similar) | The environment is not active. Activate `.venv` and rerun. |
| `python` opens the Microsoft Store on Windows | Use `py -3.12 -m venv .venv` instead. |

## Folder structure

```text
├── app.py                 # Wikipedia attention dashboard
├── data/
│   └── static/            # The three published Wikipedia tables
├── samples/
│   ├── validation/        # Builds and checks the Wikipedia tables
│   └── clickstream_drift/ # How readers move between articles, and the topic list
├── src/
│   ├── data/              # Wikipedia readers, text cleaning, input screening
│   ├── features/          # Text-shape features
│   ├── models/            # Training, cross-validation, quality gate
│   └── monitoring/        # Drift checks and counters
├── api/                   # Prediction API; needs a model you supply
├── docs/                  # Decisions, licences, data guides
├── tests/                 # Tests and their invented examples
├── docker/                # Container files
└── .github/workflows/     # Checks on every push, and tagged releases
```

## Text pipeline, for your own labelled data

You need a CSV with `text` and `sentiment` (`positive`, `neutral` or `negative`) columns, and the right to use it.

```text
python -m src.data.ingestion --input your_posts.csv --output data/raw/posts.csv
python -m src.models.train --input data/raw/posts.csv --output artifacts/model.joblib
python -m src.models.gate --audit artifacts/audit.json --minimum fully_satisfactory
uvicorn api.main:app --reload
```

`artifacts/audit.json` holds the scores and a verdict:

| Verdict | Meaning |
|---|---|
| `not_satisfactory` | No better than the biggest class, or than shuffled labels |
| `satisfactory_with_caveats` | Some real signal, but too few posts, no better than the word list, or too many negative posts missed |
| `fully_satisfactory` | Passes every check, on at least 300 labelled posts. **Required for `main`** |

Without a model, `/api/v1/predict` returns `503`.

## Input screening

Text sent to the API is checked by regular expressions in `src/data/prompt_guard.py` before the model sees it. The check rejects:

- empty or symbol-only text
- control characters and embedded script or markup
- prompt-injection phrases such as "ignore previous instructions"
- floods of one repeated character or word, and link spam
- text longer than 5000 characters

Rejected requests get a `422` response. The check is rule-based, so it does not detect abuse in other languages or subtle spam. See `docs/NLP_README.md` for the NLP approach and language limits.

## Docker and deployment

```text
docker compose -f docker/docker-compose.yml up --build
```

This starts the dashboard on `127.0.0.1:8501`. See `DEPLOYMENT.md` for the API, Streamlit Cloud and releases.
