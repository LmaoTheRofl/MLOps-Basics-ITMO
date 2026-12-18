set -eu

name=${1:-sales-ci}
export PATH="$PWD/.venv/bin:$PATH"
export KUBECONFIG="$PWD/.venv/kubeconfig"

kind create cluster --name "$name" --image kindest/node:v1.35.0 --wait 120s
kind load docker-image orders-api:local orders-secure:local --name "$name"
node=$(docker inspect -f '{{.NetworkSettings.Networks.kind.IPAddress}}' "$name-control-plane")
kubectl config set-cluster "kind-$name" --server="https://$node:6443"
kubectl get nodes
