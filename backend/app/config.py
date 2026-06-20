import logging
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

_INSECURE_SECRET_KEY = "change-me-in-production"


class Settings(BaseSettings):
    APP_NAME: str = "AI Assignment Roaster"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/ai_assignment_roaster"

    SECRET_KEY: str = _INSECURE_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/google/callback"

    OPENAI_API_KEY: str = ""

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    FROM_EMAIL: str = ""

    GITHUB_TOKEN: str = ""

    FRONTEND_URL: str = "http://localhost:5173"
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    MAX_REPO_FILES: int = 10
    MAX_REPO_SIZE_KB: int = 500
    SUBMISSIONS_PER_EMAIL_PER_HOUR: int = 3

    model_config = SettingsConfigDict(env_file=["../.env", ".env"], case_sensitive=True, extra="ignore")


settings = Settings()

# Fail fast if the insecure default SECRET_KEY was not overridden in production.
if not settings.DEBUG and settings.SECRET_KEY == _INSECURE_SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY must be changed from the default value before running in production. "
        "Set the SECRET_KEY environment variable to a long random string."
    )
