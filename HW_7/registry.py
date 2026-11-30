from pathlib import Path

import mlflow
import numpy as np
import onnx
import onnxruntime as ort
from hw_4.log import digest, record
from hw_4.sales import generate, load, train

from hw_7.export import export

name = "order-revenue"
mlflow.set_tracking_uri("sqlite:///registry.db")
mlflow.set_experiment("export")
client = mlflow.MlflowClient()
data = Path("data/orders.csv")
generate(data)
_, samples, _ = load(data, 42)

versions = []
for width in (12, 24):
    params = {"seed": 42, "width": width, "lr": 0.02, "epochs": 100, "batch_size": 16}
    with mlflow.start_run() as run:
        model, history = train(data, **params)
        path = Path(f"models/net-{width}.onnx")
        error = export(model, path, samples)
        rmse = history[-1]["rmse"]
        mlflow.log_params(params)
        mlflow.log_metrics({"rmse": rmse, "max_error": error})
        mlflow.set_tag("data_sha256", digest(data))
        info = mlflow.onnx.log_model(
            onnx.load(path),
            name="orders",
            input_example=samples[:2].numpy(),
            pip_requirements=[
                f"onnxruntime=={ort.__version__}",
                f"onnx=={onnx.__version__}",
            ],
            save_as_external_data=False,
        )
        version = mlflow.register_model(info.model_uri, name).version
        client.update_model_version(
            name, version, description=f"width={width}, RMSE={rmse:.2f} RUB"
        )
        versions.append((rmse, version))
        record(
            data,
            params,
            [path, info.model_uri],
            run_id=run.info.run_id,
            version=version,
            rmse=rmse,
            error=error,
            mlflow=mlflow.__version__,
        )
        print(version, rmse, error)

for alias, (_, version) in zip(["champion", "challenger"], sorted(versions)):
    client.set_registered_model_alias(name, alias, version)

best = mlflow.onnx.load_model(f"models:/{name}@champion")
onnx.save(best, "models/champion.onnx")
session = ort.InferenceSession(
    best.SerializeToString(), providers=["CPUExecutionProvider"]
)
orders = np.array([[2, 62], [5, 175]], dtype=np.float32)
print(session.run(None, {"orders": orders})[0])
