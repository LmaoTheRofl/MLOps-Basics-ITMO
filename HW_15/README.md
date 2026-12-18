# ДЗ 15. Ежедневная обработка заказов в Apache Airflow

`wait_for_csv → extract → transform → load`

Вход — `HW_3/data/raw.csv`. Для каждого номера заказа сохраняется первая строка
с положительными целыми значениями. Выручка равна количеству товаров,
умноженному на цену за единицу.

```bash
uv sync --locked
export AIRFLOW_HOME="$PWD/.airflow"
uv run pytest -q
(cd ../HW_3 && uv run --locked dvc repro)
mkdir -p output
export AIRFLOW_UID=$(id -u)
docker compose up -d --wait
docker compose exec airflow airflow dags unpause sales_etl
docker compose exec airflow airflow dags list-runs -d sales_etl
```

Расписание — ежедневно в 00:00 UTC. Интерфейс — http://localhost:8080.

```bash
docker compose exec airflow airflow dags trigger sales_etl
docker compose exec airflow airflow dags list-runs -d sales_etl
cmp output/processed.csv ../HW_3/data/processed.csv
cmp output/metrics.json ../HW_3/reports/metrics.json
docker compose down
```
