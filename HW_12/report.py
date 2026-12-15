import argparse
import json
from pathlib import Path


def acceptable(metrics: dict[str, float]) -> bool:
    return 0 <= metrics["rmse"] <= 100


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    metrics = json.loads(args.file.read_text())
    print(f"RMSE = {metrics['rmse']:.2f} RUB, MAE = {metrics['mae']:.2f} RUB")
    if args.check:
        parser.exit(int(not acceptable(metrics)))
