# SocialPulse AI

A local-first MLOps starter for Philips-related Reddit posts. It includes ingestion, validation, NLP features, baseline and transformer-ready model training, evaluation plots, drift checks, FastAPI, Flask compatibility, Streamlit, Airflow, Docker, Prometheus, and GitHub Actions.

## Local quick start without Docker

```cmd
git clone <your-github-url>
cd socialpulse-ai
python -m venv .venv
\.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
```

Start FastAPI in CMD window 1:

```cmd
\.venv\Scripts\activate.bat
uvicorn api.main:app --reload
```

Open Swagger at `http://127.0.0.1:8000/docs`.

Start Streamlit in CMD window 2:

```cmd
cd /d "C:\path\to\socialpulse-ai"
\.venv\Scripts\activate.bat
streamlit run app.py
```

Open the dashboard at `http://localhost:8501`.

## Reddit posts

The recommended classroom path is the bundled static dataset:

```powershell
python -m src.data.ingestion --static --output data/raw/philips_social.csv
```

It contains realistic Reddit-shaped Philips posts with labels for teaching, so it works without credentials, rate limits, or network access. The live Reddit connector remains optional. When credentials are ready, create a Reddit script app at `https://www.reddit.com/prefs/apps`, then put its values in `.env` as `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, and `REDDIT_USER_AGENT`.

```powershell
python -m src.data.ingestion --reddit --subreddit Philips --output data/raw/reddit_philips.csv
```

Search a subreddit for Philips product discussions:

```powershell
python -m src.data.ingestion --reddit --subreddit technology --query "Philips airfryer" --output data/raw/reddit_philips.csv
```

The Reddit adapter uses OAuth client credentials and collects post title/body, score, subreddit, permalink, and timestamp. It does not collect author names. Respect Reddit API terms, rate limits, deletion requests, and applicable privacy requirements.

## Docker deployment later

Docker is not required for the local demo. Keep the Docker files for deployment after the repository is pushed to GitHub. When ready to test containers, run these commands from **Command Prompt**:

```cmd
cd /d "C:\Users\Tanisha Medewala\Downloads\sentiment-analysis"
docker compose -f docker\docker-compose.yml up --build
```

API Swagger is available at `http://127.0.0.1:8000/docs`. The API port is `8000` and is bound to the local computer only.

Run API and Streamlit dashboard together:

```cmd
docker compose -f docker\docker-compose.yml --profile dashboard up --build
```

Open the dashboard at `http://127.0.0.1:8501`. Check running containers from another CMD window:

```cmd
docker compose -f docker\docker-compose.yml ps
docker compose -f docker\docker-compose.yml logs -f api
docker compose -f docker\docker-compose.yml logs -f dashboard
```

Stop the stack:

```cmd
docker compose -f docker\docker-compose.yml down
```

The image includes the static Reddit dataset and trains a baseline model during the image build, so the API and dashboard start with a model even on a fresh clone. Reddit credentials are not needed for the demo and are never baked into the image.

The first build downloads the runtime wheels and may take a few minutes. Later builds reuse Docker layers and the BuildKit pip cache. The runtime image excludes tests, Airflow, and transformer/PyTorch packages.

Airflow is intentionally kept out of the API/dashboard image because it pins older Flask dependencies. Install it separately only when running orchestration:

```powershell
pip install -r requirements-airflow.txt
```

The default image also uses the lightweight TF-IDF baseline. Install `requirements-transformers.txt` separately only for transformer experiments; it pulls PyTorch and creates a much larger environment.

## Pipeline

```powershell
python -m src.data.ingestion --static --output data/raw/philips_social.csv
python -m src.models.train --input data/raw/philips_social.csv --output artifacts/model.joblib
pytest
```

The notebooks in `notebooks/` document EDA, baseline comparison, transformer fine-tuning, and evaluation/drift interpretation. `dvc.yaml` describes reproducible data and model stages.

## Streamlit Cloud

Push the repository to GitHub, choose **Create app** in Streamlit Community Cloud, select the repository and branch, and set the main file to `app.py`. The bundled static dataset makes the app work without secrets. Add Reddit credentials only if you later enable live collection. Never commit `.env` or API secrets.

See [DEPLOYMENT.md](DEPLOYMENT.md) for the full CI/CD, GHCR, Streamlit Cloud, FastAPI, Swagger, Prometheus, and Grafana deployment plan. CI trains and embeds the model into the published API/dashboard images; the local Compose initializer handles a fresh clone without a model artifact.

## GitHub

Create an empty GitHub repository named `socialpulse-ai`, then replace the clone placeholder above with its HTTPS or SSH URL. The included workflows run tests, build the image, and provide a scheduled retraining entry point.
