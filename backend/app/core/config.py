# ==========================================================================
# app/core/config.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Every production app needs ONE place that reads environment variables.
#   Without this, you'd end up with `os.getenv("DATABASE_URL")` scattered
#   across 20 files — impossible to maintain and easy to typo.
#
# WHY THIS ARCHITECTURE:
#   We use `pydantic-settings` (the official successor to pydantic v1's
#   BaseSettings). It gives us:
#     - Type validation on startup (fails fast if a var is missing/wrong type)
#     - Auto-loading from a `.env` file
#     - Autocomplete in your IDE (settings.DATABASE_URL, not a raw string)
#
# HOW THIS CONNECTS:
#   - app/database/database.py reads settings.DATABASE_URL to create the DB engine
#   - app/core/security.py reads JWT_SECRET_KEY / ALGORITHM to sign tokens
#   - app/main.py reads CORS_ORIGINS to configure CORS middleware
# ==========================================================================

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Database ---
    DATABASE_URL: str

    # --- JWT Auth ---
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # --- App ---
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        """
        Why a property instead of a field:
        CORS_ORIGINS is stored as a comma-separated string in .env
        (e.g. "http://localhost:3000,https://myapp.com") because env vars
        are always strings. This property converts it into a Python list
        only when needed, keeping the raw setting simple.
        """
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # Tells pydantic-settings to load variables from a `.env` file in
    # addition to real environment variables (real env vars always win —
    # useful in Docker/CI where you inject vars directly).
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# Singleton instance — imported everywhere as `from app.core.config import settings`.
# Creating it once at import time means env validation happens immediately
# when the app boots, not buried inside some request handler later.
settings = Settings()
