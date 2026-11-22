"""Aggregate processed orders into DVC metrics."""

import json
from pathlib import Path

from hw_3.common import read_csv, record_run


def main():
    with record_run("summarize", ["data/processed.csv"], ["reports/metrics.json"]):
        rows = read_csv("data/processed.csv")
        total = sum(int(row["revenue_rub"]) for row in rows)
        metrics = {
            "orders": len(rows),
            "units": sum(int(row["quantity"]) for row in rows),
            "total_revenue_rub": total,
            "average_order_rub": round(total / len(rows), 2),
        }
        Path("reports").mkdir(exist_ok=True)
        Path("reports/metrics.json").write_text(
            json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
