# SocialPulse AI

A student-friendly sentiment analytics project for Philips-related Reddit posts. It includes a TF-IDF sentiment model, FastAPI inference with Swagger, and a Streamlit dashboard with KPIs, post exploration, model evaluation, drift monitoring, feature importance, and a word cloud.

## Problem statement

Product teams need a repeatable way to understand whether people discuss Philips products positively, neutrally, or negatively; identify posts that need attention; measure model quality on unseen posts; and monitor whether language or sentiment changes over time. This project demonstrates that workflow from prepared social data through NLP, model serving, dashboard visualization, and CI/CD packaging.

## How to create this project as a teacher

Build the project in layers so students can see how a data science notebook becomes a deployable product:

1. **Define the use case**: classify prepared Philips-related social posts as positive, neutral, or negative, then expose the result to an analyst.
2. **Create the repository**: initialize Git, add a README, `.gitignore`, `requirements.txt`, and the application folders below.
3. **Start with reliable data**: use the labeled static dataset in `data/static/` so every student can run the lesson without API credentials, network access, or rate limits.
4. **Engineer the NLP pipeline**: validate text, normalize URLs/mentions/hashtags, and create text-shape features.
5. **Train a baseline**: use TF-IDF plus logistic regression because it is fast, explainable, and appropriate for teaching.
6. **Evaluate honestly**: use repeated cross-validation, a likely range, a word-list baseline, a confusion matrix, and recall per class.
7. **Explain and monitor**: show signed term weights, a word cloud, data drift, and model prediction drift.
8. **Serve the model**: add FastAPI routes and Swagger so students can call the model as an API.
9. **Build the analyst view**: add Streamlit KPI cards, post filtering, charts, and the five teaching tabs.
10. **Automate delivery**: use GitHub Actions for checkout, Pylint, pytest reports, model training, Docker builds, and tagged releases.
11. **Deploy**: push the project through GitHub Actions and deploy the Streamlit dashboard from the GitHub repository.

### Folder structure

```text
socialpulse-ai/
├── README.md                          # This guide
├── .gitignore                         # Ignore secrets, caches, reports, and models
├── requirements.txt                   # Local, CI, and Streamlit Cloud dependencies
├── requirements-api.txt               # FastAPI container dependency set
├── requirements-dashboard.txt         # Streamlit container dependency set
├── app.py                             # Five-tab Streamlit dashboard
├── api/
│   ├── __init__.py
│   ├── main.py                        # FastAPI application and Swagger setup
│   ├── routes.py                      # Health and prediction routes
│   └── schemas.py                     # Request/response validation and prompt screening
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── ingestion.py               # Static dataset ingestion
│   │   ├── labelling.py               # Checks the test set's comment and label files
│   │   ├── preprocessing.py           # Text cleaning (regex)
│   │   ├── prompt_guard.py            # Regex screening for bad input text
│   │   └── validation.py              # Dataset checks
│   ├── features/
│   │   ├── __init__.py
│   │   └── text_features.py           # Text-shape features
│   ├── models/
│   │   ├── __init__.py
│   │   ├── baseline.py                # VADER word-list baseline
│   │   ├── critic.py                  # Model verdict rules
│   │   ├── crossval.py                # Cross-validated scores with a range
│   │   ├── train.py                   # TF-IDF / logistic regression training
│   │   └── predict.py                 # Reusable prediction function
│   └── monitoring/
│       ├── __init__.py
│       ├── drift.py                   # Data and prediction drift checks
│       └── metrics.py                 # Prometheus counters
├── data/
│   ├── labelling/                     # Blank templates; real comments are ignored by git
│   └── static/
│       ├── reddit_posts.csv           # Tracked, Reddit-shaped classroom dataset
│       ├── wikipedia_attention.csv    # Real Wikipedia page views and edits per topic
│       ├── wikipedia_peak_notes.csv   # What is known about the largest peaks
│       └── wikipedia_trends.csv       # Monthly page views per topic since 2018
├── artifacts/
│   └── .gitkeep                       # Generated model files are ignored
├── tests/
│   ├── test_core.py                   # Preprocessing and model tests
│   ├── test_critic.py                 # Placebo check and verdict tests
│   └── test_prompt_guard.py           # Input screening tests
├── configs/
│   ├── config.yaml
│   └── model_config.yaml
├── docs/
│   ├── NLP_README.md                  # NLP approach, pros/cons, language support
│   ├── LABELLING_RULES.md             # Draft rules for a 300-comment test set
│   ├── SENTIMENT_DATA_OPTIONS.md      # Reddit's rules and which datasets may be used
│   ├── SENTIMENT_MODEL_REVIEW.md      # What the model numbers can and cannot support
│   └── UNUSED_WIKIPEDIA_METHODS.md    # Papers, blogs and tools not used yet
├── docker/                            # Optional container packaging
│   ├── Dockerfile.api
│   ├── Dockerfile.dashboard
│   └── docker-compose.yml
├── .streamlit/
│   └── config.toml                    # Dashboard theme and server defaults
└── .github/workflows/
    ├── ci.yml                         # Quality checks, reports, model, image builds
    └── cd.yml                         # Tagged GHCR and GitHub Release deployment
```

