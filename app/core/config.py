import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Enterprise Knowledge Intelligence Platform"
    APP_ENV: str = "development"
    DEBUG: bool = False

    DATABASE_URL: str

    # OpenRouter configuration

    OPENROUTER_API_KEY: str
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    LLM_MODEL: str
    CRITIC_MODEL: str

    # Gemini Embedding configuration
    GOOGLE_API_KEY: str
    GOOGLE_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GOOGLE_EMBEDDING_DIMENSIONS: int = 384

    # LangSmith configuration
    LANGSMITH_TRACING: bool = True
    LANGSMITH_API_KEY: str
    LANGSMITH_ENDPOINT: str = "https://aws.api.smith.langchain.com"
    LANGSMITH_AGENT_ID: str = "advance-rag"
    LANGSMITH_AGENT_ENVIRONMENT: str = "local"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    config = Settings()

    os.environ["LANGSMITH_TRACING"] = str(config.LANGSMITH_TRACING).lower()
    os.environ["LANGSMITH_API_KEY"] = config.LANGSMITH_API_KEY
    os.environ["LANGSMITH_ENDPOINT"] = config.LANGSMITH_ENDPOINT
    os.environ["LANGSMITH_AGENT_ID"] = config.LANGSMITH_AGENT_ID
    os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = config.LANGSMITH_AGENT_ENVIRONMENT

    return config
settings = get_settings()
