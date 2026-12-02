from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from ..models.orm import Alert, Athlete, Device, DeviceStatus, SensorData, User
from .security import hash_password


def seed_initial_data(db: Session):
    # 1. Default Admin & Coach Users
    if not db.query(User).filter(User.username == "admin").first():
        db.add(User(
            username="admin",
            full_name="Head Coach & Admin",
            role="admin",
            password_hash=hash_password("admin1234"),
        ))
    if not db.query(User).filter(User.username == "coach").first():
        db.add(User(
            username="coach",
            full_name="Sports Science Coach",
            role="coach",
            password_hash=hash_password("coach1234"),
        ))

    # 2. Real Prototype Device (for ESP32 Integration)
    if not db.query(Device).filter(Device.device_id == "ASS-ARM-001").first():
        db.add(Device(
            device_id="ASS-ARM-001",
            api_key_hash=hash_password("ass-dev-key-001"),
            firmware_version="1.0.0",
            is_demo=False,
        ))
        db.add(DeviceStatus(
            device_id="ASS-ARM-001",
            connection_status="OFFLINE",
            battery_level=100,
            sensor_health="READY",
        ))

    # 3. Demo Device & Demo Athletes (Clearly flagged is_demo=True)
    if not db.query(Device).filter(Device.device_id == "DEMO-ARM-01").first():
        db.add(Device(
            device_id="DEMO-ARM-01",
            api_key_hash=hash_password("demo-key-01"),
            firmware_version="1.0.0-demo",
            is_demo=True,
        ))
        db.add(DeviceStatus(
            device_id="DEMO-ARM-01",
            connection_status="ONLINE",
            battery_level=84,
            sensor_health="OK",
        ))

    demo_athletes = [
        ("DEMO-ATH-01", "Somchai K. (DEMO)", 48, "male", "Running", 64.0, 138.0, False, "DEMO-ARM-01"),
        ("DEMO-ATH-02", "Suda W. (DEMO)", 44, "female", "Badminton", 66.0, 135.0, False, "DEMO-ARM-01"),
        ("DEMO-ATH-03", "Prasert T. (DEMO)", 64, "male", "Outdoor Walking", 68.0, 118.0, True, "DEMO-ARM-01"),
        ("DEMO-ATH-04", "Ploy S. (DEMO)", 24, "female", "Football", 62.0, 145.0, False, "DEMO-ARM-01"),
    ]
    for aid, name, age, sex, sport, rhr, base, hs, did in demo_athletes:
        if not db.query(Athlete).filter(Athlete.athlete_id == aid).first():
            db.add(Athlete(
                athlete_id=aid,
                name=name,
                age=age,
                sex=sex,
                sport_type=sport,
                resting_hr=rhr,
                personal_baseline_hr=base,
                heat_sensitive=hs,
                device_id=did,
                is_demo=True,
            ))

    db.commit()

    # 4. Seed Demo Telemetry & Alerts if empty
    if db.query(SensorData).count() == 0:
        now = datetime.now(timezone.utc)
        samples = [
            ("DEMO-ATH-01", 136.0, 98.0, 29.5, 58.0, 31.2, "NORMAL", "OK", 88),
            ("DEMO-ATH-01", 148.0, 97.5, 31.0, 62.0, 34.8, "WARNING", "OK", 86),
            ("DEMO-ATH-02", 168.0, 97.0, 33.5, 68.0, 41.5, "HIGH_RISK", "OK", 84),
            ("DEMO-ATH-03", 128.0, 98.5, 28.0, 55.0, 29.0, "NORMAL", "OK", 84),
        ]
        for idx, (aid, hr, spo2, t, h, hi, risk, stat, bat) in enumerate(samples):
            ts = now - timedelta(minutes=(len(samples) - idx) * 5)
            db.add(SensorData(
                athlete_id=aid,
                device_id="DEMO-ARM-01",
                timestamp=ts,
                heart_rate=hr,
                spo2=spo2,
                temperature=t,
                humidity=h,
                heat_index=hi,
                risk_level=risk,
                sensor_status=stat,
                battery_level=bat,
                is_demo=True,
            ))
            if risk in ("WARNING", "HIGH_RISK"):
                db.add(Alert(
                    athlete_id=aid,
                    timestamp=ts,
                    risk_level=risk,
                    alert_type="HEAT_STRESS_THRESHOLD",
                    sensor_status=stat,
                    recommended_action="Rest in shade, cool down & hydrate" if risk == "HIGH_RISK" else "Reduce intensity & hydrate",
                    is_demo=True,
                ))
        db.commit()
