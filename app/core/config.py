"""AgriSmart Application Configuration"""
import os
from decimal import Decimal
from datetime import datetime, timezone
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings loaded from environment"""

    # Application
    APP_NAME: str = Field("AgriSmart API", env="APP_NAME")
    APP_VERSION: str = Field("1.0.0", env="APP_VERSION")
    APP_DESCRIPTION: str = "Multi-tenant Farm Management API"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "info"

    # Database - supports Supabase DATABASE_URL
    DATABASE_URL: str = Field("", env="DATABASE_URL")
    POSTGRES_DB: str = Field("agri_smart", env="POSTGRES_DB")
    POSTGRES_USER: str = Field("postgres", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field("", env="POSTGRES_PASSWORD")
    POSTGRES_HOST: str = Field("localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(5432, env="POSTGRES_PORT")

    # Supabase specific
    SUPABASE_PROJECT_ID: str = Field("", env="SUPABASE_PROJECT_ID")
    SUPABASE_PUBLISH_KEY: str = Field("", env="SUPABASE_PUBLISH_KEY")

    # Redis
    REDIS_HOST: str = Field("localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(6379, env="REDIS_PORT")

    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")  # Required
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 30 days
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Payment
    M_PESA_CONSUMER_KEY: str = ""
    M_PESA_CONSUMER_SECRET: str = ""
    M_PESA_PASSKEY: str = ""
    M_PESA_SHORTCODE: str = ""

    # AI
    OPENAI_API_KEY: str = ""

    # CORS
    BACKEND_CORS_ORIGINS: list = Field(default_factory=list)
    CORS_ORIGINS: str = ""
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"]
    CORS_ALLOW_HEADERS: list = ["*"]

    @field_validator("POSTGRES_PORT", mode="before")
    @classmethod
    def parse_port(cls, v):
        return int(v) if v else 5432

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "allow",
    }

settings = Settings()