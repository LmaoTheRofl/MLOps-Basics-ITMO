"""CSV helpers and a local execution log (separate from DVC outputs)."""

import csv
import hashlib
import json
import platform
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def hashes(paths):
    return {
        str(path): hashlib.sha256(Path(path).read_bytes()).hexdigest()
        for path in paths
        if Path(path).is_file()
    }


@contextmanager
def record_run(stage, inputs, outputs):
    """Record executed stages, including failures; cache hits execute no code."""
    record = {
        "stage": stage,
        "started_at": datetime.now(UTC).isoformat(),
        "git_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "git_dirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], text=True)
        ),
        "code_sha256": hashes(
            [*Path("src/hw_3").glob("*.py"), "pyproject.toml", "uv.lock", "dvc.yaml"]
        ),
        "versions": {
            "python": platform.python_version(),
            "dvc": version("dvc"),
            "uv": subprocess.check_output(["uv", "--version"], text=True).strip(),
        },
        "inputs_sha256": hashes(inputs),
        "output_paths": outputs,
        "status": "failed",
    }
    try:
        record["params"] = json.loads(Path("params.json").read_text())
        yield record["params"]
        record["status"] = "ok"
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        record["outputs_sha256"] = hashes(outputs)
        Path("reports").mkdir(exist_ok=True)
        with open("reports/runs.jsonl", "a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\n")
