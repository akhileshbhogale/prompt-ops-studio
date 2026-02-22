from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    app_name: str = Field(default="prompt-engineering-system", alias="APP_NAME")
    app_port: int = Field(default=8000, alias="APP_PORT")

    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="prompt_engineering", alias="DB_NAME")
    db_user: str = Field(default="prompt", alias="DB_USER")
    db_password: str = Field(default="prompt", alias="DB_PASSWORD")

    langfuse_public_key: str | None = Field(default=None, alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str | None = Field(default=None, alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str | None = Field(default=None, alias="LANGFUSE_HOST")

    default_model_provider: str = Field(default="mock", alias="DEFAULT_MODEL_PROVIDER")
    default_model_name: str = Field(default="mock-echo", alias="DEFAULT_MODEL_NAME")
    model_max_retries: int = Field(default=2, alias="MODEL_MAX_RETRIES")
    model_timeout_ms: int = Field(default=15000, alias="MODEL_TIMEOUT_MS")
    local_llm_base_url: str | None = Field(default=None, alias="LOCAL_LLM_BASE_URL")
    local_llm_api_key: str | None = Field(default=None, alias="LOCAL_LLM_API_KEY")

    default_judge_provider: str = Field(default="mock", alias="DEFAULT_JUDGE_PROVIDER")
    default_judge_model: str = Field(default="mock-judge-v1", alias="DEFAULT_JUDGE_MODEL")
    judge_timeout_ms: int = Field(default=15000, alias="JUDGE_TIMEOUT_MS")
    cors_allow_origins: str = Field(default="*", alias="CORS_ALLOW_ORIGINS")

    @property
    def sqlalchemy_database_uri(self) -> str:
        return (
            f"postgresql+psycopg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def cors_allow_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allow_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
