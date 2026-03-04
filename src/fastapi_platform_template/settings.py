from __future__ import annotations

from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="FASTAPI_PLATFORM_TEMPLATE_",
        case_sensitive=False,
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="fastapi-platform-template")
    # Override with a git tag or IMAGE_TAG env var in CI/CD so /api/info reflects
    # what is actually deployed.
    app_version: str = Field(default="0.1.0")
    environment: str = Field(default="dev")

    # Logging
    log_level: str = Field(default="INFO")

    # Feature flags
    show_environment: bool = Field(default=False)

    # CORS — default is permissive for local development only.
    # Set to your actual frontend origin(s) in staging and production.
    cors_origins: list[str] = Field(default=["*"])

    # Database
    database_url: str | None = Field(default=None)

    # Standard OpenTelemetry SDK environment variables — no app prefix, intentionally.
    otel_exporter_otlp_endpoint: str | None = Field(
        default=None,
        validation_alias=AliasChoices("OTEL_EXPORTER_OTLP_ENDPOINT"),
    )
    otel_service_name: str = Field(
        default="fastapi-platform-template",
        validation_alias=AliasChoices("OTEL_SERVICE_NAME"),
    )
    otel_traces_exporter: str = Field(
        default="otlp",
        validation_alias=AliasChoices("OTEL_TRACES_EXPORTER"),
    )
    otel_metrics_exporter: str = Field(
        default="otlp",
        validation_alias=AliasChoices("OTEL_METRICS_EXPORTER"),
    )
    otel_insecure: bool = Field(
        default=False,
        validation_alias=AliasChoices("OTEL_INSECURE"),
    )


# lru_cache makes get_settings() a process-wide singleton. Tests that need to
# override env vars must call get_settings.cache_clear() in fixture teardown,
# otherwise the cached instance will bleed across test cases.
@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
