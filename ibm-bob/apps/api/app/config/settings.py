"""
Application configuration via Pydantic Settings.

All configuration is loaded from environment variables.
Defaults are suitable for local development only.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for IBM BOB API.

    Values are read from environment variables (case-insensitive).
    A .env file in the working directory is also supported.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # -------------------------------------------------------------------------
    # Application
    # -------------------------------------------------------------------------
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_LOG_LEVEL: str = "INFO"
    APP_SECRET_KEY: str = "dev_secret_key_change_in_production"
    API_PORT: int = 8000

    # -------------------------------------------------------------------------
    # Database
    # -------------------------------------------------------------------------
    DATABASE_URL: str = (
        "sqlite+aiosqlite:///./ibmbob_dev.db"
    )

    # -------------------------------------------------------------------------
    # Redis
    # -------------------------------------------------------------------------
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    # -------------------------------------------------------------------------
    # Neo4j (Phase 6+)
    # -------------------------------------------------------------------------
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "changeme_in_production"

    # -------------------------------------------------------------------------
    # Qdrant (Phase 9+)
    # -------------------------------------------------------------------------
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: Optional[str] = None

    # -------------------------------------------------------------------------
    # CORS
    # -------------------------------------------------------------------------
    CORS_ORIGINS: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:3001,http://127.0.0.1:3001,"
        "http://localhost:3002,http://127.0.0.1:3002,"
        "http://localhost:3003,http://127.0.0.1:3003"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS_ORIGINS into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # -------------------------------------------------------------------------
    # Repository Ingestion Limits
    # -------------------------------------------------------------------------
    MAX_FILE_SIZE_BYTES: int = 52_428_800          # 50 MB
    MAX_TOTAL_REPOSITORY_SIZE_BYTES: int = 2_147_483_648  # 2 GB
    MAX_FILES: int = 100_000
    MAX_DIRECTORY_DEPTH: int = 50

    # -------------------------------------------------------------------------
    # Phase 2: AST Engine
    # -------------------------------------------------------------------------
    MAX_PARSE_WORKERS: int = 4                     # concurrent parse threads
    AST_MAX_FILE_SIZE_BYTES: int = 10_485_760      # 10 MB — stricter than ingestion
    AST_MAX_NODE_COUNT: int = 500_000              # safety cap per file
    AST_STORE_RAW_NODES: bool = True               # set False to skip CST storage
    ENGINE_VERSION: str = "0.2.0"                  # stored in ParserRun for reproducibility

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------
    @field_validator("APP_LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return upper

    @field_validator("APP_ENV")
    @classmethod
    def validate_env(cls, v: str) -> str:
        allowed = {"development", "staging", "production", "test"}
        lower = v.lower()
        if lower not in allowed:
            raise ValueError(f"APP_ENV must be one of {allowed}")
        return lower


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the singleton Settings instance (cached after first call)."""
    return Settings()
