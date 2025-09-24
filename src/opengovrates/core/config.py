"""Configuration management for OpenRates."""

import os
from typing import List, Optional

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings for OpenRates."""

    # Application
    app_name: str = "OpenRates"
    version: str = "1.0.0"
    debug: bool = Field(default=False, env="OPENRATES_DEBUG")
    log_level: str = Field(default="INFO", env="OPENRATES_LOG_LEVEL")
    structured_logging: bool = Field(default=True, env="OPENRATES_STRUCTURED_LOGGING")
    environment: str = Field(default="development", env="OPENRATES_ENV")

    # Server
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    workers: int = Field(default=1, env="WORKERS")

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/opengovrates.db",
        env="OPENRATES_DATABASE_URL"
    )
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    redis_cache_ttl: int = Field(default=3600, env="REDIS_CACHE_TTL")

    # Authentication & Security
    secret_key: str = Field(..., env="SECRET_KEY")
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(default=30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(default=7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")

    # Password settings
    password_min_length: int = Field(default=8, env="PASSWORD_MIN_LENGTH")
    password_require_uppercase: bool = Field(default=True, env="PASSWORD_REQUIRE_UPPERCASE")
    password_require_lowercase: bool = Field(default=True, env="PASSWORD_REQUIRE_LOWERCASE")
    password_require_digits: bool = Field(default=True, env="PASSWORD_REQUIRE_DIGITS")
    password_require_special: bool = Field(default=True, env="PASSWORD_REQUIRE_SPECIAL")

    # OAuth2
    google_client_id: Optional[str] = Field(default=None, env="GOOGLE_CLIENT_ID")
    google_client_secret: Optional[str] = Field(default=None, env="GOOGLE_CLIENT_SECRET")
    github_client_id: Optional[str] = Field(default=None, env="GITHUB_CLIENT_ID")
    github_client_secret: Optional[str] = Field(default=None, env="GITHUB_CLIENT_SECRET")

    # AI/LLM Providers
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4-turbo-preview", env="OPENRATES_OPENAI_MODEL")
    openai_max_tokens: int = Field(default=4000, env="OPENAI_MAX_TOKENS")
    openai_temperature: float = Field(default=0.3, env="OPENAI_TEMPERATURE")

    ollama_base_url: str = Field(
        default="http://localhost:11434",
        env="OPENRATES_OLLAMA_BASE_URL"
    )
    ollama_model: str = Field(default="llama2:13b", env="OPENRATES_OLLAMA_MODEL")

    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229", env="ANTHROPIC_MODEL")

    # Email
    smtp_server: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    from_email: str = Field(default="noreply@opengovrates.com", env="FROM_EMAIL")
    email_templates_dir: str = Field(default="templates/email", env="EMAIL_TEMPLATES_DIR")

    # File Storage
    upload_dir: str = Field(default="uploads", env="UPLOAD_DIR")
    max_upload_size: int = Field(default=10 * 1024 * 1024, env="MAX_UPLOAD_SIZE")  # 10MB
    allowed_file_types: List[str] = Field(
        default=[".pdf", ".docx", ".xlsx", ".txt", ".csv"],
        env="ALLOWED_FILE_TYPES"
    )

    # AWS S3 (for file storage)
    aws_access_key_id: Optional[str] = Field(default=None, env="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: Optional[str] = Field(default=None, env="AWS_SECRET_ACCESS_KEY")
    aws_default_region: str = Field(default="us-west-2", env="AWS_DEFAULT_REGION")
    s3_bucket_name: Optional[str] = Field(default=None, env="S3_BUCKET_NAME")
    s3_use_ssl: bool = Field(default=True, env="S3_USE_SSL")

    # CDN
    cdn_base_url: Optional[str] = Field(default=None, env="CDN_BASE_URL")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        env="CORS_ORIGINS"
    )
    cors_allow_credentials: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")
    cors_allow_methods: List[str] = Field(
        default=["*"],
        env="CORS_ALLOW_METHODS"
    )
    cors_allow_headers: List[str] = Field(
        default=["*"],
        env="CORS_ALLOW_HEADERS"
    )

    # Security
    allowed_hosts: List[str] = Field(
        default=["localhost", "127.0.0.1"],
        env="ALLOWED_HOSTS"
    )
    secure_cookies: bool = Field(default=True, env="SECURE_COOKIES")
    session_cookie_name: str = Field(default="opengovrates_session", env="SESSION_COOKIE_NAME")

    # Rate Limiting
    rate_limit_requests_per_minute: int = Field(default=60, env="RATE_LIMIT_REQUESTS_PER_MINUTE")
    rate_limit_burst: int = Field(default=10, env="RATE_LIMIT_BURST")

    # Performance
    max_concurrent_analyses: int = Field(
        default=5,
        env="OPENRATES_MAX_CONCURRENT_ANALYSES"
    )
    request_timeout: int = Field(
        default=300,
        env="OPENRATES_REQUEST_TIMEOUT"
    )
    cache_enabled: bool = Field(default=True, env="CACHE_ENABLED")
    cache_default_ttl: int = Field(default=3600, env="CACHE_DEFAULT_TTL")

    # Logging
    log_level: str = Field(default="INFO", env="OPENRATES_LOG_LEVEL")
    structured_logging: bool = Field(
        default=True,
        env="OPENRATES_STRUCTURED_LOGGING"
    )
    log_format: str = Field(default="json", env="LOG_FORMAT")
    log_file: Optional[str] = Field(default="logs/app.log", env="LOG_FILE")

    # Monitoring
    prometheus_metrics_enabled: bool = Field(default=True, env="PROMETHEUS_METRICS_ENABLED")
    prometheus_metrics_port: int = Field(default=9090, env="PROMETHEUS_METRICS_PORT")

    # OpenTelemetry
    otel_enabled: bool = Field(default=False, env="OTEL_ENABLED")
    otel_service_name: str = Field(default="opengovrates-api", env="OTEL_SERVICE_NAME")
    otel_exporter_otlp_endpoint: Optional[str] = Field(default=None, env="OTEL_EXPORTER_OTLP_ENDPOINT")

    # Sentry
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    sentry_environment: str = Field(default="development", env="SENTRY_ENVIRONMENT")

    # Background Jobs
    celery_broker_url: str = Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND")
    celery_task_serializer: str = Field(default="json", env="CELERY_TASK_SERIALIZER")
    celery_result_serializer: str = Field(default="json", env="CELERY_RESULT_SERIALIZER")

    # Feature Flags
    enable_authentication: bool = Field(default=True, env="ENABLE_AUTHENTICATION")
    enable_rate_limiting: bool = Field(default=True, env="ENABLE_RATE_LIMITING")
    enable_caching: bool = Field(default=True, env="ENABLE_CACHING")
    enable_audit_logging: bool = Field(default=True, env="ENABLE_AUDIT_LOGGING")
    enable_file_uploads: bool = Field(default=True, env="ENABLE_FILE_UPLOADS")
    enable_email_notifications: bool = Field(default=True, env="ENABLE_EMAIL_NOTIFICATIONS")
    enable_background_jobs: bool = Field(default=True, env="ENABLE_BACKGROUND_JOBS")

    # Domain-specific settings
    default_case_priority: str = Field(default="medium", env="DEFAULT_CASE_PRIORITY")
    max_case_description_length: int = Field(default=10000, env="MAX_CASE_DESCRIPTION_LENGTH")
    max_cost_study_content_length: int = Field(default=50000, env="MAX_COST_STUDY_CONTENT_LENGTH")

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore",
        "env_prefix": "OPENRATES_"  # Prefix for environment variables
    }

    @validator('cors_origins', pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

    @validator('allowed_hosts', pre=True)
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(',')]
        return v

    @validator('allowed_file_types', pre=True)
    def parse_allowed_file_types(cls, v):
        if isinstance(v, str):
            return [ftype.strip() for ftype in v.split(',')]
        return v

    @validator('cors_allow_methods', pre=True)
    def parse_cors_allow_methods(cls, v):
        if isinstance(v, str):
            return [method.strip() for method in v.split(',')]
        return v

    @validator('cors_allow_headers', pre=True)
    def parse_cors_allow_headers(cls, v):
        if isinstance(v, str):
            return [header.strip() for header in v.split(',')]
        return v


def get_settings() -> Settings:
    """Get application settings."""
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file
    return Settings()