# ДЗ 14. Helm

Кластер и образы — из ДЗ 13. Команды из `HW_14`, Helm 3 и kubectl 1.35.

```bash
uv sync --locked
export PATH="$PWD/.venv/bin:$PATH"
export KUBECONFIG="$PWD/../HW_13/.venv/kubeconfig"
helm lint ./sales
helm template sales ./sales -f small.yaml
uv run --locked pytest -q --junitxml=reports/helm.xml
```

Тест создаёт отдельный namespace и сверяет том и SHA-256 модели при обновлении и откате.

## Ручной запуск

```bash
ns=sales-$(openssl rand -hex 4)
kubectl create namespace "$ns"
openssl rand -hex 24 | tr -d '\n' | kubectl -n "$ns" create secret generic sales-key --from-file=token=/dev/stdin
kubectl -n "$ns" create configmap initial-model --from-file=sales.onnx=../HW_8/models/sales.onnx
helm install sales ./sales -n "$ns" --wait
helm upgrade sales ./sales -n "$ns" -f small.yaml --wait
helm rollback sales 1 -n "$ns" --wait
helm history sales -n "$ns"
helm uninstall sales -n "$ns" --wait
kubectl delete namespace "$ns"
```
