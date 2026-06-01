from __future__ import annotations

try:
    from fastapi import FastAPI
except Exception as exc:
    FastAPI = None

from .prediction import heuristic_prediction
from .rag import search_kb


def create_app():
    if FastAPI is None:
        raise RuntimeError("FastAPI is not installed. Install with pip install -e .[api]")
    app = FastAPI(title="Forklift Maintenance Predictor API", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/predict")
    def predict(row: dict):
        return heuristic_prediction(row)

    @app.get("/rag")
    def rag(query: str, limit: int = 3):
        return {"results": [item.__dict__ for item in search_kb(query, limit=limit)]}

    return app


app = create_app() if FastAPI is not None else None
