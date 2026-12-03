import json
import os
import subprocess
from pathlib import Path

import torch
from hw_4.log import digest
from hw_4.sales import generate, load, train
from hw_7.export import export

data = Path("data/orders.csv")
path = Path(os.getenv("MODEL_PATH", "models/sales.onnx"))
params = {"seed": 42, "width": 24, "lr": 0.02, "epochs": 100, "batch_size": 16}
generate(data)
model, history = train(data, **params)
_, samples, _ = load(data, params["seed"])
error = export(model, path, samples)
revision = (
    os.getenv("REVISION")
    or subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
)
run = {
    "revision": revision,
    "torch": torch.__version__,
    "lock_sha256": digest("uv.lock"),
    "orders_sha256": digest(data),
    "params": params,
    "metrics": history[-1],
    "max_error": error,
    "output": str(path),
    "model_sha256": digest(path),
}
with path.with_name("runs.jsonl").open("a") as stream:
    stream.write(json.dumps(run) + "\n")
print(run)
