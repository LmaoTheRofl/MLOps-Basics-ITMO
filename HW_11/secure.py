import os
from secrets import compare_digest

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, Header, HTTPException
from hw_8.api import Batch


def create_app():
    key = os.environ["API_KEY"]
    limit = int(os.environ["MAX_BATCH"])
    session = ort.InferenceSession(
        os.environ["MODEL_PATH"], providers=["CPUExecutionProvider"]
    )
    app = FastAPI()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/predict")
    def predict(batch: Batch, x_api_key: str = Header(default="")):
        if not compare_digest(x_api_key, key):
            raise HTTPException(401, "Invalid API key")
        if len(batch.orders) > limit:
            raise HTTPException(422, "Batch too large")
        x = np.array(batch.orders, dtype=np.float32)
        y = session.run(None, {"orders": x})[0]
        return {"rubles": y.flatten().tolist()}

    return app
