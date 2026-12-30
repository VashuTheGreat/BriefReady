from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_name: str = Field(default="BriefReady")
    app_version: str = Field(default="0.1.0")
    app_env: str = Field(default="production")
    debug: bool = Field(default=False)
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)
    api_prefix: str = Field(default="/api/v1")
    collection_name: str = Field(default="default_collection")
    briefready_proxy_secret: SecretStr = SecretStr("")
    render: bool = False
    groq_api_key: str = Field(default="")
    groq_model: str = Field(default="llama-3.3-70b-versatile")
    logfire_token: str = Field(default="")
    logfire_service_name: str = Field(default="briefready-api")
    langsmith_tracing: bool = Field(default=False)
    langsmith_api_key: str = Field(default="")
    langsmith_project: str = Field(default="briefready")
    langsmith_endpoint: str = Field(default="https://api.smith.langchain.com")
    database_url: str = Field(default="")
    db_pool_min_size: int = Field(default=1, ge=0)
    db_pool_max_size: int = Field(default=5, ge=1)
    db_connect_timeout: float = Field(default=10.0, gt=0)
    db_sslmode: str = Field(default="require")
    log_level: str = Field(default="INFO")
    cors_origins: list[str] = Field(default_factory=list)
    enable_legacy_routes: bool = False
    requests_per_minute: int = Field(default=60, ge=1, le=10000)
    rate_limit_clients: int = Field(default=4096, ge=1, le=100000)
    ai_max_concurrent: int = Field(default=4, ge=1, le=100)
    ai_per_client: int = Field(default=2, ge=1, le=100)

    @property
    def legacy_enabled(self) -> bool:
        return self.app_env == "development" and self.enable_legacy_routes


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
