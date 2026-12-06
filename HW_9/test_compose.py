import json
import os
import subprocess

import pytest
import requests


@pytest.mark.parametrize("dev", [False, True])
def test_services(dev):
    command = ["docker", "compose", "-f", "compose.yaml"]
    if dev:
        command.extend(["-f", "compose.dev.yaml"])
    config = json.loads(
        subprocess.check_output(command + ["config", "--format", "json"])
    )
    api = config["services"]["api"]
    assert api["depends_on"]["train"]["condition"] == "service_completed_successfully"
    mounts = {entry["target"]: entry for entry in api["volumes"]}
    assert mounts["/models"]["read_only"]
    assert (
        mounts["/models"]["source"]
        == config["services"]["train"]["volumes"][0]["source"]
    )
    if dev:
        assert "--reload" in api["command"]
        assert mounts["/app/HW_8/src"]["type"] == "bind"


@pytest.mark.live
def test_api():
    url = os.getenv("API_URL", "http://127.0.0.1:8000")
    assert requests.get(f"{url}/health", timeout=5).json()["status"] == "ok"
    result = requests.post(f"{url}/predict", json={"orders": [[5, 175]]}, timeout=5)
    assert result.json()["rubles"] == pytest.approx([835.38], abs=0.1)
