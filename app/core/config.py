"""Settings from environment variables (see .env.example)."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="LIU_", extra="ignore")

    env: str = "development"
    database_url: str = "postgresql+asyncpg://liu:liu@localhost:5434/liu"
    db_echo: bool = False
    # Frontend origins allowed by CORS, comma-separated.
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    return Settings()
