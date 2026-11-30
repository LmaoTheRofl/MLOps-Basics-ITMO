import numpy as np
import onnx
import onnxruntime as ort
import torch


def export(model, path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        samples[:2],
        path,
        input_names=["orders"],
        output_names=["rubles"],
        dynamic_axes={"orders": {0: "batch"}, "rubles": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(str(path))
    session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    with torch.no_grad():
        expected = model(samples).numpy()
    for size in (1, 7, len(samples)):
        actual = session.run(None, {"orders": samples[:size].numpy()})[0]
        np.testing.assert_allclose(actual, expected[:size], rtol=1e-5, atol=0.001)
    return float(np.max(np.abs(actual - expected)))
