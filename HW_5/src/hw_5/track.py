import csv
import subprocess
from pathlib import Path

import mlflow
import torch
from hw_4.log import digest, record
from hw_4.sales import generate, train


def experiment(data, params):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with mlflow.start_run() as run:
        mlflow.log_params(params)
        mlflow.set_tags(
            {
                "revision": revision,
                "data_sha256": digest(data),
                "lock_sha256": digest("uv.lock"),
                "torch": torch.__version__,
                "dirty": bool(
                    subprocess.check_output(["git", "status", "--porcelain"])
                ),
            }
        )
        model, history = train(data, **params)
        for row in history:
            epoch = row.pop("epoch")
            mlflow.log_metrics(row, step=epoch)
        mlflow.log_artifact(str(data))
        info = mlflow.pytorch.log_model(
            model,
            name="sales",
            input_example=torch.tensor([[2.0, 62.0], [5.0, 175.0]]).numpy(),
            pip_requirements=[f"torch=={torch.__version__}"],
            serialization_format="pt2",
        )
        record(
            data,
            params,
            [info.model_uri],
            run_id=run.info.run_id,
            mlflow=mlflow.__version__,
        )
        return {
            **params,
            **history[-1],
            "run_id": run.info.run_id,
            "model": info.model_uri,
        }


def main():
    mlflow.set_tracking_uri("sqlite:///sales.db")
    mlflow.set_experiment("orders")
    data = Path("data/orders.csv")
    generate(data)
    runs = []
    for width in (12, 24):
        for lr in (0.005, 0.02):
            params = {
                "seed": 42,
                "width": width,
                "lr": lr,
                "epochs": 100,
                "batch_size": 16,
            }
            runs.append(experiment(data, params))
    runs.sort(key=lambda row: row["rmse"])
    with open("reports/runs.csv", "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=runs[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(runs)
    print(runs[0])


if __name__ == "__main__":
    main()
