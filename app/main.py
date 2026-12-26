import time
from contextlib import asynccontextmanager
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST

PREDICTIONS_TOTAL = Counter(
    "ml_predictions_total",
    "Total number of ML inference requests",
    ["predicted_class"],
)
INFERENCE_LATENCY = Histogram(
    "ml_inference_duration_seconds",
    "Time spent running model inference",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0),
)
MODEL_LOADED = Gauge(
    "ml_model_loaded",
    "1 if the ML model is loaded in memory, 0 otherwise",
)

model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    model = joblib.load("model.joblib")
    MODEL_LOADED.set(1)
    yield
    MODEL_LOADED.set(0)


app = FastAPI(title="ML Inference Service", version="1.0.0", lifespan=lifespan)


class PredictRequest(BaseModel):
    features: list[float] = Field(..., min_length=6, max_length=6)


@app.get("/healthz")
def healthz():
    return {"status": "alive"}


@app.get("/readyz")
def readyz():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    return {"status": "ready"}


@app.post("/predict")
def predict(req: PredictRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    start = time.perf_counter()
    arr = np.array([req.features], dtype=np.float64)
    pred = int(model.predict(arr)[0])
    prob = float(model.predict_proba(arr)[0][pred])
    elapsed = time.perf_counter() - start

    INFERENCE_LATENCY.observe(elapsed)
    PREDICTIONS_TOTAL.labels(predicted_class=str(pred)).inc()

    return {
        "prediction": pred,
        "confidence": round(prob, 4),
        "latency_ms": round(elapsed * 1000, 2),
    }


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
