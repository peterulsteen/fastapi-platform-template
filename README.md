# fastapi-ecs-reference

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009485?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Python_3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/AWS_ECS_Fargate-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white" />
  <img src="https://img.shields.io/badge/Terraform-844FBA?style=for-the-badge&logo=terraform&logoColor=white" />
  <img src="https://img.shields.io/badge/uv-000000?style=for-the-badge" />
</p>

A production-grade FastAPI service scaffold with everything needed to deploy confidently to AWS ECS Fargate. Clone it, configure it, and you have a real deployment. Designed to demonstrate modern platform engineering practices for a cloud-native Python service: async-first, security-shifted-left, fully observable, and automated from commit to production.

---

## What This Is

This is an opinionated, batteries-included scaffold covering the full stack from local developer experience to AWS production deployment:

- **Application layer:** Async FastAPI with SQLAlchemy 2.0 + asyncpg, structured JSON logging, Pydantic settings, consistent error envelopes
- **Containerization:** Multi-stage Dockerfile with digest-pinned base images, non-root user, Gunicorn + Uvicorn workers, container health check
- **Infrastructure:** Terraform modules for VPC, ECS Fargate cluster and service, ALB, ACM, CloudWatch, IAM (least-privilege), remote state via S3 + DynamoDB
- **CI/CD:** GitHub Actions pipelines for test, build, and deploy — including blue/green deployment to ECS via CodeDeploy
- **DevSecOps:** SAST (Bandit/Semgrep), container scanning (Trivy), IaC scanning (Checkov), secret detection, OPA policy enforcement, automated dependency updates (RenovateBot)
- **Observability:** Structured logging, OpenTelemetry tracing, Prometheus metrics, CloudWatch integration

---

## Quickstart (local)

