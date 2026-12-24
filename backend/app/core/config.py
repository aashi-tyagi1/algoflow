from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


_PLACEHOLDER_PREFIXES = ("your_", "CHANGE_ME")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # ── App ────────────────────────────────────────────────────────
    ENVIRONMENT: Literal["development", "production", "test"] = "development"
    LOG_LEVEL: str = "DEBUG"
    CORS_ORIGINS: str = "http://localhost:3000"

    # ── Database ───────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://algoflow:algoflow_secret@localhost:5432/algoflow"

    # ── Redis ──────────────────────────────────────────────────────
    REDIS_URL: str = "redis://:redis_secret@localhost:6379/0"

    # ── Security ───────────────────────────────────────────────────
    SECRET_KEY: str = "CHANGE_ME_to_a_64_char_random_hex_string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24h

    # ── LLM ───────────────────────────────────────────────────────
    LLM_PROVIDER: Literal["gemini", "openai", "anthropic"] = "gemini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"

    # ── Code Execution ─────────────────────────────────────────────
    EXECUTOR_BACKEND: Literal["subprocess", "docker", "judge0"] = "subprocess"
    EXECUTION_TIMEOUT_SECONDS: int = 10
    EXECUTION_MEMORY_LIMIT_MB: int = 256
    JUDGE0_API_URL: str = ""
    JUDGE0_API_KEY: str = ""

    # ── Rate Limiting ─────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60
    AI_RATE_LIMIT_PER_MINUTE: int = 20

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def active_llm_api_key(self) -> str:
        if self.LLM_PROVIDER == "gemini":
            return self.GEMINI_API_KEY
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_API_KEY
        if self.LLM_PROVIDER == "anthropic":
            return self.ANTHROPIC_API_KEY
        return ""

    @property
    def has_llm_key(self) -> bool:
        key = self.active_llm_api_key.strip()
        if not key:
            return False
        return not any(key.startswith(p) for p in _PLACEHOLDER_PREFIXES)


settings = Settings()
