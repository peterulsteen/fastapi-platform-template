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

# Apply all pending Alembic migrations.
migrate:
    uv run alembic upgrade head

# Open a psql session against the running Postgres container.
psql:
    docker compose --env-file .env.shared exec postgres psql -U postgres

# Start the full stack (app + migrations + Postgres).
compose-up:
    docker compose --env-file .env.shared up --build

# Stop and remove all running stack containers.
down:
    docker compose --env-file .env.shared --profile observability down

# Follow log output from all running stack containers.
logs:
    docker compose --env-file .env.shared logs -f

# Start the full stack with observability (app + Postgres + Jaeger + Prometheus + Grafana).
observability-up:
    docker compose --env-file .env.shared --profile observability up --build

# Open Grafana in the default browser (run observability-up first).
grafana:
    open http://localhost:3000

# Open Jaeger in the default browser (run observability-up first).
jaeger:
    open http://localhost:16686

# Open Prometheus in the default browser (run observability-up first).
prometheus:
    open http://localhost:9090
