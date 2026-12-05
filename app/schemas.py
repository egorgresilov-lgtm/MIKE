from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.services.url_security import validate_public_http_url


# --- Monitor Schemas ---

class MonitorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: str
    method: str = "GET"
    expected_status: int = 200
    check_interval_seconds: int = 60
    is_enabled: bool = True

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        return validate_public_http_url(value)


class MonitorUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    url: Optional[str] = None
    method: Optional[str] = None
    expected_status: Optional[int] = None
    check_interval_seconds: Optional[int] = None
    is_enabled: Optional[bool] = None

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            return validate_public_http_url(value)
        return value


class MonitorResponse(BaseModel):
    id: int
    name: str
    url: str
    method: str
    expected_status: int
    check_interval_seconds: int
    is_enabled: bool
    last_checked_at: Optional[datetime] = None
    last_status_code: Optional[int] = None
    last_response_time_ms: Optional[float] = None
    is_up: Optional[bool] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Check History Schemas ---

class CheckHistoryResponse(BaseModel):
    id: int
    monitor_id: int
    status_code: Optional[int] = None
    response_time_ms: Optional[float] = None
    is_up: Optional[bool] = None
    error_message: Optional[str] = None
    checked_at: datetime

    class Config:
        from_attributes = True


# --- Alert Schemas ---

class AlertResponse(BaseModel):
    id: int
    monitor_id: int
    status: str
    message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# --- Dashboard / Stats Schemas ---

class MonitorStats(BaseModel):
    total_monitors: int
    monitors_up: int
    monitors_down: int
    monitors_disabled: int
    avg_response_time_ms: Optional[float] = None
