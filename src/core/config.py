"""
Application configuration loaded from environment variables / .env file.

Usage:
    from src.core.config import settings

    print(settings.app_env)
    print(settings.database_url)
"""

from enum import StrEnum
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """
    Central settings object.  Values are read (in order of priority) from:
      1. Actual environment variables
      2. The `.env` file in the project root
      3. The defaults defined here
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────────
    app_name: str = Field(default="my-project", description="Human-readable app name")
    app_env: Environment = Field(default=Environment.DEVELOPMENT)
    secret_key: SecretStr = Field(default=SecretStr("change-me"))

    # ── Logging ───────────────────────────────────────────────────────────────
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")

    # ── Database ──────────────────────────────────────────────────────────────
    database_url: str = Field(default="sqlite:///./app.db")

    # ── Derived helpers ───────────────────────────────────────────────────────
    @property
    def is_production(self) -> bool:
        return self.app_env == Environment.PRODUCTION

    @property
    def is_development(self) -> bool:
        return self.app_env == Environment.DEVELOPMENT


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()


# Convenient module-level alias
settings: Settings = get_settings()
