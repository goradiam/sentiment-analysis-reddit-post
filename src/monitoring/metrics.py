from prometheus_client import Counter, Histogram

PREDICTIONS = Counter("socialpulse_predictions_total", "Predictions served", ["sentiment"])
LATENCY = Histogram("socialpulse_prediction_latency_seconds", "Prediction latency")


def record_prediction(sentiment: str) -> None:
    PREDICTIONS.labels(sentiment=sentiment).inc()
