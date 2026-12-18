import hashlib

import requests

from hw_13.cluster import MODEL, Sales, predict


def test_deployment(request):
    app = Sales()
    app.prepare(request)
    run = app.kubectl
    run("apply", "-f", "../HW_11/storage.yaml")
    run("apply", "-f", "../HW_11/upload.yaml")
    run("wait", "--for=condition=complete", "job/upload", "--timeout=120s")
    run("delete", "configmap", "initial-model")
    run("apply", "-f", "../HW_11/k8s.yaml")
    app.ready()

    with app.api() as url:
        assert requests.get(url + "/health", timeout=5).status_code == 200
        assert predict(url, None, 1).status_code == 401
        assert predict(url, "wrong", 1).status_code == 401
        response = predict(url, app.key, 2)
        assert response.status_code == 200
        assert len(response.json()["rubles"]) == 2

    volume, digest = app.storage()
    assert digest == hashlib.sha256(MODEL.read_bytes()).hexdigest()
    run(
        "patch",
        "configmap",
        "settings",
        "--type=merge",
        "-p",
        '{"data":{"MAX_BATCH":"1"}}',
    )
    run("rollout", "restart", "deployment/sales")
    app.ready()
    assert app.storage() == (volume, digest)
    with app.api() as url:
        assert predict(url, app.key, 1).status_code == 200
        assert predict(url, app.key, 2).status_code == 422

    quota = app.get("resourcequota/budget")["spec"]["hard"]
    assert quota["pods"] == "4"
    limits = app.get("limitrange/defaults")["spec"]["limits"][0]
    assert limits["default"] == {"cpu": "500m", "memory": "256Mi"}
    run("scale", "deployment/sales", "--replicas=5")
    run("wait", "--for=condition=ReplicaFailure", "deployment/sales", "--timeout=90s")
    run(
        "wait",
        "--for=jsonpath={.status.readyReplicas}=4",
        "deployment/sales",
        "--timeout=90s",
    )
    events = run("get", "events", "--field-selector", "reason=FailedCreate")
    assert "exceeded quota: budget" in events
    assert app.get("resourcequota/budget")["status"]["used"]["pods"] == "4"
