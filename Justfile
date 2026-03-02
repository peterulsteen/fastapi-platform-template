set shell := ["bash", "-uc"]

# Run the API locally with autoreload.
dev:
    uv run fastapi dev src/fastapi_ecs_reference/main.py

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
