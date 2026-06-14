"""settings.py - Day 1-8 runtime configuration for eComBot."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = "eComBot v5"
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    llm_base_url: str = os.getenv("LITELLM_BASE_URL", "http://localhost:4000")
    fast_model: str = os.getenv("ECOMBOT_FAST_MODEL", "fast-faq")
    deep_model: str = os.getenv("ECOMBOT_DEEP_MODEL", "deep-support")
    fallback_model: str = os.getenv("ECOMBOT_FALLBACK_MODEL", "openrouter/google/gemini-2.5-flash")
    rag_top_k: int = int(os.getenv("ECOMBOT_RAG_TOP_K", "3"))
    simulate_primary_timeout: bool = os.getenv("ECOMBOT_SIMULATE_PRIMARY_TIMEOUT", "false").lower() == "true"
    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    redis_password: str = os.getenv("REDIS_PASSWORD", "ecombot_redis_password")
    postgres_host: str = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_db: str = os.getenv("POSTGRES_DB", "ecombot")
    postgres_user: str = os.getenv("POSTGRES_USER", "ecombot")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "ecombot_password")

    @property
    def redis_url(self) -> str:
        return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/0"

    @property
    def postgres_dsn(self) -> str:
        return (
            f"dbname={self.postgres_db} user={self.postgres_user} "
            f"password={self.postgres_password} host={self.postgres_host} port={self.postgres_port}"
        )


settings = Settings()
