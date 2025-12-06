import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):

    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    redis_port: int = os.getenv("REDIS_PORT", 6379)
    redis_db: int = os.getenv("REDIS_DB", 0)
    
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # API Settings
    openapi_url: str = os.getenv("OPENAPI_URL", '/api/v1/docs')
    api_title: str = os.getenv("API_TITLE", "Logging Microservice")
    api_description: str = os.getenv("API_DESCRIPTION", "Microservice for logging API requests and responses")
    api_version: str = os.getenv("API_VERSION", "0.1.0")
    
    class Config:
        env_file = ".env"


settings = Settings()
