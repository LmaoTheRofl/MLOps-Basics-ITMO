import os
from pathlib import Path
from secrets import token_hex

import kubernetes_validate
import pytest
import yaml
from fastapi.testclient import TestClient

from secure import create_app

docs = list(yaml.safe_load_all(Path("storage.yaml").read_text()))
docs.extend(yaml.safe_load_all(Path("k8s.yaml").read_text()))
upload = yaml.safe_load(Path("upload.yaml").read_text())


@pytest.mark.parametrize("doc", [*docs, upload], ids=lambda d: d["kind"])
def test_schema(doc):
    kubernetes_validate.validate(doc, "1.35.0", strict=True)


def test_storage():
    resources = {doc["kind"]: doc for doc in docs}
    pod = resources["Deployment"]["spec"]["template"]["spec"]
    claim = resources["PersistentVolumeClaim"]["metadata"]["name"]
    assert pod["volumes"][0]["persistentVolumeClaim"]["claimName"] == claim
    assert pod["containers"][0]["volumeMounts"][0]["readOnly"]
    volumes = upload["spec"]["template"]["spec"]["volumes"]
    assert volumes[1]["persistentVolumeClaim"]["claimName"] == claim


def test_access(monkeypatch):
    key = token_hex(16)
    monkeypatch.setenv("API_KEY", key)
    monkeypatch.setenv("MODEL_PATH", "../HW_7/models/champion.onnx")
    monkeypatch.setenv("MAX_BATCH", "1")
    client = TestClient(create_app())
    order = {"orders": [[5, 175]]}
    assert client.get("/health").status_code == 200
    assert client.post("/predict", json=order).status_code == 401
    client.headers["X-API-Key"] = "incorrect"
    assert client.post("/predict", json=order).status_code == 401
    client.headers["X-API-Key"] = os.environ["API_KEY"]
    assert client.post("/predict", json=order).status_code == 200
    many = {"orders": [[5, 175], [2, 62]]}
    assert client.post("/predict", json=many).status_code == 422
