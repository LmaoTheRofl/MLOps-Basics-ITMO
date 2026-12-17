# ДЗ 12. GitHub Actions

```bash
uv sync --locked
uv run bash lint.sh
uv run actionlint ../.github/workflows/ci.yml
uv run ty check report.py
uv run pytest
(cd ../HW_4 && uv run pytest)
(cd ../HW_6 && uv run dvc repro && uv run dvc plots show)
uv run python report.py ../HW_6/results/metrics.json --check
```

Матрица тестов отчёта — Ubuntu и Windows, Python 3.12 и 3.13.
Порог покрытия модели 85%. Порог RMSE 100 ₽.

Прикреплены скрин GitHub Actions и архивы. 