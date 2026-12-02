from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    full_name: str = Field(..., min_length=1, max_length=128)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="coach")


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class AthleteCreate(BaseModel):
    athlete_id: str = Field(..., min_length=2, max_length=32)
    name: str = Field(..., min_length=1, max_length=128)
    age: Optional[int] = Field(default=None, ge=5, le=95)
    sex: str = Field(default="unspecified")
    sport_type: str = Field(default="Running")
    resting_hr: float = Field(default=65.0, ge=35.0, le=120.0)
    personal_baseline_hr: Optional[float] = Field(default=None, ge=40.0, le=200.0)
    heat_sensitive: bool = False
    on_beta_blocker: bool = False
    device_id: Optional[str] = None
    is_demo: bool = False


class AthleteOut(AthleteCreate):
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceOut(BaseModel):
    device_id: str
    firmware_version: str
    connection_status: str
    battery_level: int
    sensor_health: str
    last_seen: datetime
    is_demo: bool


class SensorDataIn(BaseModel):
    device_id: str = Field(..., min_length=2, max_length=32)
    athlete_id: str = Field(..., min_length=2, max_length=32)
    heart_rate: Optional[float] = Field(default=None)
    spo2: Optional[float] = Field(default=None)
    temperature: Optional[float] = Field(default=None)
    humidity: Optional[float] = Field(default=None)
    sensor_status: str = Field(default="OK")
    sensor_quality: int = Field(default=85, ge=0, le=100)
    battery_level: int = Field(default=100, ge=0, le=100)
    timestamp_ms: Optional[int] = None
    activity_duration_min: float = Field(default=0.0, ge=0.0)
    fall_detected: bool = False
    sos_pressed: bool = False
    is_demo: bool = False


class SensorDataOut(BaseModel):
    id: int
    athlete_id: str
    device_id: Optional[str]
    timestamp: datetime
    heart_rate: Optional[float]
    spo2: Optional[float]
    temperature: Optional[float]
    humidity: Optional[float]
    heat_index: Optional[float]
    risk_level: str
    sensor_status: str
    battery_level: int
    is_demo: bool

    class Config:
        from_attributes = True


class AlertOut(BaseModel):
    id: int
    athlete_id: str
    timestamp: datetime
    risk_level: str
    alert_type: str
    sensor_status: str
    recommended_action: str
    acknowledged: bool
    is_demo: bool

    class Config:
        from_attributes = True


class SystemStatusOut(BaseModel):
    status: str
    total_athletes: int
    active_devices: int
    normal_athletes: int
    warning_athletes: int
    high_risk_alerts: int
    demo_mode_records: int
    real_mode_records: int
