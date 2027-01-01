"""Runtime settings, read from the environment with safe local defaults."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the RoundOne API.

    Every value can be overridden with an environment variable prefixed with
    ``ROUNDONE_``, for example ``ROUNDONE_ENVIRONMENT=production``.
    """

    model_config = SettingsConfigDict(env_prefix="ROUNDONE_", env_file=".env", extra="ignore")

    app_name: str = "RoundOne"
    environment: str = "local"
    log_level: str = "INFO"
    host: str = "127.0.0.1"
    port: int = 8000
    # Storage for ingested postings and briefs; a local file until Phase 2 needs more.
    database_url: str = "sqlite:///./roundone.db"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
