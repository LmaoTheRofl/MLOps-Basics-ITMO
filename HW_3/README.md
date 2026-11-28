# ДЗ 3. Версионирование данных в DVC

```bash
uv sync --locked
uv run dvc repro
uv run dvc dag
uv run dvc metrics show
uv run dvc status

uv run dvc remote add --local --force -d localstorage /tmp/mlops-hw3-dvc-storage
uv run dvc push
uv run dvc pull
```

`data/raw.csv` → `data/processed.csv` → `reports/metrics.json`

При seed 42 получено 100 заказов на 133 817 ₽. Средний чек 1 338,17 ₽.
