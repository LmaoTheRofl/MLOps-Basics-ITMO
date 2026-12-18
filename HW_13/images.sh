set -eu

docker compose -f ../HW_9/compose.yaml config --quiet
docker compose -f ../HW_9/compose.yaml -f ../HW_9/compose.dev.yaml config --quiet
docker build --network=host -t orders-api:local -f ../HW_8/serve.Dockerfile ..
docker run --rm orders-api:local python -c "from hw_8.api import create_app; import importlib.util; assert importlib.util.find_spec('torch') is None"
docker build -t orders-secure:local ../HW_11
