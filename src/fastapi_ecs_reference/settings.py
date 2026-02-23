from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables.

    Keep this small in Phase 1; expand as infrastructure is added.
    """

    model_config = SettingsConfigDict(
        env_prefix="FASTAPI_ECS_REFERENCE_",
        case_sensitive=False,
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="fastapi-ecs-reference")
    app_version: str = Field(default="0.1.0")
    environment: str = Field(default="dev")

    # Logging
    log_level: str = Field(default="INFO")

    # Feature flags
    show_environment: bool = Field(default=False)

    # Database
    database_url: str | None = Field(default=None)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
