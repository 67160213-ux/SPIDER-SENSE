from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from ..database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    full_name = Column(String(128), nullable=False)
    role = Column(String(32), nullable=False, default="coach")  # admin, coach, athlete
    password_hash = Column(String(256), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Athlete(Base):
    __tablename__ = "athletes"

    athlete_id = Column(String(32), primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    age = Column(Integer, nullable=True)
    sex = Column(String(16), nullable=False, default="unspecified")
    sport_type = Column(String(64), nullable=False, default="Running")
    resting_hr = Column(Float, nullable=False, default=65.0)
    personal_baseline_hr = Column(Float, nullable=True)
    heat_sensitive = Column(Boolean, default=False, nullable=False)
    on_beta_blocker = Column(Boolean, default=False, nullable=False)
    device_id = Column(String(32), ForeignKey("devices.device_id", ondelete="SET NULL"), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    device = relationship("Device", back_populates="athletes")
    sessions = relationship("ActivitySession", back_populates="athlete", cascade="all, delete-orphan")
    telemetry = relationship("SensorData", back_populates="athlete", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="athlete", cascade="all, delete-orphan")


class Device(Base):
    __tablename__ = "devices"

    device_id = Column(String(32), primary_key=True, index=True)
    api_key_hash = Column(String(256), nullable=False)
    firmware_version = Column(String(32), nullable=False, default="1.0.0")
    is_demo = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    athletes = relationship("Athlete", back_populates="device")
    status = relationship("DeviceStatus", back_populates="device", uselist=False, cascade="all, delete-orphan")


class DeviceStatus(Base):
    __tablename__ = "device_status"

    device_id = Column(String(32), ForeignKey("devices.device_id", ondelete="CASCADE"), primary_key=True)
    connection_status = Column(String(32), nullable=False, default="OFFLINE")  # ONLINE / OFFLINE
    battery_level = Column(Integer, nullable=False, default=0)
    sensor_health = Column(String(64), nullable=False, default="UNKNOWN")
    last_seen = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    device = relationship("Device", back_populates="status")


class ActivitySession(Base):
    __tablename__ = "activity_sessions"

    session_id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(String(32), ForeignKey("athletes.athlete_id", ondelete="CASCADE"), nullable=False, index=True)
    sport_type = Column(String(64), nullable=False)
    start_time = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)

    athlete = relationship("Athlete", back_populates="sessions")


class SensorData(Base):
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(String(32), ForeignKey("athletes.athlete_id", ondelete="CASCADE"), nullable=False)
    device_id = Column(String(32), ForeignKey("devices.device_id", ondelete="SET NULL"), nullable=True)
    session_id = Column(Integer, ForeignKey("activity_sessions.session_id", ondelete="SET NULL"), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    heart_rate = Column(Float, nullable=True)
    spo2 = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    heat_index = Column(Float, nullable=True)
    risk_level = Column(String(32), nullable=False, default="UNKNOWN")
    sensor_status = Column(String(64), nullable=False, default="OK")
    battery_level = Column(Integer, nullable=False, default=100)
    is_demo = Column(Boolean, default=False, nullable=False)

    athlete = relationship("Athlete", back_populates="telemetry")

    __table_args__ = (
        Index("ix_sensor_data_athlete_ts", "athlete_id", "timestamp"),
        Index("ix_sensor_data_ts", "timestamp"),
    )


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(String(32), ForeignKey("athletes.athlete_id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
    risk_level = Column(String(32), nullable=False)
    alert_type = Column(String(64), nullable=False)
    sensor_status = Column(String(64), nullable=False)
    recommended_action = Column(Text, nullable=False)
    acknowledged = Column(Boolean, default=False, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)

    athlete = relationship("Athlete", back_populates="alerts")
