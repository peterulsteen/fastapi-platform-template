from __future__ import annotations

import structlog
from fastapi import FastAPI
from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
    OTLPMetricExporter,
)
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_fastapi_instrumentator import Instrumentator

from fastapi_platform_template.settings import Settings

logger = structlog.stdlib.get_logger(__name__)


def setup_telemetry(app: FastAPI, settings: Settings) -> None:
    """Configure OpenTelemetry tracing, metrics, and Prometheus endpoint."""
    resource = Resource.create({"service.name": settings.otel_service_name})

    _setup_tracing(settings, resource)
    _setup_metrics(settings, resource)

    # Auto-instrument FastAPI (creates spans for every request).
    FastAPIInstrumentor.instrument_app(app)

    # Auto-instrument SQLAlchemy (creates spans for every query).
    sqla = SQLAlchemyInstrumentor()
    if not sqla.is_instrumented_by_opentelemetry:
        sqla.instrument()

    # Prometheus /metrics endpoint for scraping.
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")

    logger.info(
        "telemetry_configured",
        otel_endpoint=settings.otel_exporter_otlp_endpoint,
        traces_exporter=settings.otel_traces_exporter,
        metrics_exporter=settings.otel_metrics_exporter,
    )


def _setup_tracing(settings: Settings, resource: Resource) -> None:
    if not settings.otel_exporter_otlp_endpoint or settings.otel_traces_exporter == "none":
        return

    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(
        endpoint=settings.otel_exporter_otlp_endpoint,
        insecure=settings.otel_insecure,
    )
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)


def _setup_metrics(settings: Settings, resource: Resource) -> None:
    if not settings.otel_exporter_otlp_endpoint or settings.otel_metrics_exporter == "none":
        return

    exporter = OTLPMetricExporter(
        endpoint=settings.otel_exporter_otlp_endpoint,
        insecure=settings.otel_insecure,
    )
    reader = PeriodicExportingMetricReader(exporter)
    provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(provider)
