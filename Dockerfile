# Multi-stage build for the Clinical MCP Server.
# Final image is < 100MB and runs as non-root.

# --- Build stage ---
FROM python:3.12-slim AS builder

WORKDIR /build

COPY pyproject.toml ./
COPY server/ ./server/

RUN pip install --no-cache-dir --upgrade pip build && \
    pip wheel --no-cache-dir --no-deps --wheel-dir /wheels .

# --- Runtime stage ---
FROM python:3.12-slim

RUN useradd --create-home --shell /bin/bash mcp

WORKDIR /app

COPY --from=builder /wheels /wheels
COPY pyproject.toml ./

RUN pip install --no-cache-dir /wheels/*.whl && \
    rm -rf /wheels && \
    pip install --no-cache-dir \
        mcp>=1.0.0 \
        pydantic>=2.9.0 \
        structlog>=24.4.0 \
        "python-jose[cryptography]>=3.3.0" \
        httpx>=0.27.0

USER mcp

# Default transport is stdio. Override with `--transport http --port 8765` if running over HTTP.
ENTRYPOINT ["clinical-mcp-server"]
