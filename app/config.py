import os
from pathlib import Path
from secrets import token_urlsafe

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


DEFAULT_SECRET_KEY_PATH = Path(__file__).resolve().parents[1] / ".secret_key"


def load_or_create_secret_key(path: Path = DEFAULT_SECRET_KEY_PATH) -> str:
    try:
        secret_key = path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        path.parent.mkdir(parents=True, exist_ok=True)
        secret_key = token_urlsafe(48)
        try:
            descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            secret_key = path.read_text(encoding="utf-8").strip()
        else:
            with os.fdopen(descriptor, "w", encoding="utf-8") as secret_file:
                secret_file.write(secret_key)

    if len(secret_key) < 32:
        raise ValueError("SECRET_KEY must be at least 32 characters")
    return secret_key


class Settings(BaseSettings):
    secret_key: str = Field(default_factory=load_or_create_secret_key, min_length=32)
    admin_username: str = "admin"
    admin_password: str = ""

    # Database
    database_url: str = "sqlite:///./monitoring.db"

    # Monitoring
    check_interval_seconds: int = 60
    request_timeout_seconds: int = 10
    default_expected_status: int = 200

    # Notifications (placeholder for future integration)
    notification_webhook_url: str = ""

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    @field_validator("admin_password")
    @classmethod
    def validate_admin_password(cls, value: str) -> str:
        if value and len(value) < 12:
            raise ValueError("ADMIN_PASSWORD must be at least 12 characters")
        return value

    class Config:
        env_file = ".env"


settings = Settings()
