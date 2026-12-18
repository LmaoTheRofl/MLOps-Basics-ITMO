import csv
import json
from pathlib import Path

FIELDS = ["order_id", "quantity", "unit_price_rub"]


def extract(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def transform(rows):
    orders = {}
    for row in rows:
        values = [(row[field] or "").strip() for field in FIELDS]
        if not all(value.isdecimal() for value in values):
            continue
        order_id, quantity, price = map(int, values)
        if min(order_id, quantity, price) == 0 or order_id in orders:
            continue
        orders[order_id] = {
            "order_id": order_id,
            "quantity": quantity,
            "unit_price_rub": price,
            "revenue_rub": quantity * price,
        }
    return list(orders.values())


def load(rows, directory):
    output = Path(directory)
    output.mkdir(exist_ok=True, parents=True)
    with (output / "processed.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=FIELDS + ["revenue_rub"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)

    total = sum(row["revenue_rub"] for row in rows)
    metrics = {
        "orders": len(rows),
        "units": sum(row["quantity"] for row in rows),
        "total_revenue_rub": total,
        "average_order_rub": round(total / len(rows), 2) if rows else 0,
    }
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    return metrics
