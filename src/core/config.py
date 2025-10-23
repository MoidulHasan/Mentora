"""
Configuration management using Pydantic settings
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # LLM Configuration
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-3.5-turbo"

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./tutoring.db"

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG_MODE: bool = True

    # Session Configuration
    SESSION_TIMEOUT_MINUTES: int = 30
    MAX_CONVERSATION_HISTORY: int = 20

    # LLM Settings
    MAX_TOKENS: int = 500
    TEMPERATURE: float = 0.7

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
