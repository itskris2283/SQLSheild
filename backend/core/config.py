from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "SQLShield"
    app_version: str = "1.0.0"
    debug: bool = True

    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/sqlshield"
    )
    database_url_sync: str = "postgresql://postgres:postgres@localhost:5432/sqlshield"
    mongo_url: Optional[str] = None

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "meta-llama/llama-3.2-3b-instruct:free"
    llm_fallback_model: str = "liquid/lfm-2.5-1.2b-instruct:free"

    max_query_rows: int = 10000
    query_timeout_seconds: int = 30
    rate_limit_per_minute: int = 60

    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
