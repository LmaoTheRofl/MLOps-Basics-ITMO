import csv
import json
from pathlib import Path

import mlflow
import yaml
from hw_5.track import experiment

params = yaml.safe_load(Path("params.yaml").read_text())
mlflow.set_experiment("dvc-sales")
result = experiment(Path("data/orders.csv"), params)
scores = {key: result[key] for key in ("mse", "mae", "rmse")}
Path("results").mkdir(exist_ok=True)
Path("results/metrics.json").write_text(json.dumps(scores, indent=2) + "\n")
curve = mlflow.MlflowClient().get_metric_history(result["run_id"], "rmse")
with open("results/curve.csv", "w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["step", "rmse"])
    writer.writerows((point.step, point.value) for point in curve)
print(result)
