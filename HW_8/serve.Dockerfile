FROM ghcr.io/astral-sh/uv:0.13.1 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app/HW_8
ENV PATH="/app/HW_8/.venv/bin:$PATH" MODEL_PATH=/models/sales.onnx
COPY HW_8/uv.lock HW_8/pyproject.toml HW_8/README.md ./
RUN --mount=type=cache,target=/app/HW_8/.uv-cache uv sync --frozen --no-default-groups --no-install-project
COPY HW_8/src ./src
ENV PYTHONPATH=/app/HW_8/src
USER 10001
EXPOSE 8000
CMD ["uvicorn", "hw_8.api:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
