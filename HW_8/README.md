# ДЗ 8. Docker

```bash
uv sync --locked
uv run python train.py
uv run pytest -q

export REVISION=$(git rev-parse HEAD)
time docker build --network=host -t orders-train:local -f train.Dockerfile --build-arg REVISION ..
time docker build --network=host -t orders-api:local -f serve.Dockerfile ..
docker image ls 'orders-*'
docker volume create sales
docker run --rm -v sales:/models orders-train:local
docker run -d --name sales-api -p 127.0.0.1:8000:8000 -v sales:/models:ro orders-api:local
docker exec sales-api python -c "import importlib.util; assert importlib.util.find_spec('torch') is None"
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' sales-api)
curl -fsS --retry-connrefused --retry 5 "http://$ip:8000/health"
curl -fsS "http://$ip:8000/predict" -H 'Content-Type: application/json' -d '{"orders":[[2,62],[5,175]]}'
docker stop sales-api
docker rm sales-api
```

Входная пара — количество и цена за единицу в рублях.
