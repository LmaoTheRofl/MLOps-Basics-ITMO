# ДЗ 13. CI и проверка Kubernetes

Docker, kind 0.31, kubectl 1.35 и uv. Команды из `HW_13`.

```bash
uv sync --locked
(cd ../HW_8 && uv run --locked python train.py)
bash images.sh
bash cluster.sh
uv run --locked pytest -q --junitxml=reports/kubernetes.xml
```

Тест создаёт временный namespace для манифестов ДЗ 11 и удаляет его после проверки.
Кластер `sales-ci` используется и в ДЗ 14.

```bash
uv run kind delete cluster --name sales-ci --kubeconfig .venv/kubeconfig
```

В GitHub Actions отчёты JUnit сохраняются в артефактах `coverage` и `kubernetes`.
