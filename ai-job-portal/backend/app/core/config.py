from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "AI Job Apply Portal"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    FRONTEND_URL: str = "http://localhost:3000"

    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"

    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None

    SENDGRID_API_KEY: Optional[str] = None
    FROM_EMAIL: str = "noreply@aijobportal.com"
    FROM_NAME: str = "AI Job Portal"

    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_BUCKET_NAME: Optional[str] = None
    AWS_REGION: str = "us-east-1"

    CRAWLER_INTERVAL_MINUTES: int = 30
    MAX_JOBS_PER_CRAWL: int = 100

    AUTO_APPLY_ENABLED: bool = True
    AUTO_APPLY_THRESHOLD: int = 85
    APPROVAL_REQUIRED_THRESHOLD: int = 70

    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
