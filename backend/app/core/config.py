from typing import List, Literal

from pydantic import Field

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    app_name: str = (
        "Global Debt Sustainability "
        "& Forecasting Platform"
    )

    app_version: str = "1.0.0"

    environment: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    debug: bool = False

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL"
    ] = "INFO"

    world_bank_base_url: str = (
        "https://api.worldbank.org/v2"
    )

    api_timeout: float = Field(
        default=15.0,
        gt=0,
        le=60
    )

    api_max_attempts: int = Field(
        default=3,
        ge=1,
        le=5
    )

    api_retry_delay: float = Field(
        default=1.0,
        ge=0,
        le=10
    )

    cache_ttl: int = Field(
        default=3600,
        gt=0
    )

    cache_max_size: int = Field(
        default=256,
        ge=1,
        le=10000
    )

    max_workers: int = Field(
        default=4,
        ge=1,
        le=8
    )

    allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]

    max_request_size: int = Field(
        default=1048576,
        gt=0
    )

settings = Settings()