import os
import sys
import tempfile
from fastapi.testclient import TestClient

# Use an isolated temporary SQLite database for tests
TMP_DB = os.path.join(tempfile.gettempdir(), "test_ass_backend.db")
if os.path.exists(TMP_DB):
    os.remove(TMP_DB)
os.environ["DATABASE_URL"] = f"sqlite:///{TMP_DB}"

BACKEND_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app.main import app  # noqa: E402


def get_auth_headers(client: TestClient, username: str = "admin", password: str = "admin1234"):
    res = client.post("/api/auth/login", data={"username": username, "password": password})
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, token


def test_security_unauthenticated_rejected():
    with TestClient(app) as client:
        assert client.get("/api/athletes").status_code == 401
        assert client.get("/api/alerts").status_code == 401
        assert client.get("/api/system/status").status_code == 401
        assert client.post("/api/sensor-data", json={}).status_code == 401


def test_auth_login_and_seeded_demo_data():
    with TestClient(app) as client:
        headers, _ = get_auth_headers(client)
        st = client.get("/api/system/status", headers=headers)
        assert st.status_code == 200
        body = st.json()
        assert body["total_athletes"] >= 3
        assert body["demo_mode_records"] >= 1


def test_esp32_device_ingestion_and_websocket_live():
    with TestClient(app) as client:
        headers, token = get_auth_headers(client)

        # Register a REAL athlete
        ath_res = client.post(
            "/api/athletes",
            headers=headers,
            json={
                "athlete_id": "ATH-REAL-01",
                "name": "Real Test Runner",
                "age": 21,
                "sport_type": "Running",
                "resting_hr": 60,
                "device_id": "ASS-ARM-001",
                "is_demo": False,
            },
        )
        assert ath_res.status_code == 201

        # Connect WebSocket and ingest ESP32 telemetry with valid Device API Key
        with client.websocket_connect(f"/ws/live?token={token}") as ws:
            ingest_res = client.post(
                "/api/sensor-data",
                headers={
                    "X-Device-Id": "ASS-ARM-001",
                    "X-Device-Key": "ass-dev-key-001",
                },
                json={
                    "device_id": "ASS-ARM-001",
                    "athlete_id": "ATH-REAL-01",
                    "heart_rate": 172.0,
                    "spo2": 97.5,
                    "temperature": 33.5,
                    "humidity": 72.0,
                    "sensor_status": "OK",
                    "sensor_quality": 90,
                    "battery_level": 88,
                    "is_demo": False,
                },
            )
            assert ingest_res.status_code == 201
            rec = ingest_res.json()
            assert rec["is_demo"] is False
            assert rec["risk_level"] == "HIGH_RISK"

            ws_msg = ws.receive_json()
            assert ws_msg["type"] == "TELEMETRY_UPDATE"
            assert ws_msg["data"]["athlete_id"] == "ATH-REAL-01"
            assert ws_msg["data"]["is_demo"] is False

        # Verify Analytics & CSV Export
        ana = client.get("/api/analytics/ATH-REAL-01?range_window=24h", headers=headers)
        assert ana.status_code == 200
        assert len(ana.json()) == 1

        csv_res = client.get("/api/export/ATH-REAL-01", headers=headers)
        assert csv_res.status_code == 200
        assert "ATH-REAL-01" in csv_res.text

        # Verify Alert Acknowledge & Web BLE Bridge endpoints
        alerts_res = client.get("/api/alerts", headers=headers)
        assert alerts_res.status_code == 200
        alerts_list = alerts_res.json()
        assert len(alerts_list) >= 1
        ack_res = client.patch(f"/api/alerts/{alerts_list[0]['id']}/acknowledge", headers=headers)
        assert ack_res.status_code == 200
        assert ack_res.json()["acknowledged"] is True

        ble_res = client.post(
            "/api/ble-bridge",
            headers=headers,
            json={
                "device_id": "ASS-ARM-001",
                "athlete_id": "ATH-REAL-01",
                "heart_rate": 140.0,
                "spo2": 98.0,
                "temperature": 29.0,
                "humidity": 55.0,
                "sensor_status": "OK",
                "sensor_quality": 90,
                "battery_level": 87,
                "sos_pressed": True,
                "is_demo": False,
            },
        )
        assert ble_res.status_code == 201
        assert ble_res.json()["risk_level"] == "HIGH_RISK"
