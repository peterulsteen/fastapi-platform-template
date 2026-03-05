# fastapi-platform-template

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009485?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Python_3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenTelemetry-000000?style=for-the-badge&logo=opentelemetry&logoColor=white" />
  <img src="https://img.shields.io/badge/uv-000000?style=for-the-badge" />
</p>

A production-grade, cloud-native FastAPI service template. The artifact is a container image that runs anywhere -- ECS, Kubernetes, Cloud Run, or locally. Designed for platform and SRE teams who want a reference implementation that reflects real engineering standards: async-first, fully observable via OpenTelemetry, security-shifted-left, and automated from commit to published image.

---

## Using This Template

This repo is a [GitHub template repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template). Click **"Use this template"** to create a new repo pre-populated with this code.

After generating your repo, do a project-wide find-and-replace for:

| Find | Replace with |
|---|---|
| `fastapi-platform-template` | your project name (e.g. `my-service`) |
| `fastapi_platform_template` | your Python package name (e.g. `my_service`) |
| `FASTAPI_PLATFORM_TEMPLATE_` | your env var prefix (e.g. `MY_SERVICE_`) |

Then delete this section from the README and you're off.

---

## What This Is

An opinionated, batteries-included scaffold for a cloud-native Python service. The primary output is a container image -- where you deploy it is up to you.

- **Application layer:** Async FastAPI with SQLAlchemy 2.0 + asyncpg, structured JSON logging via structlog, Pydantic settings, consistent error envelopes, full CRUD with pagination
- **Observability:** OpenTelemetry auto-instrumentation (traces + metrics), OTLP export via environment variables, Prometheus metrics endpoint, structured JSON logs with trace ID propagation
- **Probes:** `/healthz` (liveness) and `/readyz` (readiness, checks DB connectivity) -- Kubernetes-native naming convention
- **Containerization:** Multi-stage Dockerfile with digest-pinned base images, non-root user, Gunicorn + Uvicorn workers, `HEALTHCHECK` instruction
- **CI/CD:** GitHub Actions -- lint, typecheck, unit tests, integration tests, security scanning, and automated image publish to GHCR on every merge to `main`
- **DevSecOps:** SAST (Bandit), container scanning (Trivy), IaC scanning (Checkov), secret detection (Gitleaks), automated dependency updates (RenovateBot)
- **Developer experience:** `uv` for dependency management, `ruff` for lint and format, `pyright` for static type checking, `pre-commit` hooks, `just` task runner

---

## Quickstart (local)

