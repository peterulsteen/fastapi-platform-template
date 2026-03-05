# Runbook -- fastapi-platform-template

Operational reference for on-call engineers. For architecture and setup, see the [README](README.md).

---

## 1. Service Overview

`fastapi-platform-template` is an async HTTP API built with FastAPI, serving a CRUD resource (`/api/widgets`) backed by PostgreSQL. It exposes structured JSON logs, Prometheus metrics, and OpenTelemetry traces. Hard dependencies are: a reachable Postgres instance and (optionally) an OTLP collector for traces. The app starts and serves traffic without a database configured -- widget endpoints will fail at request time, but health and info endpoints will continue to respond.

---

## 2. Health Checks

### `GET /healthz` -- Liveness

Returns `200 OK` as long as the process is alive and the event loop is running. Does not check external dependencies.

**Healthy response:**
```json
{"status": "ok"}
```

**Degraded:** If this probe fails, the process is hung or dead. The container orchestrator should restart the container.

---

### `GET /readyz` -- Readiness

Executes a lightweight `SELECT 1` against the database to confirm connectivity. Returns `200 OK` only if the database is reachable.

**Healthy response:**
```json
{"status": "ok", "db_status": "ok"}
```

**Degraded response (DB unreachable):**
```json
{"status": "degraded", "db_status": "error"}
```

**Operational meaning:**
- Liveness failure (`/healthz`) triggers a container restart. Treat as process-level failure.
- Readiness failure (`/readyz`) removes the pod/task from the load balancer without restarting it. The container stays alive but stops receiving traffic. This is correct behavior when the database is temporarily unreachable -- restarting the app will not fix a database connectivity problem, and removing it from rotation prevents request errors from piling up.

---

## 3. Key Metrics

The service exposes a Prometheus-compatible `/metrics` endpoint. Scrape it directly or let Prometheus pull it on the configured interval.

### `http_request_duration_seconds`

Histogram of HTTP request latency, labelled by `method`, `handler`, and `status`. This is the primary latency signal.

- **What to look for:** p95 or p99 rising above your SLO threshold (e.g. 500ms). Compare across handlers to isolate slow routes.
- **Investigation threshold:** p99 > 1s warrants investigation; p99 > 5s indicates a likely DB or lock problem.

### `http_requests_total`

Counter of completed requests, labelled by `method`, `handler`, and `status`. Use this for throughput and error rate.

- **What to look for:** Rate of `5xx` responses climbing above baseline. Compute error rate as `rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])`.
- **Investigation threshold:** Error rate > 1% for more than 2 minutes warrants a page.

### `http_requests_in_progress`

Gauge of currently in-flight requests.

- **What to look for:** Sustained high concurrency (above expected peak) combined with rising latency suggests request queuing or pool exhaustion.
- **Investigation threshold:** In-flight count exceeding the Gunicorn worker count (default 4 workers * 1000 connections) without a corresponding traffic spike suggests requests are hanging.

---

## 4. Logs

All logs are emitted as structured JSON to stdout. Example record:

```json
{
  "timestamp": "2025-08-01T12:34:56.789Z",
  "level": "info",
  "event": "request completed",
  "method": "GET",
  "path": "/api/widgets",
  "status_code": 200,
  "duration_ms": 12.4,
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "span_id": "00f067aa0ba902b7"
}
```

**Key fields:**
- `timestamp` -- ISO 8601 UTC
- `level` -- `debug`, `info`, `warning`, `error`, `critical`
- `event` -- human-readable description of what happened
- `trace_id` / `span_id` -- OTel trace context, present on all log records when a trace is active; use these to correlate a log line with the matching trace in Jaeger or Grafana Tempo

**Filtering logs with jq:**

```bash
# Show only errors
docker compose logs api | jq 'select(.level == "error")'

# Follow logs for a specific trace ID
docker compose logs -f api | jq --arg tid "4bf92f3577b34da6a3ce929d0e0e4736" 'select(.trace_id == $tid)'

# Show request durations above 1 second
docker compose logs api | jq 'select(.duration_ms > 1000)'
```

