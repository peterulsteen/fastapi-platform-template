# AI Coding Agent Instructions

## Project Overview
A production-ready FastAPI microservice starter template with AWS deployment via Terraform and GitHub Actions automation. Single-file server implementation currently expanding toward multi-module architecture.

## Architecture & Key Concepts

### Project Structure
- **`src/fastapi_aws_starter/main.py`**: Single FastAPI app factory with lifespan context manager for future infrastructure setup (DB, telemetry, etc.)
- **`tests/test_root.py`**: Test client integration tests following pytest conventions
- **`pyproject.toml`**: Python project config with uv lock; manages dev dependencies and test paths

### FastAPI Setup Pattern
The app uses a factory pattern with `create_app()` returning a configured FastAPI instance. The `lifespan` context manager is the entry point for startup/shutdown hooks—use this for initializing external services rather than top-level code.

```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # startup
    yield
    # shutdown
```

## Development Workflow

### Testing
Run tests with: `pytest tests/` (configured in `pyproject.toml` with pythonpath=["src"])
Test imports use the package name directly: `from fastapi_aws_starter.main import app`

### Known Issues
- **Test-Code Mismatch**: `test_root.py` expects response `{"message": "Hello, world!"}` but `main.py` returns `{"message": "Hello World"}`. Align these when fixing.
- Duplicate route decorator on GET "/" in main.py should be removed

## Patterns & Conventions

### Type Hints
Uses modern Python type hints (requires 3.14+). Return types are explicit (`dict[str, str]`, `AsyncIterator[None]`). Follow this style in new code.

### Async/Await
All route handlers are async by default. Maintain this convention for future routes.

### Project Configuration
- Uses `uv` for dependency management (modern replacement for pip/poetry)
- Python 3.14+ requirement (check `.python-version` file for exact version)
- Dev dependencies isolated in `[dependency-groups.dev]` section

## Integration Points

### Future Infrastructure
The TODO comment in `lifespan()` indicates planned:
- Database connections
- Telemetry/observability setup
- These should be initialized in the lifespan context, not in route handlers

### AWS Deployment
Infrastructure-as-code will be Terraform-based (implied by repo description). GitHub Actions will handle CI/CD—watch for workflow files as they're added.

## Code Standards

- No type checking mode enabled in VS Code (see `.vscode/settings.json`)—maintain flexibility but add type hints anyway
- FastAPI[standard] includes all common dependencies; prefer built-ins over external packages
- Keep endpoints stateless; use lifespan for stateful resources
