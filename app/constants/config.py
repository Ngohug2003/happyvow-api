from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "E-Invitation API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/einvitation"
    DATABASE_ECHO: bool = False

    # Auth
    SECRET_KEY: str = "changeme-super-secret-key-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    ALGORITHM: str = "HS256"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",   # FE Next.js
        "http://localhost:5173",   # Admin Vite
    ]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
