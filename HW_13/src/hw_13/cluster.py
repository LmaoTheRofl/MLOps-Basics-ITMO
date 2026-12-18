import json
import secrets
import subprocess
from contextlib import contextmanager
from pathlib import Path

import requests

CONFIG = Path("../HW_13/.venv/kubeconfig")
MODEL = Path("../HW_8/models/sales.onnx")


class Sales:
    def __init__(self):
        self.namespace = "sales-" + secrets.token_hex(4)
        self.key = secrets.token_hex(20)
        self.cmd = ["kubectl", "--kubeconfig", CONFIG, "-n", self.namespace]

    def kubectl(self, *args, data=None):
        return subprocess.check_output(
            [*self.cmd, *args], input=data, text=True
        ).strip()

    def get(self, resource):
        return json.loads(self.kubectl("get", resource, "-o", "json"))

    def prepare(self, request):
        self.kubectl("create", "namespace", self.namespace)
        request.addfinalizer(self.cleanup)
        self.kubectl(
            "create",
            "secret",
            "generic",
            "sales-key",
            "--from-file=token=/dev/stdin",
            data=self.key,
        )
        self.kubectl(
            "create", "configmap", "initial-model", f"--from-file=sales.onnx={MODEL}"
        )

    def cleanup(self):
        self.kubectl("delete", "namespace", self.namespace, "--timeout=120s")

    def ready(self):
        self.kubectl("rollout", "status", "deployment/sales", "--timeout=150s")

    def storage(self):
        claim = self.get("pvc/sales-volume")
        sha = self.kubectl(
            "exec", "deployment/sales", "--", "sha256sum", "/models/sales.onnx"
        )
        return claim["spec"]["volumeName"], sha.split()[0]

    @contextmanager
    def api(self):
        cmd = [*self.cmd, "port-forward", "service/sales", "--address=127.0.0.1", ":80"]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as process:
            try:
                address = process.stdout.readline().split()[2]
                yield f"http://{address}"
            finally:
                process.terminate()


def predict(url, key, size):
    return requests.post(
        url + "/predict",
        json={"orders": [[5, 175]] * size},
        headers={"X-API-Key": key},
        timeout=10,
    )
