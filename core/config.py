from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    redis_host: str = Field(default="localhost", description="Redis host")
    redis_port: int = Field(default=6379, description="Redis port")
    redis_db: int = Field(default=0, description="Redis database number")

    log_level: str = Field(default="INFO", description="Logging level")

    # API Settings
    openapi_url: str = Field(
        default="/api/v1/docs", description="OpenAPI documentation URL"
    )
    api_title: str = Field(default="AVE Technologies API", description="API title")
    api_description: str = Field(
        default="Microservice for managing phone numbers and addresses",
        description="API description",
    )
    api_version: str = Field(default="0.1.0", description="API version")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
