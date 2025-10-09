"""Application configuration using Pydantic settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Gemini API Configuration
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"  # Fast and efficient model (latest stable)
    gemini_temperature: float = 0.1  # Low temperature for consistent structured output
    gemini_max_tokens: int = 1024

    # Application Settings
    app_name: str = "Insurance Document Validator"
    app_version: str = "0.1.0"
    valid_vessels_path: str = "provided_assets/valid_vessels.json"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
