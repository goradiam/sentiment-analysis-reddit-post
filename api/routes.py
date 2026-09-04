from pathlib import Path
from fastapi import APIRouter, HTTPException
from api.schemas import PredictionRequest, PredictionResponse
from src.models.predict import load_model, predict
from src.monitoring.metrics import record_prediction

router = APIRouter()
MODEL_PATH = Path("artifacts/model.joblib")

@router.get("/health")
def health() -> dict:
    return {"status": "ok", "model_ready": MODEL_PATH.exists()}

@router.post("/predict", response_model=PredictionResponse)
def prediction(request: PredictionRequest):
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=503, detail="Model is not trained. Run make demo && make train.")
    result = predict(request.text, model_path=str(MODEL_PATH))
    record_prediction(result["sentiment"])
    return result
