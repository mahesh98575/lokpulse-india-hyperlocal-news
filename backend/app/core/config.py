from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded strictly from environment variables / .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Brand & App Identity (configurable so the product can be rebranded later)
    app_name: str = "LokPulse"
    app_name_te: str = "లోక్‌పల్స్"
    app_tagline: str = "Hyperlocal News & Public Intelligence for India"
    environment: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Security & Authentication
    secret_key: str = "dev-only-insecure-change-me-before-production-000000000000"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 14
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Database (PostgreSQL+PostGIS in production; SQLite supported for local MVP/tests)
    database_url: str = "sqlite:///./lokpulse_dev.db"

    # Redis & Background Workers
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Storage (local | s3)
    storage_provider: str = "local"
    storage_local_dir: str = "./storage"
    s3_endpoint_url: str | None = None
    s3_bucket_name: str | None = None
    s3_access_key_id: str | None = None
    s3_secret_access_key: str | None = None
    s3_region: str = "auto"

    # AI Providers (abstracted behind interfaces in app/services/providers.py)
    llm_provider: str = "none"  # none | ollama | openai_compatible
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b-instruct"
    llm_api_base_url: str | None = None
    llm_api_key: str | None = None

    embedding_provider: str = "none"  # none | sentence_transformers | ollama
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    translation_provider: str = "none"  # none | bhashini | indictrans2
    bhashini_user_id: str | None = None
    bhashini_api_key: str | None = None
    bhashini_pipeline_url: str = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"

    tts_provider: str = "none"  # none | bhashini | edge_tts | elevenlabs
    tts_api_key: str | None = None

    # Email Notifications
    email_provider: str = "console"  # console | smtp
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    email_from: str = "noreply@lokpulse.local"

    # Ingestion Safeguards
    ingestion_user_agent: str = "LokPulseBot/0.1 (+https://example.org/bot-info)"
    ingestion_timeout_seconds: int = 15
    ingestion_max_bytes: int = 2_097_152
    ingestion_respect_robots: bool = True
    seed_demo_data: bool = True

    # Optional dev bootstrap editorial account
    bootstrap_admin_email: str = "editor@lokpulse.example"
    bootstrap_admin_password: str = "ChangeMeInDev!2026"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    def validate_runtime_security(self) -> None:
        if not self.is_production:
            return
        if "dev-only-insecure" in self.secret_key or len(self.secret_key) < 32:
            raise RuntimeError(
                "Insecure SECRET_KEY configured in production. Set a cryptographically random SECRET_KEY (>=32 chars)."
            )
        if self.seed_demo_data:
            raise RuntimeError("SEED_DEMO_DATA must be false in production.")
        if self.bootstrap_admin_password == "ChangeMeInDev!2026":
            raise RuntimeError("Change BOOTSTRAP_ADMIN_PASSWORD before running in production.")


@lru_cache
def get_settings() -> Settings:
    return Settings()
