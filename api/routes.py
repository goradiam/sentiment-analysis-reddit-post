from functools import lru_cache
from pathlib import Path
from fastapi import APIRouter, HTTPException
from api.schemas import PredictionRequest, PredictionResponse
from src.models.predict import load_model, predict
from src.monitoring.metrics import record_prediction

router = APIRouter()
MODEL_PATH = Path("artifacts/model.joblib")


@lru_cache(maxsize=1)
def _cached_model(path: str, modified: int):  # pylint: disable=unused-argument
    """Load the model once. A new file has a new modification time, so it is picked up."""
    return load_model(path)


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "model_ready": MODEL_PATH.exists()}

@router.post("/predict", response_model=PredictionResponse)
def prediction(request: PredictionRequest):
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=503, detail="Model is not trained. Run python -m src.models.train first; see the README.")
    result = predict(request.text, model=_cached_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime_ns))
    record_prediction(result["sentiment"])
    return result
