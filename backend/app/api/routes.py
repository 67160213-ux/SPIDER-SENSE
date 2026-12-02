import csv
import io
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import desc
from sqlalchemy.orm import Session

# Import AI Risk Engine from workspace root
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if WORKSPACE_ROOT not in sys.path:
    sys.path.insert(0, WORKSPACE_ROOT)

from ai_engine import AthleteProfile, DataProcessor, HeatStressRiskEngine, RawTelemetry, RiskState

from ..database.db import get_db
from ..models.orm import Alert, Athlete, Device, DeviceStatus, SensorData, User
from ..schemas.dto import (
    AlertOut,
    AthleteCreate,
    AthleteOut,
    DeviceOut,
    SensorDataIn,
    SensorDataOut,
    SystemStatusOut,
    TokenResponse,
    UserCreate,
    UserOut,
)
from ..services.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_device_key,
    verify_password,
)
from ..services.notifier import send_emergency_webhook
from ..services.ws_manager import ws_manager

router = APIRouter(prefix="/api")

_processors: dict[str, DataProcessor] = {}
_risk_engine = HeatStressRiskEngine()


def _get_processor(athlete_id: str) -> DataProcessor:
    if athlete_id not in _processors:
        _processors[athlete_id] = DataProcessor(window_size=5)
    return _processors[athlete_id]


