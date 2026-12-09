# ДЗ 10. Kubernetes

```bash
uv sync --locked
uv run pytest
export PATH="$PWD/.venv/bin:$PATH"
export KUBECONFIG="$PWD/.venv/orders.kubeconfig"
(cd ../HW_7 && uv run python registry.py)
docker build --network=host -t orders-api:local -f ../HW_8/serve.Dockerfile ..
kind create cluster --name orders --image kindest/node:v1.35.0
node=$(docker inspect -f '{{.NetworkSettings.Networks.kind.IPAddress}}' orders-control-plane)
kubectl config set-cluster kind-orders --server="https://$node:6443"
kind load docker-image orders-api:local --name orders
kubectl create configmap sales-models \
  --from-file=v1.onnx=../HW_7/models/net-12.onnx \
  --from-file=v2.onnx=../HW_7/models/net-24.onnx
kubectl apply -f k8s.yaml
kubectl rollout status deployment/sales
kubectl wait --for=condition=Ready pod/client --timeout=90s
kubectl get pods,svc
kubectl delete pod "$(kubectl get pod -l app=sales -o jsonpath='{.items[0].metadata.name}')"
kubectl rollout status deployment/sales
kubectl scale deployment/sales --replicas=4
kubectl rollout status deployment/sales

kubectl exec -i client -- python - < probe.py &
probe=$!
kubectl set env deployment/sales MODEL_VERSION=v2 MODEL_PATH=/models/v2.onnx
kubectl rollout status deployment/sales
wait "$probe"
kubectl exec -i client -- python - < probe.py &
probe=$!
kubectl rollout undo deployment/sales
kubectl rollout status deployment/sales
wait "$probe"
kubectl exec client -- python -c "from urllib.request import urlopen; print(urlopen('http://sales/health').read())"
kubectl port-forward svc/sales 8000:80
```
