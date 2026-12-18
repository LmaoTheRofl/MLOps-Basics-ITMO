import hashlib
import subprocess

from hw_13.cluster import CONFIG, MODEL, Sales, predict


def test_release(request):
    app = Sales()
    app.prepare(request)

    def helm(*args):
        subprocess.run(
            [
                "helm",
                "--kubeconfig",
                CONFIG,
                "-n",
                app.namespace,
                *args,
                "--wait",
                "--timeout",
                "3m",
            ],
            check=True,
        )

    def check(replicas, status):
        app.ready()
        deployment = app.get("deployment/sales")
        assert deployment["status"]["readyReplicas"] == replicas
        with app.api() as url:
            assert predict(url, app.key, 1).status_code == 200
            assert predict(url, app.key, 2).status_code == status
        return app.storage()

    helm("install", "sales", "./sales")
    storage = check(2, 200)
    assert storage[1] == hashlib.sha256(MODEL.read_bytes()).hexdigest()
    app.kubectl("delete", "configmap", "initial-model")

    helm("upgrade", "sales", "./sales", "-f", "small.yaml")
    assert check(1, 422) == storage

    helm("rollback", "sales", "1")
    assert check(2, 200) == storage

    helm("uninstall", "sales")
    assert not app.get("deployments")["items"]
    assert not app.get("services")["items"]
