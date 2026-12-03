import os

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI
from pydantic import BaseModel, Field, PositiveInt


class Batch(BaseModel):
    orders: list[tuple[PositiveInt, PositiveInt]] = Field(min_length=1)


def create_app():
    path = os.getenv("MODEL_PATH", "models/sales.onnx")
    session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    app = FastAPI()
    version = os.getenv("MODEL_VERSION", "local")

    @app.get("/health")
    def health():
        return {"status": "ok", "version": version}

    @app.post("/predict")
    def predict(batch: Batch):
        x = np.array(batch.orders, dtype=np.float32)
        y = session.run(None, {"orders": x})[0]
        return {"rubles": y.flatten().tolist()}

    return app
