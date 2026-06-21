from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

PLACEHOLDER_MARKERS = ("change-me", "replace", "example", "localhost", "127.0.0.1")


def _looks_placeholder(value: str | None, *, allow_localhost: bool = False) -> bool:
    if not value:
        return True
    lowered = value.lower()
    markers = PLACEHOLDER_MARKERS if not allow_localhost else PLACEHOLDER_MARKERS[:-2]
    return any(marker in lowered for marker in markers)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["local", "test", "staging", "production"] = "local"
    api_prefix: str = "/api/v1"
    web_base_url: AnyHttpUrl = "http://localhost:5173"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    database_url: str = "postgresql+asyncpg://knowledgeforge:knowledgeforge@localhost:5432/knowledgeforge"
    redis_url: str = "redis://localhost:6379/0"

    session_cookie_name: str = "kf_session"
    session_ttl_minutes: int = 60 * 24 * 14
    magic_link_ttl_minutes: int = 15
    token_secret: str = "local-dev-change-me"

    resend_api_key: str | None = None
    email_from: str = "KnowledgeForge <login@knowledgeforge.local>"

    local_storage_path: Path = Path("storage")
    storage_backend: Literal["local", "s3"] = "local"
    max_upload_mb: int = 50
    s3_bucket: str | None = None
    s3_region: str = "us-east-1"
    s3_endpoint_url: str | None = None
    s3_access_key_id: str | None = None
    s3_secret_access_key: str | None = None

    default_ai_provider: Literal["openai", "gemini", "ollama"] = "openai"
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    ollama_base_url: str = "http://localhost:11434"
    embedding_model: str = "text-embedding-3-small"
    chat_model: str = "gpt-4.1-mini"

    rate_limit_per_minute: int = 120
    enable_csrf_protection: bool = True
    csrf_cookie_name: str = "kf_csrf"
    queue_name: str = "knowledgeforge"
    fallback_embeddings: bool = True
    sentry_dsn: str | None = None
    stripe_secret_key: str | None = None
    public_app_domain: str | None = None

    def validate_production(self) -> None:
        if self.app_env != "production":
            return
        missing = []
        if _looks_placeholder(self.token_secret) or len(self.token_secret) < 32:
            missing.append("TOKEN_SECRET")
        if _looks_placeholder(self.resend_api_key):
            missing.append("RESEND_API_KEY")
        if self.default_ai_provider == "openai" and _looks_placeholder(self.openai_api_key):
            missing.append("OPENAI_API_KEY")
        if self.default_ai_provider == "gemini" and _looks_placeholder(self.gemini_api_key):
            missing.append("GEMINI_API_KEY")
        if self.default_ai_provider == "ollama" and _looks_placeholder(self.ollama_base_url):
            missing.append("OLLAMA_BASE_URL")
        if self.storage_backend == "s3":
            for key, value in (
                ("S3_BUCKET", self.s3_bucket),
                ("S3_ACCESS_KEY_ID", self.s3_access_key_id),
                ("S3_SECRET_ACCESS_KEY", self.s3_secret_access_key),
            ):
                if _looks_placeholder(value):
                    missing.append(key)
        if any(_looks_placeholder(origin) for origin in self.cors_origins):
            missing.append("CORS_ORIGINS")
        if _looks_placeholder(self.public_app_domain):
            missing.append("PUBLIC_APP_DOMAIN")
        if _looks_placeholder(str(self.web_base_url)):
            missing.append("WEB_BASE_URL")
        if _looks_placeholder(self.stripe_secret_key):
            missing.append("STRIPE_SECRET_KEY")
        if _looks_placeholder(self.sentry_dsn):
            missing.append("SENTRY_DSN")
        if missing:
            raise RuntimeError(f"Production configuration is incomplete: {', '.join(sorted(set(missing)))}")

    @computed_field
    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
