FROM ghcr.io/astral-sh/uv:0.13.1 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app/HW_8
ENV PATH="/app/HW_8/.venv/bin:$PATH" MODEL_PATH=/models/sales.onnx
COPY HW_8/uv.lock HW_8/pyproject.toml HW_8/README.md ./
COPY HW_4 /app/HW_4
COPY HW_7 /app/HW_7
RUN --mount=type=cache,target=/app/HW_8/.uv-cache uv sync --frozen --no-default-groups --group train --no-install-project
COPY HW_8/train.py .
ARG REVISION=local
ENV REVISION=$REVISION
CMD ["python", "train.py"]
