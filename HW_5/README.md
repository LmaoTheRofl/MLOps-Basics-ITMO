# ДЗ 5. Эксперименты в MLflow

```bash
uv sync --locked
uv run python -m hw_5.track
cat reports/runs.csv
uv run mlflow ui --backend-store-uri sqlite:///sales.db --host 127.0.0.1
```

Эксперимент `orders`, seed 42, 100 эпох, батч 16.
