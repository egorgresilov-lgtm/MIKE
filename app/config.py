from secrets import token_urlsafe

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    secret_key: str = token_urlsafe(32)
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

    class Config:
        env_file = ".env"


settings = Settings()
