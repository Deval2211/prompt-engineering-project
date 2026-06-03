from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    app_env: str = Field("development", alias="APP_ENV")
    database_url: str = Field("sqlite+aiosqlite:///./data/app.db", alias="DATABASE_URL")

    ollama_base_url: str = Field("http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field("gemma:2b", alias="OLLAMA_MODEL")
    ollama_timeout_seconds: int = Field(60, alias="OLLAMA_TIMEOUT_SECONDS")
    ollama_max_retries: int = Field(3, alias="OLLAMA_MAX_RETRIES")
    ollama_temperature: float = Field(0.6, alias="OLLAMA_TEMPERATURE")
    ollama_top_p: float = Field(0.9, alias="OLLAMA_TOP_P")
    ollama_max_tokens: int = Field(1024, alias="OLLAMA_MAX_TOKENS")

    eval_use_llm: bool = Field(True, alias="EVAL_USE_LLM")
    prompt_security_mode: str = Field("balanced", alias="PROMPT_SECURITY_MODE")

    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:3000"], alias="CORS_ORIGINS")
    max_history_messages: int = Field(12, alias="MAX_HISTORY_MESSAGES")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


settings = Settings()