**Prerequisites:** Python 3.14, [`uv`](https://docs.astral.sh/uv/), [`just`](https://github.com/casey/just), Docker

```bash
git clone https://github.com/peterulsteen/fastapi-ecs-reference
cd fastapi-ecs-reference
uv sync
just dev
```

Run with Docker Compose (includes Postgres):

```bash
docker compose up --build
```

Common commands via `just`:

```bash
just dev      # Run with autoreload
just test     # Run pytest suite
just lint     # Ruff lint
just format   # Ruff format
just check    # Lint + test combined
```

Database migrations:

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "description"
```

---

## Configuration

All settings are environment variables using the prefix `FASTAPI_ECS_REFERENCE_` ([12-factor](https://12factor.net/config)). Local overrides via `.env` or `.env.local`.

| Variable | Default | Description |
|---|---|---|
| `FASTAPI_ECS_REFERENCE_APP_NAME` | `fastapi-ecs-reference` | Application name |
| `FASTAPI_ECS_REFERENCE_APP_VERSION` | `0.1.0` | Version string — override with a git tag in CI/CD |
| `FASTAPI_ECS_REFERENCE_ENVIRONMENT` | `dev` | Environment name |
| `FASTAPI_ECS_REFERENCE_LOG_LEVEL` | `INFO` | Log level |
| `FASTAPI_ECS_REFERENCE_SHOW_ENVIRONMENT` | `false` | Include `environment` field in `/api/info` response |
| `FASTAPI_ECS_REFERENCE_CORS_ORIGINS` | `["*"]` | CORS allowed origins — **restrict in production** |
| `FASTAPI_ECS_REFERENCE_DATABASE_URL` | _(optional)_ | Async Postgres URL |

See `.env.example` for a complete reference.

---

## Architecture

```
src/fastapi_ecs_reference/
├── main.py          # App factory (create_app), async lifespan
├── settings.py      # Pydantic BaseSettings, env-prefixed config
├── db.py            # Async SQLAlchemy engine + session factory
├── models.py        # SQLAlchemy 2.0 declarative models
├── logging.py       # structlog JSON logging setup
└── api/
    ├── deps.py      # Shared FastAPI dependencies (get_session)
    ├── errors.py    # Consistent error envelope handlers
    ├── health.py    # GET /api/health
    ├── info.py      # GET /api/info
    ├── schemas.py   # Pydantic request/response schemas
    └── widgets.py   # GET|POST /api/widgets, GET|DELETE /api/widgets/{id}
```

Key design decisions:

- **App factory pattern** enables clean testing without global state
- **Async lifespan** manages DB engine and connectivity check on startup/shutdown
- **Error envelopes** return `{"error": {"code": "...", "message": "..."}}` consistently across all error types
- **Database is optional** — the app starts cleanly without `DATABASE_URL` set, which simplifies local development and CI

---

## Roadmap

### Phase 1 — Core Application & Developer Tooling ✅

A clean, running FastAPI service with strong local developer experience.

- [x] `src/` layout with proper package structure
- [x] App factory (`create_app()`) with async lifespan
- [x] 12-factor configuration via `pydantic-settings`
- [x] `GET /api/health` and `GET /api/info` endpoints
- [x] Standardized error handling and response envelopes
- [x] Structured JSON logging via `structlog`
- [x] Unit tests for core endpoints
- [x] `uv` for dependency management with lockfile
- [x] `ruff` for lint and format (configured in `pyproject.toml`)
- [x] `pytest` with async support via `anyio`
- [x] `pre-commit` hooks: ruff, trailing whitespace, `pyproject-fmt`, `uv-lock` sync, `deptry`, `pyright`
- [x] `Justfile` for common developer commands
- [x] Example CRUD resource (`/api/widgets`) with Pydantic schemas
- [x] CORS configuration
- [x] Tests for CRUD resource and configuration
- [x] `PATCH /api/widgets/{id}` update endpoint
- [x] Pagination on `GET /api/widgets`
- [x] Static type checking (`pyright`) in pre-commit and `just check`

---

### Phase 2 — Containerization ✅

Production-grade container setup with local Postgres integration.

- [x] Multi-stage Dockerfile (builder + runtime)
- [x] Non-root user (`uid/gid 10001`)
- [x] Dependency-layer caching (bind-mounted lockfiles + BuildKit cache mount)
- [x] Docker Compose with app + Postgres (healthcheck, named volume)
- [x] Base images pinned by digest (coordinated with RenovateBot in Phase 4)
- [x] Gunicorn + Uvicorn workers in production CMD
- [x] `HEALTHCHECK` instruction in Dockerfile (hitting `/api/health`)
- [x] `.env.example` for local configuration reference
- [x] Async DB integration with Alembic migrations
- [x] Integration tests (API + database)
  - Local prerequisite: Postgres must be running. Start it with: `just postgres-up`
  - Then run: `just integration-test`
  - CI: integration tests will run in GitHub Actions via a Postgres service container (wired up in Phase 4)
  - Postgres version is defined once in `.env.shared` and referenced by `docker-compose.yml` and CI — update it there to change it everywhere.

---

### Phase 3 — AWS Infrastructure (Terraform + ECS Fargate) 📋

Complete, deployable AWS infrastructure as Terraform modules. Multi-environment capable.

- [ ] Remote backend (S3 + DynamoDB state locking)
- [ ] Terraform modules:
  - [ ] VPC (public/private subnets, NAT gateway, flow logs)
  - [ ] ECS cluster + Fargate service + task definition
  - [ ] ALB + target group + health check
  - [ ] ACM certificate (via DNS validation)
  - [ ] CloudWatch log group + optional alarms
  - [ ] ECR repository
  - [ ] IAM roles — least-privilege task execution and task role
  - [ ] Security groups — principle of least access
- [ ] Resource tagging strategy (env, project, owner, managed-by)
- [ ] Multi-environment structure (`envs/dev`, `envs/prod`)
- [ ] `terraform fmt`, `terraform validate`, `tflint` passing cleanly
- [ ] Deployment documentation

---

### Phase 4 — CI/CD & DevSecOps 📋

Automated pipelines from commit to production, with security gates shifted left.

- [ ] GitHub Actions — CI pipeline:
  - [ ] Install dependencies with `uv`
  - [ ] Lint and format checks (`ruff`)
  - [ ] Unit and integration tests
  - [ ] Docker build and push to ECR (on merge to `main`)
- [ ] GitHub Actions — CD pipeline:
  - [ ] AWS authentication via OIDC (no long-lived credentials)
  - [ ] `terraform plan` on PRs, `terraform apply` on merge
  - [ ] Blue/green deployment to ECS via CodeDeploy
- [ ] Security scanning:
  - [ ] SAST: Bandit or Semgrep
  - [ ] Container scanning: Trivy
  - [ ] IaC scanning: Checkov + tfsec
  - [ ] Secret detection: `detect-secrets` or `gitleaks`
  - [ ] OPA policy enforcement for Terraform
- [ ] RenovateBot — automated dependency updates (Python, Docker digest pins, Terraform providers/modules, GitHub Actions)

> **Note:** Digest-pinned base images (Phase 2) and RenovateBot (this phase) are designed to work together. RenovateBot opens automated PRs to update pinned digests when new base images are released, giving you reproducibility without manual maintenance overhead.

---

### Phase 5 — Observability 📋

Production-grade visibility into the running service.

- [ ] OpenTelemetry instrumentation (FastAPI auto-instrumentation)
- [ ] OTLP exporter configuration
- [ ] AWS X-Ray integration via OTEL collector sidecar on ECS
- [ ] Request ID propagation (middleware → structured logs → traces)
- [ ] Prometheus metrics endpoint (`/metrics`)
- [ ] CloudWatch Embedded Metrics Format (EMF) for custom metrics
- [ ] Grafana dashboard examples
- [ ] Runbook template

---

## Tooling Decisions

| Tool | Purpose | Why |
|---|---|---|
| `uv` | Package management | Fastest resolver available; reproducible lockfile; replaces pip + venv |
| `ruff` | Lint + format | Single tool replacing flake8, isort, black; significantly faster |
| `structlog` | Logging | Structured JSON logs with context binding; production-grade from day one |
| `pydantic-settings` | Configuration | Type-safe settings with env var support; integrates naturally with FastAPI |
| `anyio` | Async test runtime | Cleaner async test support than asyncio directly |
| `deptry` | Dependency hygiene | Catches unused, missing, and transitive dependency issues |
| `just` | Task runner | Simpler than Makefile; self-documenting commands |
| `pre-commit` | Git hooks | Enforces standards at commit time, not in CI |
| RenovateBot | Dependency updates | Automated PRs for all dependency types including Docker digest pins |

---

## License

MIT
