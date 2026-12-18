from datetime import UTC, datetime, timedelta

from airflow.decorators import dag, task
from airflow.sensors.filesystem import FileSensor
from sales_data import extract, load, transform


@dag(
    schedule="@daily",
    start_date=datetime(2026, 1, 1, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=1)},
)
def sales_etl():
    ready = FileSensor(
        task_id="wait_for_csv",
        fs_conn_id="fs_default",
        filepath="raw.csv",
        poke_interval=15,
        timeout=600,
        mode="reschedule",
    )
    rows = task(extract)("/opt/airflow/input/raw.csv")
    ready >> rows
    orders = task(transform)(rows)
    task(load)(orders, "/opt/airflow/output")


workflow = sales_etl()