@router.post("/auth/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username, User.is_active == True).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    token = create_access_token(user.username, user.role)
    return TokenResponse(access_token=token, username=user.username, role=user.role)


@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(User).all()


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    u = User(
        username=payload.username,
        full_name=payload.full_name,
        role=payload.role,
        password_hash=hash_password(payload.password),
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.get("/athletes", response_model=List[AthleteOut])
def list_athletes(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Athlete).all()


@router.post("/athletes", response_model=AthleteOut, status_code=201)
def create_athlete(payload: AthleteCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if db.query(Athlete).filter(Athlete.athlete_id == payload.athlete_id).first():
        raise HTTPException(status_code=400, detail="Athlete ID already exists")
    athlete = Athlete(**payload.model_dump())
    db.add(athlete)
    db.commit()
    db.refresh(athlete)
    return athlete


@router.get("/devices", response_model=List[DeviceOut])
def list_devices(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    devices = db.query(Device).all()
    out = []
    for d in devices:
        st = d.status
        out.append(
            DeviceOut(
                device_id=d.device_id,
                firmware_version=d.firmware_version,
                connection_status=st.connection_status if st else "OFFLINE",
                battery_level=st.battery_level if st else 0,
                sensor_health=st.sensor_health if st else "UNKNOWN",
                last_seen=st.last_seen if st else d.created_at,
                is_demo=d.is_demo,
            )
        )
    return out


@router.post("/sensor-data", response_model=SensorDataOut, status_code=201)
async def ingest_sensor_data(
    payload: SensorDataIn,
    db: Session = Depends(get_db),
    device: Device = Depends(verify_device_key),
):
    if payload.device_id != device.device_id:
        raise HTTPException(status_code=403, detail="Device ID mismatch with API key")

    athlete = db.query(Athlete).filter(Athlete.athlete_id == payload.athlete_id).first()
    if not athlete:
        athlete = Athlete(
            athlete_id=payload.athlete_id,
            name=f"Athlete {payload.athlete_id}",
            device_id=device.device_id,
            is_demo=payload.is_demo or device.is_demo,
        )
        db.add(athlete)
        db.commit()
        db.refresh(athlete)

    # Evaluate using AI / Rule-Based Heat-Stress Engine
    now = datetime.now(timezone.utc)
    ts_ms = payload.timestamp_ms if payload.timestamp_ms is not None else int(now.timestamp() * 1000)

    bme_ok = payload.temperature is not None and payload.humidity is not None and "BME280" not in payload.sensor_status
    max_ok = "MAX30102" not in payload.sensor_status
    skin_ok = payload.heart_rate is not None and payload.heart_rate > 0 and "NO_SKIN" not in payload.sensor_status

    raw = RawTelemetry(
        timestamp_ms=ts_ms,
        athlete_id=athlete.athlete_id,
        heart_rate_bpm=payload.heart_rate,
        spo2_pct=payload.spo2,
        temperature_c=payload.temperature,
        humidity_pct=payload.humidity,
        sensor_quality=payload.sensor_quality,
        skin_contact=skin_ok,
        bme_connected=bme_ok,
        max_connected=max_ok,
    )
    prof = AthleteProfile(
        athlete_id=athlete.athlete_id,
        age=athlete.age,
        sex=athlete.sex,
        resting_hr=athlete.resting_hr,
        baseline_hr_active=athlete.personal_baseline_hr,
        activity_type=athlete.sport_type,
        heat_sensitive=athlete.heat_sensitive,
        on_beta_blocker=athlete.on_beta_blocker,
    )
    feats = _get_processor(athlete.athlete_id).process(raw, prof)
    risk = _risk_engine.evaluate(
        feats,
        activity_duration_min=payload.activity_duration_min,
        fall_detected=payload.fall_detected,
        profile=prof,
        sos_pressed=payload.sos_pressed,
    )

    is_demo_flag = bool(payload.is_demo or device.is_demo or athlete.is_demo)

    record = SensorData(
        athlete_id=athlete.athlete_id,
        device_id=device.device_id,
        timestamp=now,
        heart_rate=payload.heart_rate,
        spo2=payload.spo2,
        temperature=payload.temperature,
        humidity=payload.humidity,
        heat_index=round(risk.heat_index_c, 2) if risk.heat_index_c is not None else None,
        risk_level=risk.state.value,
        sensor_status=payload.sensor_status,
        battery_level=payload.battery_level,
        is_demo=is_demo_flag,
    )
    db.add(record)

    # Update Device Status
    dev_status = db.query(DeviceStatus).filter(DeviceStatus.device_id == device.device_id).first()
    if not dev_status:
        dev_status = DeviceStatus(device_id=device.device_id)
        db.add(dev_status)
    dev_status.connection_status = "ONLINE"
    dev_status.battery_level = payload.battery_level
    dev_status.sensor_health = payload.sensor_status
    dev_status.last_seen = now

    # Create Alert if WARNING / HIGH_RISK / SENSOR_ERROR
    if risk.state in (RiskState.WARNING, RiskState.HIGH_RISK, RiskState.SENSOR_ERROR):
        alert_type = (
            "SOS_EMERGENCY" if payload.sos_pressed
            else "FALL_DETECTED" if payload.fall_detected
            else "SENSOR_FAULT" if risk.state == RiskState.SENSOR_ERROR
            else "HEAT_STRESS"
        )
        db.add(
            Alert(
                athlete_id=athlete.athlete_id,
                timestamp=now,
                risk_level=risk.state.value,
                alert_type=alert_type,
                sensor_status=payload.sensor_status,
                recommended_action=risk.advice,
                is_demo=is_demo_flag,
            )
        )
        if risk.state == RiskState.HIGH_RISK and not is_demo_flag:
            await send_emergency_webhook(
                f"SPIDER SENSE - {alert_type}",
                f"User: {athlete.name} ({athlete.athlete_id})\nHR: {payload.heart_rate} BPM | HI: {record.heat_index} C\nAction: {risk.advice}",
            )

    db.commit()
    db.refresh(record)

    # Broadcast real-time update via WebSocket
    await ws_manager.broadcast_json({
        "type": "TELEMETRY_UPDATE",
        "data": {
            "athlete_id": record.athlete_id,
            "device_id": record.device_id,
            "timestamp": record.timestamp.isoformat(),
            "heart_rate": record.heart_rate,
            "spo2": record.spo2,
            "temperature": record.temperature,
            "humidity": record.humidity,
            "heat_index": record.heat_index,
            "risk_level": record.risk_level,
            "sensor_status": record.sensor_status,
            "battery_level": record.battery_level,
            "advice": risk.advice,
            "hydration_due": risk.hydration_due,
            "sos_pressed": payload.sos_pressed,
            "fall_detected": payload.fall_detected,
            "is_demo": record.is_demo,
        },
    })

    return record


@router.post("/ble-bridge", response_model=SensorDataOut, status_code=201)
async def ble_bridge_ingest(
    payload: SensorDataIn,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Allows authenticated Web Bluetooth (Chrome Mobile) Companion to forward BLE telemetry."""
    device = db.query(Device).filter(Device.device_id == payload.device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Registered device_id not found")
    return await ingest_sensor_data(payload=payload, db=db, device=device)


@router.get("/sensor-data/{athlete_id}", response_model=List[SensorDataOut])
def get_sensor_data(
    athlete_id: str,
    limit: int = Query(default=100, ge=1, le=2000),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return (
        db.query(SensorData)
        .filter(SensorData.athlete_id == athlete_id)
        .order_by(desc(SensorData.timestamp))
        .limit(limit)
        .all()
    )


@router.get("/alerts", response_model=List[AlertOut])
def list_alerts(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Alert).order_by(desc(Alert.timestamp)).limit(limit).all()


@router.patch("/alerts/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.acknowledged = True
    db.commit()
    db.refresh(alert)
    await ws_manager.broadcast_json({"type": "ALERT_ACK", "alert_id": alert.id})
    return alert


@router.get("/analytics/{athlete_id}", response_model=List[SensorDataOut])
def get_analytics(
    athlete_id: str,
    range_window: str = Query(default="24h", pattern="^(1h|6h|24h|7d|30d)$"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    delta_map = {
        "1h": timedelta(hours=1),
        "6h": timedelta(hours=6),
        "24h": timedelta(hours=24),
        "7d": timedelta(days=7),
        "30d": timedelta(days=30),
    }
    cutoff = datetime.now(timezone.utc) - delta_map[range_window]
    return (
        db.query(SensorData)
        .filter(SensorData.athlete_id == athlete_id, SensorData.timestamp >= cutoff)
        .order_by(SensorData.timestamp.asc())
        .all()
    )


@router.get("/export/{athlete_id}")
def export_athlete_csv(
    athlete_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    rows = (
        db.query(SensorData)
        .filter(SensorData.athlete_id == athlete_id)
        .order_by(SensorData.timestamp.asc())
        .all()
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["timestamp", "athlete_id", "heart_rate", "spo2", "temperature", "humidity", "heat_index", "risk_level", "sensor_status", "battery_level", "is_demo"])
    for r in rows:
        writer.writerow([r.timestamp.isoformat(), r.athlete_id, r.heart_rate, r.spo2, r.temperature, r.humidity, r.heat_index, r.risk_level, r.sensor_status, r.battery_level, r.is_demo])
    return Response(content=output.getvalue(), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={athlete_id}_telemetry.csv"})


@router.get("/system/status", response_model=SystemStatusOut)
def get_system_status(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    athletes = db.query(Athlete).all()
    active_devices = db.query(DeviceStatus).filter(DeviceStatus.connection_status == "ONLINE").count()

    normal_cnt = 0
    warn_cnt = 0
    high_cnt = 0
    for a in athletes:
        latest = (
            db.query(SensorData)
            .filter(SensorData.athlete_id == a.athlete_id)
            .order_by(desc(SensorData.timestamp))
            .first()
        )
        if latest:
            if latest.risk_level == "NORMAL":
                normal_cnt += 1
            elif latest.risk_level == "WARNING":
                warn_cnt += 1
            elif latest.risk_level == "HIGH_RISK":
                high_cnt += 1

    demo_cnt = db.query(SensorData).filter(SensorData.is_demo == True).count()
    real_cnt = db.query(SensorData).filter(SensorData.is_demo == False).count()

    return SystemStatusOut(
        status="OPERATIONAL",
        total_athletes=len(athletes),
        active_devices=active_devices,
        normal_athletes=normal_cnt,
        warning_athletes=warn_cnt,
        high_risk_alerts=high_cnt,
        demo_mode_records=demo_cnt,
        real_mode_records=real_cnt,
    )
