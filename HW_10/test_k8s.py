import pathlib

import kubernetes_validate
import pytest
import yaml

documents = list(yaml.safe_load_all(pathlib.Path("k8s.yaml").read_text()))
objects = {doc["kind"]: doc for doc in documents}
deployment = objects["Deployment"]["spec"]
template = deployment["template"]
pod = template["spec"]


@pytest.mark.parametrize("doc", documents, ids=lambda doc: doc["kind"])
def test_schema(doc):
    kubernetes_validate.validate(doc, "1.35.0", strict=True)


def test_service():
    service = objects["Service"]["spec"]
    assert service["selector"] == deployment["selector"]["matchLabels"]
    assert service["selector"] == template["metadata"]["labels"]
    assert (
        service["ports"][0]["targetPort"]
        == pod["containers"][0]["ports"][0]["containerPort"]
    )


def test_rollout():
    strategy = deployment["strategy"]["rollingUpdate"]
    assert strategy["maxUnavailable"] == 0
    assert strategy["maxSurge"] == 1
    api = pod["containers"][0]
    assert api["readinessProbe"]["httpGet"]["path"] == "/health"
    assert api["livenessProbe"]["httpGet"]["path"] == "/health"
    assert api["volumeMounts"][0]["readOnly"]
