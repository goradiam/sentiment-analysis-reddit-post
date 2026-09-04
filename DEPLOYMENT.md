# Deployment guide

## Architecture

```text
GitHub Actions -> tests + Pylint + model artifact -> GHCR Docker image
                                              |
                         +--------------------+--------------------+
                         |                                         |
                 Streamlit Community Cloud                    Container host
                 app.py + static data                    FastAPI + Swagger
                 tabs and visualizations                    /docs and /metrics
```

The dashboard and API are intentionally deployable independently. Streamlit Community Cloud is the simplest free dashboard host. The FastAPI image can run on any Docker-compatible host such as a self-hosted VM, Render, Railway, Fly.io, or an internal Kubernetes cluster. The published images are `ghcr.io/<owner>/<repository>-api` and `ghcr.io/<owner>/<repository>-dashboard` after a version tag is pushed.

## GitHub Actions

On every push or pull request, `ci.yml`:

- installs the development requirements;
- creates the bundled static Reddit dataset;
- trains the TF-IDF model;
- runs Pylint and saves `reports/pylint.txt`;
- runs pytest with JUnit XML and self-contained HTML reports;
- uploads reports and the trained model as workflow artifacts;
- validates Compose and builds separate API and dashboard Docker images.

When a tag such as `v0.1.0` is pushed, `cd.yml` trains the model, attaches `model.joblib` and `metrics.json` to the GitHub Release, and publishes the Docker image to GHCR.

The release images are:

```text
ghcr.io/<owner>/<repository>-api:<tag>
ghcr.io/<owner>/<repository>-dashboard:<tag>
```

The trained model is embedded in both images by the tag workflow. This means the API can be deployed independently on a Docker host, while Streamlit Cloud can run directly from the repository using the bundled static dataset.

```cmd
git add .
git commit -m "release: socialpulse demo"
git tag v0.1.0
git push origin main --tags
```

## Streamlit Community Cloud

1. Push the repository to GitHub.
2. In Streamlit Community Cloud, select **Create app**.
3. Choose the repository, branch, and `app.py` as the main file.
4. Deploy. The bundled static Reddit dataset and auto-training fallback make the dashboard work without API credentials.
5. Add secrets only for a future live Reddit connector. Do not commit `.env`.

The four dashboard tabs use Streamlit, Matplotlib, Seaborn, and WordCloud. No separate visualization server is required.

## FastAPI container

Docker is not required during local development. Start the services directly:

```cmd
\.venv\Scripts\activate.bat
uvicorn api.main:app --reload
```

In a second CMD window:

```cmd
\.venv\Scripts\activate.bat
streamlit run app.py
```

Use Docker after pushing to GitHub or when specifically testing the production container.

Build and run locally from CMD:

```cmd
docker compose -f docker\docker-compose.yml --profile dashboard up --build
```

The API is at `http://127.0.0.1:8000/docs`, OpenAPI JSON is at `/openapi.json`, metrics are at `/metrics`, and the dashboard is at `http://127.0.0.1:8501`.

For a container host, publish only port `8000` publicly, configure HTTPS at the host's reverse proxy, and set a strong access policy before exposing prediction or metrics endpoints. The Docker image is non-root, read-only, resource-limited, and includes the trained static-demo model produced by CI.

## Open-source observability

The API exposes Prometheus metrics at `/metrics`. A production setup can add Prometheus and Grafana without changing the application. Streamlit provides the interactive analyst view; FastAPI provides the machine-facing inference contract; GitHub Actions provides reproducible checks and artifacts.