**Prerequisites:** Python 3.14, [`uv`](https://docs.astral.sh/uv/), [`just`](https://github.com/casey/just), Docker

```bash
git clone https://github.com/peterulsteen/fastapi-platform-template
cd fastapi-platform-template
uv sync
just dev
```

Run with Docker Compose (includes Postgres):

```bash
docker compose --env-file .env.shared up --build
```

Common commands via `just`:

```bash
just dev               # Run with autoreload
just test              # Run unit tests
just integration-test  # Run integration tests (requires Postgres -- see below)
just lint              # Ruff lint
just format            # Ruff format
just typecheck         # Pyright static type check
just check             # Lint + typecheck + unit tests combined
just migrate           # Apply pending Alembic migrations
just psql              # Open a psql session (requires running Postgres)
just compose-up        # Start full stack (app + Postgres)
just down              # Stop and remove all stack containers
just logs              # Follow log output from running containers
just observability-up  # Start full stack with Jaeger, Prometheus, Grafana
just jaeger            # Open Jaeger UI in browser
just prometheus        # Open Prometheus in browser
just grafana           # Open Grafana in browser
```

Database migrations:

```bash
just migrate                                                 # Apply migrations
uv run alembic revision --autogenerate -m "description"     # Create a new migration
```

---

## Configuration

All settings are environment variables using the prefix `FASTAPI_PLATFORM_TEMPLATE_` ([12-factor](https://12factor.net/config)). Local overrides via `.env` or `.env.local`.

| Variable | Default | Description |
|---|---|---|
| `FASTAPI_PLATFORM_TEMPLATE_APP_NAME` | `fastapi-platform-template` | Application name |
| `FASTAPI_PLATFORM_TEMPLATE_APP_VERSION` | `0.1.0` | Version string -- override with a git tag in CI/CD |
| `FASTAPI_PLATFORM_TEMPLATE_ENVIRONMENT` | `dev` | Environment name |
| `FASTAPI_PLATFORM_TEMPLATE_LOG_LEVEL` | `INFO` | Log level |
| `FASTAPI_PLATFORM_TEMPLATE_SHOW_ENVIRONMENT` | `false` | Include `environment` field in `/api/info` response |
| `FASTAPI_PLATFORM_TEMPLATE_CORS_ORIGINS` | `["*"]` | CORS allowed origins -- **restrict in production** |
| `FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL` | _(optional)_ | Async Postgres URL |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | _(optional)_ | OTLP collector endpoint (e.g. `http://localhost:4317`) |
| `OTEL_SERVICE_NAME` | `fastapi-platform-template` | Service name reported to your observability backend |
| `OTEL_TRACES_EXPORTER` | `otlp` | Trace exporter -- set to `none` to disable |
| `OTEL_METRICS_EXPORTER` | `otlp` | Metrics exporter -- set to `none` to disable |
| `OTEL_INSECURE` | `false` | Disable TLS for OTLP gRPC -- set to `true` for local collectors |

See `.env.example` for a complete reference.

---

## Architecture

```
src/fastapi_platform_template/
├── main.py          # App factory (create_app), async lifespan
├── settings.py      # Pydantic BaseSettings, env-prefixed config
├── db.py            # Async SQLAlchemy engine + session factory
├── models.py        # SQLAlchemy 2.0 declarative models
├── logging.py       # structlog JSON logging setup
└── api/
    ├── deps.py      # Shared FastAPI dependencies (get_session)
    ├── errors.py    # Consistent error envelope handlers
    ├── healthz.py   # GET /healthz  (liveness)
    ├── readyz.py    # GET /readyz   (readiness -- checks DB)
    ├── info.py      # GET /api/info
    ├── schemas.py   # Pydantic request/response schemas
    └── widgets.py   # GET|POST|PATCH|DELETE /api/widgets
```

Key design decisions:

- **App factory pattern** enables clean testing without global state
- **Async lifespan** manages DB engine, OTel provider setup, and connectivity check on startup/shutdown
- **`/healthz` vs `/readyz`** follow Kubernetes probe conventions -- liveness indicates the process is alive; readiness indicates it can serve traffic (DB reachable)
- **Error envelopes** return `{"error": {"code": "...", "message": "..."}}` consistently across all error types
- **OTel via environment variables** means zero code changes to switch observability backends -- works with Jaeger, Grafana Tempo, Honeycomb, AWS X-Ray, and any OTLP-compatible collector
- **Database is optional** -- the app starts cleanly without `DATABASE_URL` set, which simplifies local development and CI

---

## Observability

This service is instrumented with [OpenTelemetry](https://opentelemetry.io/) and emits **traces**, **metrics**, and **structured logs** out of the box.

### Traces

FastAPI auto-instrumentation captures every HTTP request as a trace span, including route, method, status code, and duration. SQLAlchemy instrumentation captures every database query as a child span. Traces are exported via OTLP to whatever backend you configure via `OTEL_EXPORTER_OTLP_ENDPOINT`.

### Metrics

A Prometheus-compatible `/metrics` endpoint is available for scraping. Request duration histograms, request counts by route and status code, and in-flight request gauges are included by default.

### Logs

All logs are emitted as structured JSON via `structlog`. Trace IDs and span IDs are injected into every log record automatically, enabling correlation between logs and traces in any backend that supports it (Grafana, Datadog, Honeycomb, etc.).

### Running locally with Jaeger

```bash
docker compose --profile observability up
```

Then open [http://localhost:16686](http://localhost:16686) to explore traces. The app automatically ships traces to the local Jaeger instance when `OTEL_EXPORTER_OTLP_ENDPOINT=http://jaeger:4317` is set in the Compose environment.

---

## Integration Tests

Integration tests exercise the full HTTP + database stack against a real Postgres instance. They are intentionally separate from the unit test suite.

**Local:**

```bash
just postgres-up        # Start Postgres in the background
just integration-test   # Run integration tests against it
```

Postgres version is defined once in `.env.shared` and referenced by `docker-compose.yml` and CI -- update it there to change it everywhere.

**CI:** Integration tests run automatically in GitHub Actions via a Postgres service container on every push and PR to `main`.

---

## Roadmap

### Phase 1 -- Core Application & Developer Tooling ✅

- [x] `src/` layout with proper package structure
- [x] App factory (`create_app()`) with async lifespan
- [x] 12-factor configuration via `pydantic-settings`
- [x] `/healthz` (liveness) and `/readyz` (readiness) endpoints
- [x] Standardized error handling and response envelopes
- [x] Structured JSON logging via `structlog`
- [x] Full CRUD resource (`/api/widgets`) with Pydantic schemas, pagination, and `PATCH`
- [x] CORS configuration
- [x] Unit tests for all endpoints
- [x] `uv` for dependency management with lockfile
- [x] `ruff` for lint and format
- [x] `pyright` for static type checking
- [x] `pre-commit` hooks: ruff, pyright, trailing whitespace, `pyproject-fmt`, `uv-lock` sync, `deptry`
- [x] `Justfile` for common developer commands

---

### Phase 2 -- Containerization ✅

- [x] Multi-stage Dockerfile (builder + runtime)
- [x] Non-root user (`uid/gid 10001`)
- [x] Dependency-layer caching (bind-mounted lockfiles + BuildKit cache mount)
- [x] Base images pinned by digest (kept current via RenovateBot)
- [x] Gunicorn + Uvicorn workers in production `CMD`
- [x] `HEALTHCHECK` instruction in Dockerfile (hitting `/healthz`)
- [x] Docker Compose with app + Postgres (healthcheck, named volume)
- [x] `.env.example` for local configuration reference
- [x] Async DB integration with Alembic migrations
- [x] Integration tests (API + database) -- see [Integration Tests](#integration-tests)

---

### Phase 3 -- Observability ✅

Production-grade visibility baked into the container image itself -- backend-agnostic and OTLP-native.

- [x] OpenTelemetry auto-instrumentation (FastAPI + SQLAlchemy)
- [x] OTLP exporter configuration via environment variables
- [x] Trace ID injection into structlog JSON log records
- [x] Prometheus metrics endpoint (`/metrics`) via `prometheus-fastapi-instrumentator`
- [x] Jaeger service in Docker Compose under an `observability` profile for local development
- [x] Grafana + Prometheus in Docker Compose under `observability` profile
- [x] Runbook template

---

### Phase 4 -- CI/CD & DevSecOps 📋

Automated pipelines from commit to published container image, with security gates shifted left.

- [ ] GitHub Actions -- CI pipeline:
  - [ ] Install dependencies with `uv`
  - [ ] Lint, typecheck (`pyright`), and format checks (`ruff`)
  - [ ] Unit tests
  - [ ] Integration tests (Postgres service container)
  - [ ] Docker build on every PR
- [ ] GitHub Actions -- publish pipeline (on merge to `main`):
  - [ ] Build and push to GHCR (`ghcr.io/peterulsteen/fastapi-platform-template`)
  - [ ] Tag with git SHA and `latest`
- [ ] Security scanning:
  - [ ] SAST: Bandit
  - [ ] Container scanning: Trivy (`CRITICAL,HIGH` fail threshold)
  - [ ] IaC scanning: Checkov
  - [ ] Secret detection: Gitleaks
- [ ] RenovateBot -- automated dependency updates (Python, Docker digest pins, GitHub Actions)
- [ ] CI status badge in README header

---

## Deployment

This template is deployment-target agnostic. The container image produced by this repo runs anywhere that can pull from GHCR. Deployment examples are maintained in separate repositories:

- Kubernetes + Helm -- _coming soon_
- AWS ECS Fargate + Terraform -- _planned_
- Google Cloud Run -- _planned_

---

## Tooling Decisions

| Tool | Purpose | Why |
|---|---|---|
| `uv` | Package management | Fastest resolver available; reproducible lockfile; replaces pip + venv |
| `ruff` | Lint + format | Single tool replacing flake8, isort, black; significantly faster |
| `pyright` | Static type checking | First-class async and SQLAlchemy support; powers Pylance; faster than mypy |
| `structlog` | Logging | Structured JSON logs with context binding; OTel trace ID injection |
| `pydantic-settings` | Configuration | Type-safe settings with env var support; integrates naturally with FastAPI |
| `anyio` | Async test runtime | Cleaner async test support than asyncio directly |
| `deptry` | Dependency hygiene | Catches unused, missing, and transitive dependency issues |
| `just` | Task runner | Simpler than Makefile; self-documenting commands |
| `pre-commit` | Git hooks | Enforces standards at commit time, not in CI |
| `RenovateBot` | Dependency updates | Automated PRs for all dependency types including Docker digest pins |
| OpenTelemetry | Observability | Vendor-neutral instrumentation; OTLP export to any compatible backend |

---

## License

MIT
