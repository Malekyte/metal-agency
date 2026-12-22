from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Metallurgy API"
    app_version: str = "0.4.0"
    app_timezone: str = "America/New_York"

    # PostgreSQL
    db_host: str
    db_port: int = 5432
    db_name: str
    db_user: str
    db_password: SecretStr

    # Paperless
    paperless_url: str
    paperless_token: SecretStr

    # OAuth identity provider
    oauth_issuer: str = (
        "https://auth.metal.sentinull.dev"
        "/application/o/metallurgy-gateway/"
    )

    oauth_jwks_url: str = (
        "https://auth.metal.sentinull.dev"
        "/application/o/metallurgy-gateway/jwks/"
    )

    # OAuth client and protected resource
    oauth_client_secret: SecretStr
    oauth_introspection_url: str = (
        "https://auth.metal.sentinull.dev/application/o/introspect/"
    )

    oauth_client_id: str = Field(min_length=1)
    oauth_resource: str = Field(min_length=1)
    oauth_audience: str = Field(min_length=1)

    # OAuth validation parameters
    oauth_max_token_lifetime_seconds: int = Field(
        default=300,
        ge=60,
        le=3600,
    )

    oauth_clock_skew_seconds: int = Field(
        default=15,
        ge=0,
        le=60,
    )

    oauth_jwks_cache_seconds: int = Field(
        default=300,
        ge=30,
        le=3600,
    )

    oauth_http_timeout_seconds: float = Field(
        default=5.0,
        gt=0,
        le=30,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
