"""Application settings, read from environment variables / a local .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Postgres connection string for the existing Supabase database, e.g.
    # postgresql+psycopg://postgres.<ref>:<password>@<host>:6543/postgres
    database_url: str | None = None

    # https://<project-ref>.supabase.co — used for the JWKS URL and the
    # token issuer check.
    supabase_url: str | None = None

    # Only needed for tokens signed with the legacy shared secret (HS256).
    # Tokens signed with Supabase's asymmetric keys (ES256/RS256) are verified
    # with the public JWKS instead, so no secret is required for them.
    supabase_jwt_secret: str | None = None

    jwt_audience: str = "authenticated"
    jwks_cache_seconds: int = 600

    # Comma-separated list of origins allowed by CORS.
    allowed_origins: str = "http://localhost:5000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def jwks_url(self) -> str | None:
        if not self.supabase_url:
            return None
        return f"{self.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def jwt_issuer(self) -> str | None:
        if not self.supabase_url:
            return None
        return f"{self.supabase_url.rstrip('/')}/auth/v1"


@lru_cache
def get_settings() -> Settings:
    return Settings()
