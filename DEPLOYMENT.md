# Deployment guide

`main` deploys one thing: the Wikipedia attention dashboard. For the classroom sentiment demo, deploy the [`learning`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/learning) branch instead.

## Streamlit Community Cloud

1. In Streamlit Community Cloud, select **Create app**.
2. Choose the repository, the `main` branch and `app.py`.
3. Deploy. No secrets are needed.

An app that already deploys from `main` loses its sentiment tabs when this version is merged. To keep them, point it at `learning`.

## GitHub Actions

On every push or pull request, `ci.yml` runs Pylint and pytest, uploads their reports, and builds both Docker images. It trains no model, because `main` has no real labelled data.

When a tag such as `v0.1.0` is pushed, `cd.yml` creates a GitHub release and publishes the dashboard image:

```text
ghcr.io/<owner>/<repository>-dashboard:<tag>
```

The API image is not published while there is no approved model.

## Docker

```text
docker compose -f docker/docker-compose.yml up --build
```

The dashboard is at `http://127.0.0.1:8501`. Set `DASHBOARD_BIND_HOST` only if you need another interface.

To try the API, first train a model on your own labelled data (see the README), then:

```text
docker compose -f docker/docker-compose.yml --profile api up --build
```

It is at `http://127.0.0.1:8000/docs`, with metrics at `/metrics`. Before exposing it, put HTTPS and access control in front of it.

Both containers run as a non-root user with a read-only file system and resource limits.
