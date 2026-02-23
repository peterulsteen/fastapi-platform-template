# fastapi-aws-starter

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-Production%20Ready-009485?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/Python-3.14-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/uv-Dependency%20Manager-000000?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Ruff-Lint%20%26%20Format-orange?style=for-the-badge&logo=ruff" />
  <img src="https://img.shields.io/badge/Terraform-AWS%20IaC-844FBA?style=for-the-badge&logo=terraform" />
</p>

A production-ready FastAPI microservice template designed for AWS workloads, emphasizing clarity, correctness, reproducibility, and modern Python developer experience. This project provides a batteries-included foundation for building high-quality cloud services — complete with tooling, infrastructure, observability, DevSecOps integrations, and a scalable architecture suitable for real-world deployments.

---

## Quickstart (local)

Prereqs:

- Python (per `pyproject.toml`)
- `uv` installed
- Optional: `just` installed

Install dependencies:

```bash
uv sync
```

Run the API:

```bash
uv run fastapi dev src/fastapi_aws_starter/main.py
```

Or, with `just`:

```bash
just dev
```

Run tests:

```bash
just test
```

### Configuration

All configuration is via environment variables (12-factor), using the prefix `FASTAPI_AWS_STARTER_`.

Common variables:

- `FASTAPI_AWS_STARTER_APP_NAME` (default: `fastapi-aws-starter`)
- `FASTAPI_AWS_STARTER_APP_VERSION` (default: `0.1.0`)
- `FASTAPI_AWS_STARTER_ENVIRONMENT` (default: `dev`)
- `FASTAPI_AWS_STARTER_LOG_LEVEL` (default: `INFO`)

Local overrides are supported via `.env` / `.env.local`.

---

## Project Phases

This project will be developed in focused phases to ensure a clean, high-quality, and production-ready FastAPI starter template. Each phase builds on the previous to gradually introduce features without overwhelming complexity.

---

### Phase 1 — Core Application & Developer Tooling (MVP)

Goal: A clean, running FastAPI service with high-quality structure, tests, and modern Python tooling. No Docker or AWS dependencies yet.

- [x] `src/` layout with `fastapi_aws_starter` package
- [x] Application factory (`create_app()`)
- [x] Lifespan hooks for startup/shutdown
- [x] 12-factor configuration using `pydantic-settings`
- [x] `GET /api/health` endpoint
- [x] `GET /api/info` endpoint
- [ ] Example CRUD resource (e.g. `/api/widgets`) with Pydantic schemas
- [x] Standardized error handling
- [ ] CORS configuration
- [x] Unit tests for core endpoints (`/`, `/api/health`, `/api/info`)
- [ ] Unit tests for CRUD resource, configuration, and utilities
- [ ] `uv` for dependency management + lockfile
- [ ] `ruff` configured in `pyproject.toml`
- [ ] `pytest` configured in `pyproject.toml`
- [x] `Justfile` providing basic commands (`dev`, `test`, `lint`, `format`, `check`)
- [x] README with overview and quickstart

This completes the minimal version of the template suitable for local development.

---

### Phase 2 — Containerization & Local Environment

Goal: Demonstrate how the service runs in containers and interacts with local dependencies like Postgres.

- [ ] Multi-stage Dockerfile (builder + runtime)
- [ ] Base image pinned by digest
- [ ] Gunicorn + Uvicorn workers
- [ ] Container healthcheck hitting `/api/health`
- [ ] Docker Compose environment:
  - [ ] App container
  - [ ] Postgres service
  - [ ] Optional Redis container
- [ ] `.env.example` for local configuration
- [ ] Example DB integration (Postgres) with migrations (Alembic)
- [ ] Optional: Nix or Devbox environment for reproducible local setup
- [ ] Integration tests (API + database interaction)
- [ ] End-to-end tests (app running via Docker Compose)

This phase demonstrates local dev realism and production-like fidelity.

---

### Phase 3 — AWS Infrastructure (Terraform + ECS Fargate)

Goal: Provide a complete, production-grade AWS deployment path.

- [ ] Terraform modules for:
  - [ ] ECS cluster and Fargate service
  - [ ] Task definition (CPU/memory/env vars/logging)
  - [ ] CloudWatch log group
  - [ ] ALB + target group + health checks
  - [ ] Security groups
  - [ ] Route53 DNS record
- [ ] TLS via ACM (certificate ARN input or optional module)
- [ ] Remote backend configuration (S3 + DynamoDB or Terraform Cloud)
- [ ] IAM roles following least-privilege patterns
- [ ] Resource tagging strategy
- [ ] Multi-environment structure (dev, staging, prod)
- [ ] Infrastructure tests: Terraform validation (`terraform fmt`, `terraform validate`) + Terratest
- [ ] Documentation: "How to deploy to AWS"

This phase ensures the service is deployable to AWS in a reproducible way.

---

### Phase 4 — CI/CD & DevSecOps

Goal: Production-quality workflow automation, quality gates, and security scanning.

- [ ] GitHub Actions CI:
  - [ ] Install dependencies with `uv`
  - [ ] Run linting and formatting checks
  - [ ] Run unit and integration tests
  - [ ] Build Docker image
- [ ] GitHub Actions CD (optional):
  - [ ] Authenticate to AWS via OIDC
  - [ ] Push Docker image to ECR
  - [ ] Terraform plan/apply workflow
- [ ] `pre-commit` hooks configured
- [ ] Secure headers middleware
- [ ] SAST scanning (Bandit or Semgrep)
- [ ] Container scanning (Trivy)
- [ ] IaC scanning (Checkov or tfsec)
- [ ] RenovateBot configuration

This phase introduces professional-grade continuous integration and security tooling.

---

### Phase 5 — Observability & Optional Enhancements

Goal: Add “batteries included” features that make this template production-ready and competitive with industry best practices.

- [ ] Structured JSON logging with context (request ID, trace ID)
- [ ] Metrics:
  - [ ] Request count and latency
  - [ ] Prometheus or OTEL metric pipeline
- [ ] Tracing:
  - [ ] OpenTelemetry FastAPI instrumentation
  - [ ] OTLP exporter configuration
  - [ ] Optional AWS X-Ray integration via OTEL collector sidecar
- [ ] CloudWatch integration for logs and optional alarms
- [ ] Optional app enhancements:
  - [ ] Redis cache example
  - [ ] Celery worker example
  - [ ] WebSocket endpoint example
  - [ ] Authentication example (JWT/OAuth2)
- [ ] Template generation tools (Cookiecutter/Copier)

This phase is where the project becomes a full-featured, production-strength FastAPI + AWS template.

---

### Phase 6 — Polishing and Documentation

Goal: Make the project fully presentable and easy to adopt.

- [ ] Final README pass:
  - [ ] Overview
  - [ ] Architecture diagram
  - [ ] Local quickstart
  - [ ] AWS deployment instructions
  - [ ] Tooling overview
  - [ ] Production-readiness checklist
- [ ] Example outputs (logs, metrics, traces)
- [ ] Optional video walkthrough or GIFs

This phase ensures the project is polished and ready for public consumption.
