"""Application configuration using Pydantic settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Groq API Configuration
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"  # Free and powerful model
    groq_temperature: float = 0.1  # Low temperature for consistent structured output
    groq_max_tokens: int = 1024

    # Application Settings
    app_name: str = "Insurance Document Validator"
    app_version: str = "0.1.0"
    valid_vessels_path: str = "provided_assets/valid_vessels.json"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
