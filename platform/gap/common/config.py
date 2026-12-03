"""Service configuration from environment variables (prefix ``GAP_``).

Secrets arrive through the environment (Vault / External Secrets in K8s), never from files
committed to Git.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GAP_", env_file=".env", extra="ignore")

    env: Literal["dev", "staging", "prod"] = "dev"
    service_name: str = "gap"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = True

    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "postgresql://gap:gap@localhost:5432/gap"
    langfuse_host: str | None = None
    otel_exporter_endpoint: str | None = None

    # Runtime limits applied to every graph run unless an app overrides them (plan §6.2).
    max_graph_steps: int = Field(default=25, ge=1)
    request_timeout_s: float = Field(default=60.0, gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
