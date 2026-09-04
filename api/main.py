from fastapi import FastAPI
from prometheus_client import make_asgi_app
from api.routes import router

app = FastAPI(title="SocialPulse AI", version="0.1.0", description="Philips social sentiment inference API")
app.include_router(router, prefix="/api/v1")
app.mount("/metrics", make_asgi_app())

@app.get("/")
def root() -> dict:
    return {"name": "SocialPulse AI", "docs": "/docs", "health": "/api/v1/health"}
