# ДЗ 4. Тестирование модели продаж

```bash
uv sync --locked
uv run python -m hw_4
cmp data/orders.csv ../HW_3/data/processed.csv
uv run pytest
uv run pytest -m unit --no-cov
uv run pytest -m integration --no-cov
uv run pytest -m e2e --no-cov
```

Выручка заказа в рублях. Разбиение 80/20, seed 42, порог покрытия 85%.