Generated folders such as `.venv/`, `reports/`, `__pycache__/`, `.pytest_cache/`, `data/raw/`, and trained model files are deliberately not part of the GitHub source tree. The files in `data/static/` are the only data the app needs.

### Suggested classroom sequence

Teach one layer at a time: first inspect the static posts, then clean text, train the baseline, interpret the metrics, open the Streamlit tabs, call Swagger, push to CI, and finally create a version tag for CD. At each stage students can see the input, code, output, and reason for the next layer.

## Dependencies

Use `requirements.txt` for local development, GitHub Actions, and Streamlit Cloud. It contains the data, NLP, visualization, Streamlit, FastAPI, testing, and Pylint packages. The Docker-specific files are used only for optional container builds, not for the local workflow.

Python 3.12 is the version used in CI. Other recent Python 3 versions are likely to work but are not tested.

## Local quick start without Docker

Every command below is run from the project folder. Create the virtual environment once per clone; activate it in every new terminal before running Python, pip, pytest, uvicorn, or streamlit.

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

### 2. Install dependencies and train the baseline

With the environment active (any OS):

```text
pip install -r requirements.txt
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
pytest
```

Training writes `artifacts/model.joblib` and `artifacts/metrics.json`. The static dataset is included in the repository, so this needs no credentials or network access after the install.

### 3. Start the API (terminal 1)

Activate `.venv` in the terminal, then:

```text
uvicorn api.main:app --reload
```

Open Swagger at `http://127.0.0.1:8000/docs`.

### 4. Start the dashboard (terminal 2)

Open a second terminal, go to the project folder, activate `.venv` again, then:

```text
streamlit run app.py
```

Open the dashboard at `http://localhost:8501`. The app trains a model automatically if `artifacts/model.joblib` is missing.

### Troubleshooting

| Symptom | Fix |
|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run once in PowerShell: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| `ModuleNotFoundError: No module named 'fastapi'` (or similar) | The environment is not active. Activate `.venv` and rerun. |
| `python` opens the Microsoft Store on Windows | Use `py -3.12 -m venv .venv` instead. |
| `Model is not trained` from the API | Run step 2 so `artifacts/model.joblib` exists, then restart uvicorn. |

## Data source

This version does not call the Reddit API. The project uses the bundled static dataset:

```text
python -m src.data.ingestion --static --output data/raw/philips_social.csv
```

It contains 24 invented, Reddit-shaped Philips posts with labels for teaching. It works without credentials, rate limits, or network access. The labels are included for model training and evaluation.

### Wikipedia attention data

`data/static/wikipedia_attention.csv` holds real data built from Wikipedia: monthly page views and edit counts for 31 Philips-related topics in August 2018, 2024 and 2026. The dashboard shows it in tab 5. Rebuild it with `python -m samples.validation.build_attention`.

It answers a different question from the sentiment model:

| Question | Data |
|---|---|
| **What** are people paying attention to? | Wikipedia page views (real) |
| **How** do people feel about it? | Reddit posts with labels (only 24 invented examples so far) |

`data/static/wikipedia_trends.csv` holds monthly page views for the same topics from January 2018 to November 2026, for the trend charts. It leaves out known bots and is scaled to total Wikipedia traffic. Refresh it with `python -m samples.validation.pageview_trends --fetch`.

