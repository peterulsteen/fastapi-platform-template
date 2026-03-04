set shell := ["bash", "-uc"]

# Run the API locally with autoreload.
dev:
    uv run fastapi dev src/fastapi_platform_template/main.py

test:
    uv run pytest

lint:
    uv run ruff check .

fix:
    uv run ruff check --fix

format:
    uv run ruff format .

typecheck:
    uv run pyright src/

check: lint typecheck test

# Run integration tests against a real Postgres instance.
# Start Postgres first with: just postgres-up
integration-test:
    FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/test \
        uv run pytest tests/test_db_integration.py tests/test_widgets_integration.py -v

# Start only the Postgres service (needed for integration tests and local DB work).
postgres-up:
    docker compose --env-file .env.shared up -d postgres

# Start the full stack (app + migrations + Postgres).
compose-up:
    docker compose --env-file .env.shared up --build

# Start the full stack with observability (app + Postgres + Jaeger).
observability-up:
    docker compose --env-file .env.shared --profile observability up --build
