# ДЗ 9. Docker Compose

```bash
uv sync --locked
uv run pytest
export REVISION=$(git rev-parse HEAD)
docker compose up -d
docker compose ps -a
docker compose logs train
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(docker compose ps -q api)")
API_URL="http://$ip:8000" uv run pytest -m live
docker compose down

docker compose -f compose.yaml -f compose.dev.yaml up -d
docker compose logs api
docker compose down
```
