from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    This is intentionally small and focused to keep configuration explicit.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    anthropic_api_key: str
    anthropic_model: str = "claude-haiku-4-5"
    supabase_project_id: str
    supabase_api_key: str

    @property
    def supabase_url(self) -> str:
        # Supabase projects follow this stable URL shape.
        return f"https://{self.supabase_project_id}.supabase.co"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance so env is read once."""

    return Settings()

