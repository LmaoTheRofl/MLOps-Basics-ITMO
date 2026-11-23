import hashlib
import json
import platform
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import torch


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(data, params, outputs, reports=Path("reports"), **details):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True)
    entry = {
        "time": datetime.now(UTC).isoformat(),
        "revision": revision.strip(),
        "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"])),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "lock_sha256": digest("uv.lock"),
        "data": str(data),
        "data_sha256": digest(data),
        "params": params,
        "outputs": list(map(str, outputs)),
        **details,
    }
    reports.mkdir(exist_ok=True)
    with (reports / "runs.jsonl").open("a") as stream:
        stream.write(json.dumps(entry) + "\n")
