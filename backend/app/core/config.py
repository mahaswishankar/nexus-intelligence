from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # App
    APP_NAME: str = "Nexus Intelligence"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/nexus"

    # API Keys
    NEWS_API_KEY: str = ""
    ETHERSCAN_API_KEY: str = ""

    # Scheduler
    FETCH_INTERVAL_SECONDS: int = 30

    class Config:
        env_file = ".env"

settings = Settings()
