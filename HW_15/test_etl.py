import json

from sales_data import extract, load, transform


def test_clean_orders(tmp_path):
    source = tmp_path / "raw.csv"
    source.write_text(
        "order_id,quantity,unit_price_rub\n"
        "1,2,100\n"
        "1,2,100\n"
        "2,,50\n"
        "2,3, 50\n"
        "3,0,70\n"
        "4,1,-100\n"
        "5,abc,50\n"
    )
    rows = transform(extract(source))
    assert [row["order_id"] for row in rows] == [1, 2]
    assert [row["revenue_rub"] for row in rows] == [200, 150]
    load(rows, tmp_path)
    assert extract(tmp_path / "processed.csv")[1]["revenue_rub"] == "150"
    assert json.loads((tmp_path / "metrics.json").read_text()) == {
        "orders": 2,
        "units": 5,
        "total_revenue_rub": 350,
        "average_order_rub": 175,
    }


def test_empty_orders(tmp_path):
    metrics = load([], tmp_path)
    assert metrics["average_order_rub"] == 0
    assert extract(tmp_path / "processed.csv") == []


def test_dag():
    from sales_etl import workflow

    assert workflow.schedule_interval == "@daily"
    assert workflow.task_ids == ["wait_for_csv", "extract", "transform", "load"]
    assert workflow.get_task("extract").upstream_task_ids == {"wait_for_csv"}
    assert workflow.get_task("transform").upstream_task_ids == {"extract"}
    assert workflow.get_task("load").upstream_task_ids == {"transform"}
