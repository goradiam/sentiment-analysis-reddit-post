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
6. **Evaluate honestly**: use a stratified holdout, accuracy, macro F1, a confusion matrix, and per-class precision/recall.
7. **Explain and monitor**: show signed term weights, a word cloud, data drift, and model prediction drift.
8. **Serve the model**: add FastAPI routes and Swagger so students can call the model as an API.
9. **Build the analyst view**: add Streamlit KPI cards, post filtering, charts, and the four teaching tabs.
10. **Automate delivery**: use GitHub Actions for checkout, Pylint, pytest reports, model training, Docker builds, and tagged releases.
11. **Deploy**: push the project through GitHub Actions and deploy the Streamlit dashboard from the GitHub repository.

### Create the folder structure

From a new project directory, create this structure:

```text
socialpulse-ai/
├── README.md                         # Teaching guide and project documentation
├── .gitignore                        # Ignore secrets, caches, reports, and models
├── requirements.txt                  # Local, CI, and Streamlit Cloud dependencies
├── requirements-api.txt              # Small FastAPI container dependency set
├── requirements-dashboard.txt        # Streamlit container dependency set
├── app.py                            # Four-tab Streamlit dashboard
├── api/
│   ├── __init__.py
│   ├── main.py                       # FastAPI application and Swagger setup
│   ├── routes.py                     # Health, prediction, and metrics routes
│   └── schemas.py                    # Request/response validation
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── ingestion.py              # Static dataset ingestion
│   │   ├── preprocessing.py          # Text cleaning
│   │   └── validation.py              # Dataset checks
│   ├── features/
│   │   ├── __init__.py
│   │   └── text_features.py           # NLP text-shape features
│   ├── models/
│   │   ├── __init__.py
│   │   ├── train.py                   # TF-IDF/logistic regression training
│   │   ├── predict.py                 # Reusable prediction function
│   └── monitoring/
│       ├── __init__.py
│       ├── drift.py                   # Data and prediction drift checks
│       └── metrics.py                 # Prometheus counters
├── data/
│   └── static/
│       └── reddit_posts.csv           # Tracked, Reddit-shaped classroom dataset
├── artifacts/
│   └── .gitkeep                       # Generated model files are ignored
├── tests/
│   └── test_core.py                   # Preprocessing and model tests
├── configs/
│   ├── config.yaml
│   └── model_config.yaml
├── docker/                            # Optional CI/CD container packaging
│   ├── Dockerfile.api
│   ├── Dockerfile.dashboard
│   └── docker-compose.yml
├── .streamlit/
│   └── config.toml                    # Dashboard theme/server defaults
└── .github/workflows/
	├── ci.yml                         # Quality checks, reports, model, image builds
	└── cd.yml                         # Tagged GHCR and GitHub Release deployment
```

Generated folders such as `.venv/`, `reports/`, `__pycache__/`, `.pytest_cache/`, `data/raw/`, and trained model files are deliberately not part of the GitHub source tree. The static teaching dataset is the only data file that needs to be committed.

### Suggested classroom sequence

Teach one layer at a time: first inspect the static posts, then clean text, train the baseline, interpret the metrics, open the Streamlit tabs, call Swagger, push to CI, and finally create a version tag for CD. At each stage students can see the input, code, output, and reason for the next layer.

## Dependencies

Use `requirements.txt` for local development, GitHub Actions, and Streamlit Cloud. It contains the data, NLP, visualization, Streamlit, FastAPI, testing, and Pylint packages. The Docker-specific files are used only by the CI/CD image-build jobs, not by the local workflow.

## Local quick start without Docker

```cmd
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
```

Start FastAPI in CMD window 1:

```cmd
.venv\Scripts\activate.bat
uvicorn api.main:app --reload
```

Open Swagger at `http://127.0.0.1:8000/docs`.

Start Streamlit in CMD window 2:

```cmd
cd /d "C:\path\to\socialpulse-ai"
.venv\Scripts\activate.bat
streamlit run app.py
```

Open the dashboard at `http://localhost:8501`.

## Data source

This version does not call the Reddit API. The project uses the bundled static dataset:

```cmd
python -m src.data.ingestion --static --output data/raw/philips_social.csv
```

It contains realistic Reddit-shaped Philips posts with labels for teaching. It works without credentials, rate limits, or network access. The labels are included for model training and evaluation.

## Local workflow

Docker is not part of the local workflow. Use the virtual environment, static data, model training, and Streamlit directly.

## Pipeline

```cmd
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
pytest
```

The Streamlit dashboard documents the EDA, model evaluation, drift, explainability, and NLP interpretation in one classroom-friendly interface.

## GitHub Actions and Streamlit Cloud

The deployment path is GitHub Actions plus Streamlit Community Cloud. Docker files are retained only for optional CI/CD image packaging; they are not required to run the local application or the Streamlit Cloud dashboard.

Push the repository:

```cmd
git add .
git commit -m "initial SocialPulse AI release"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

In GitHub, open **Actions > CI** and inspect checkout, dependency installation, static-data model training, import verification, Pylint, pytest reports, and artifact upload.

After CI passes, create a release tag:

```cmd
git tag v0.1.0
git push origin v0.1.0
```

Open **Actions > CD** to inspect model training, GitHub Release artifacts, and optional Docker image publishing.

Deploy Streamlit Cloud from https://share.streamlit.io/ by selecting the repository, `main` branch, and `app.py`. The app reads `data/static/reddit_posts.csv` and automatically trains the lightweight TF-IDF model if no generated model file exists. The public URL will look like `https://YOUR_APP_NAME.streamlit.app`.

No Reddit credentials are required. Never commit `.env` or API tokens.

## GitHub

Create an empty GitHub repository named `socialpulse-ai`, then replace the clone placeholder above with its HTTPS or SSH URL. The included workflows run tests, build the image, and provide a scheduled retraining entry point.
