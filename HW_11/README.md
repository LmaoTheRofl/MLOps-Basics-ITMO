# ДЗ 11. Конфигурация и хранилище

```bash
uv sync --locked
(cd ../HW_7 && uv run python registry.py)
uv run pytest

# Кластер orders и образ orders-api:local из ДЗ 10
export PATH="$PWD/.venv/bin:$PATH"
export KUBECONFIG="$PWD/../HW_10/.venv/orders.kubeconfig"
docker build -t orders-secure:local .
kind load docker-image orders-secure:local --name orders
kubectl create namespace receipts
key=$(openssl rand -hex 24)
printf '%s' "$key" | kubectl -n receipts create secret generic sales-key --from-file=token=/dev/stdin
kubectl -n receipts apply -f storage.yaml
kubectl -n receipts create configmap initial-model --from-file=sales.onnx=../HW_7/models/champion.onnx
kubectl -n receipts apply -f upload.yaml
kubectl -n receipts wait --for=condition=complete job/upload --timeout=120s
kubectl -n receipts delete configmap initial-model
kubectl -n receipts apply -f k8s.yaml
kubectl -n receipts rollout status deployment/sales
kubectl -n receipts get pods,pvc,quota
kubectl -n receipts port-forward svc/sales 8001:80 &
forward=$!
```

```bash
url=http://127.0.0.1:8001/predict
batch='{"orders":[[2,62],[5,175]]}'
curl -i "$url" -H 'Content-Type: application/json' -d "$batch"
curl -i "$url" -H 'Content-Type: application/json' -H "X-API-Key: $key" -d "$batch"
kill "$forward"

kubectl -n receipts patch configmap settings --type merge -p '{"data":{"MAX_BATCH":"1"}}'
kubectl -n receipts rollout restart deployment/sales
kubectl -n receipts rollout status deployment/sales
kubectl -n receipts get pvc
kubectl -n receipts exec deployment/sales -- sha256sum /models/sales.onnx
kubectl -n receipts port-forward svc/sales 8001:80 &
forward=$!
curl --retry-connrefused --retry 5 -i "$url" -H 'Content-Type: application/json' -H "X-API-Key: $key" -d "$batch"
kill "$forward"
kubectl -n receipts scale deployment/sales --replicas=5
kubectl -n receipts get events --field-selector reason=FailedCreate
kubectl -n receipts scale deployment/sales --replicas=2
```
