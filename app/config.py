"""
Configuration management for the Long Love application.

This module handles loading and validating environment variables using Pydantic Settings.
"""

from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., description="OpenAI API key for AI features")
    
    # AI Configuration
    ai_model_preference: str = Field(default="gpt-3.5-turbo", description="Preferred AI model (gpt-3.5-turbo or gpt-4)")
    ai_temperature_default: float = Field(default=0.7, description="Default temperature for AI generation")
    ai_max_tokens_default: int = Field(default=200, description="Default max tokens for AI generation")
    ai_rate_limit_per_minute: int = Field(default=60, description="AI API rate limit per minute")
    ai_cache_enabled: bool = Field(default=True, description="Enable AI response caching")
    
    # Google Calendar Configuration
    google_calendar_credentials_path: str = Field(
        default="./credentials/google_calendar_credentials.json",
        description="Path to Google Calendar credentials JSON file"
    )
    
    # Security Configuration
    secret_key: str = Field(..., description="Secret key for JWT tokens and sessions")
    
    # JWT Configuration
    jwt_secret_key: str = Field(..., description="Secret key for JWT token signing")
    jwt_algorithm: str = Field(default="HS256", description="JWT signing algorithm")
    jwt_access_token_expire_minutes: int = Field(default=1440, description="JWT token expiration time in minutes (24 hours)")
    
    # Password Hashing Configuration
    bcrypt_rounds: int = Field(default=12, description="Number of rounds for bcrypt password hashing")
    
    # Application Configuration
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Host to bind the server to")
    port: int = Field(default=8000, description="Port to bind the server to")
    
    # CORS Configuration
    allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:8080",
        description="Allowed CORS origins (comma-separated)"
    )
    
    # Database Configuration (for future use)
    database_url: Optional[str] = Field(
        default=None,
        description="Database connection URL"
    )
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
