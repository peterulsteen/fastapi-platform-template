FROM python:3.14-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Install uv in the builder stage
RUN pip install --no-cache-dir uv

# Install dependencies (cached as long as lockfiles don't change)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copy application code
COPY src ./src


FROM python:3.14-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app/src" \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Non-root user
RUN addgroup --system --gid 10001 app \
    && adduser --system --uid 10001 --ingroup app app

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/src /app/src

USER app
EXPOSE 8000

CMD ["uvicorn", "fastapi_ecs_reference.main:app", "--host", "0.0.0.0", "--port", "8000"]
