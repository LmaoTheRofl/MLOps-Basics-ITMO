# ДЗ 6. Эксперименты DVC и профилирование

```bash
uv sync --locked
uv run dvc repro
uv run dvc exp run --queue -n small -S width=12
uv run dvc exp run --queue -n large -S width=48
uv run dvc exp run --queue -n step -S lr=0.01
uv run dvc exp run --run-all
uv run dvc exp show --no-pager
uv run dvc metrics show
uv run dvc plots show
cat results/profile.txt
cat results/profile.json
```

Профиль одной эпохи на CPU после прогрева — `results/trace.json`.
