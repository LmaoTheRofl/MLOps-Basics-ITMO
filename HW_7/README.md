# ДЗ 7. Реестр моделей и ONNX

```bash
uv sync --locked
uv run python registry.py
uv run mlflow ui --backend-store-uri sqlite:///registry.db --host 127.0.0.1
```

`models:/order-revenue@champion` → `models/champion.onnx`

Алиас `champion` получает модель с меньшей RMSE, вторая — `challenger`.
Размеры батча для сравнения PyTorch и ONNX — 1, 7 и 20.