---

## 5. Common Failure Modes

### Postgres unreachable at startup

**Symptom:** `/readyz` returns `{"status": "degraded", "db_status": "error"}`. Widget API endpoints return `503 Service Unavailable`. App startup log will contain an error attempting the initial DB connectivity check.

**What the logs show:**
```json
{"level": "error", "event": "database connectivity check failed", "error": "...connection refused..."}
```

**How to confirm:**
```bash
# Check if Postgres is up and accepting connections
docker compose ps postgres
docker compose exec postgres pg_isready -U postgres -d postgres
```

**How to resolve:**
1. If Postgres is down, bring it back up: `docker compose --env-file .env.shared up -d postgres`
2. If connection credentials are wrong, check `FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL` in the environment
3. If Postgres is up but the DB schema is missing, run migrations: `uv run alembic upgrade head`
4. Once Postgres is healthy, `/readyz` will recover automatically on the next probe -- no restart needed

---

### OTel collector unreachable

**Symptom:** The app continues to function normally and serve requests. Traces are silently dropped. No user-visible errors.

**What the logs show:**
```json
{"level": "warning", "event": "Failed to export spans", "error": "StatusCode.UNAVAILABLE"}
```

**How to confirm:**
```bash
# Check if the collector / Jaeger is running
docker compose ps jaeger
curl http://localhost:16686  # Jaeger UI
```

**How to resolve:** Restart the OTel collector or Jaeger service. The OTel SDK will reconnect automatically -- the app does not need to be restarted. Set `OTEL_TRACES_EXPORTER=none` and `OTEL_METRICS_EXPORTER=none` to disable export entirely if the collector is not available in the current environment.

---

### High latency on `/api/widgets`

**Symptom:** p95 or p99 latency on `/api/widgets` rising significantly above baseline. Users may experience slow responses.

**Where to look:**

1. **Start with `/metrics`:** Query `histogram_quantile(0.99, rate(http_request_duration_seconds_bucket{handler="/api/widgets"}[5m]))` in Prometheus or Grafana. Confirm the latency spike is on widget routes specifically.

2. **Check in-flight count:** A high `http_requests_in_progress` gauge suggests requests are queuing. This points to DB pool exhaustion or a slow query holding connections.

3. **Open Jaeger:** Find a recent slow request trace. Expand the SQLAlchemy child spans -- slow query spans indicate a DB-level problem (missing index, lock contention, table bloat). Fast query spans but slow overall indicate application-level overhead (N+1 queries, serialization cost).

4. **Check DB connections:** Connect directly to Postgres and inspect `pg_stat_activity` for long-running queries or idle-in-transaction sessions.

```sql
SELECT pid, state, wait_event_type, wait_event, query_start, query
FROM pg_stat_activity
WHERE datname = 'postgres'
ORDER BY query_start;
```

---

## 6. Local Debugging

### Start the full observability stack

```bash
just observability-up
```

This starts: Postgres, the API (with migrations), Jaeger, Prometheus, and Grafana.

### Find traces in Jaeger

Open [http://localhost:16686](http://localhost:16686). Select service `fastapi-platform-template`, pick an operation, and click **Find Traces**. Click any trace to see the full span tree including SQLAlchemy child spans.

### Find metrics in Grafana

Open [http://localhost:3000](http://localhost:3000) (login: admin / admin). Prometheus is pre-wired as the default datasource. Go to **Explore**, select **Prometheus**, and run queries against the metrics listed in Section 3.

Alternatively, open Prometheus directly at [http://localhost:9090](http://localhost:9090) to verify targets and run ad-hoc PromQL queries.

### Query `/metrics` directly

```bash
# Human-readable metric names and current values
curl -s http://localhost:8000/metrics | grep -v '^#'

# Check that the app job is being scraped
curl -s http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | {job: .labels.job, health: .health, lastScrape: .lastScrape}'
```