`data/static/wikipedia_peak_notes.csv` explains the numbered peaks. The evidence is in `samples/validation/PEAKS.md`.

Page views are not sentiment labels, so they are not used to train the model. How the counts were checked: `samples/validation/README.md` and `docs/BLIND_MONTH_TEST_PLAN.md`.

## Input screening

Text sent to the API or typed into the dashboard is checked by regular expressions in `src/data/prompt_guard.py` before the model sees it. The check rejects:

- empty or symbol-only text
- control characters and embedded script or markup
- prompt-injection phrases such as "ignore previous instructions"
- floods of one repeated character or word, and link spam
- text longer than 5000 characters

Rejected API requests get a `422` response. The dashboard shows a warning and skips the prediction. The check is rule-based, so it does not detect abuse in other languages or subtle spam. See `docs/NLP_README.md` for the NLP approach and language limits.

## Pipeline

Activate the environment first, then:

```text
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
pytest
```

Training scores the model with repeated cross-validation, then saves a model fitted on every labelled post. On the bundled 24 posts it is right about **61%** of the time, with a likely range of **42% to 78%**. VADER, a free word list that needs no training, gets 62%. Treat the model as a teaching demo.

`artifacts/audit.json` holds the full scores and a verdict, which CI checks:

| Verdict | Meaning |
|---|---|
| `not_satisfactory` | No better than the biggest class, or than shuffled labels. CI fails |
| `satisfactory_with_caveats` | Some real signal, but too few posts, no better than VADER, or too many negative posts missed. The bundled data gets this |
| `fully_satisfactory` | Passes every check, on at least 300 labelled posts |

See `docs/SENTIMENT_MODEL_REVIEW.md` for the reasons.

The Streamlit dashboard documents the EDA, model evaluation, drift, explainability, and NLP interpretation in one classroom-friendly interface.

## Optional: Docker images

The Docker images are for packaging and CI, not for local development. Each image:

- creates a non-root `app` user first
- installs its dependencies with pip into a virtual environment at `/home/app/.venv`, as that user
- copies the application code owned by root, so the running process can read it but not change it
- writes only to `/app/artifacts` and `/app/data` (dashboard and API) at runtime

Build from the repository root:

```text
docker build -f docker/Dockerfile.api -t socialpulse-ai-api:local .
docker build -f docker/Dockerfile.dashboard -t socialpulse-ai-dashboard:local .
```

Run the API image:

```text
docker run --rm -p 8000:8000 socialpulse-ai-api:local
```

The API container starts without a model until one is present in `/app/artifacts`; `/api/v1/predict` returns `503` until then. Use `docker/docker-compose.yml` to train a model into a volume first (`model-init`) and then start the API and, with `--profile dashboard`, the dashboard:

```text
docker compose -f docker/docker-compose.yml up --build api
docker compose -f docker/docker-compose.yml --profile dashboard up --build dashboard
```

The compose file binds ports to `127.0.0.1` by default. Set `API_BIND_HOST` or `DASHBOARD_BIND_HOST` only when you need another interface.

## GitHub Actions and Streamlit Cloud

The deployment path is GitHub Actions plus Streamlit Community Cloud. Docker files are retained only for optional CI/CD image packaging; they are not required to run the local application or the Streamlit Cloud dashboard.

Push the repository:

```text
git add .
git commit -m "initial SocialPulse AI release"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

In GitHub, open **Actions > CI** and inspect checkout, dependency installation, static-data model training, import verification, Pylint, pytest reports, and artifact upload.

After CI passes, create a release tag:

```text
git tag v0.1.0
git push origin v0.1.0
```

Open **Actions > CD** to inspect model training, GitHub Release artifacts, and optional Docker image publishing.

Deploy Streamlit Cloud from https://share.streamlit.io/ by selecting the repository, `main` branch, and `app.py`. The app reads `data/static/reddit_posts.csv` and automatically trains the lightweight TF-IDF model if no generated model file exists. The public URL will look like `https://YOUR_APP_NAME.streamlit.app`.

No Reddit credentials are required. Never commit `.env` or API tokens.

## GitHub

Create an empty GitHub repository named `socialpulse-ai`, then replace the clone placeholder above with its HTTPS or SSH URL. The included workflows run tests, build the image, and provide a scheduled retraining entry point.
