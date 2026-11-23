import argparse
import json
from pathlib import Path

import torch

from hw_4.log import record
from hw_4.sales import generate, train


def main(root):
    path = root / "data/orders.csv"
    params = {"seed": 42, "width": 24, "lr": 0.02, "epochs": 100, "batch_size": 16}
    generate(path)
    model, history = train(path, **params)
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    torch.save(model.state_dict(), reports / "model.pt")
    scores = json.dumps(history[-1], indent=2)
    (reports / "metrics.json").write_text(scores + "\n")
    record(path, params, [reports / "model.pt", reports / "metrics.json"], reports)
    print(scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("."))
    main(parser.parse_args().output)
