# ATHLETE SPIDER SENSE — DASHBOARD & SYSTEM INTEGRATION (PROMPT 05)

> **Document ID:** `ASS-INT-005`  
> **Architecture:** `ESP32 (Wi-Fi/BLE) → FastAPI Backend + AI Engine → SQLite DB → React WebSocket Dashboard`

---

## 1. TECHNOLOGY STACK RATIONALE

| ชั้นระบบ | เทคโนโลยีที่เลือก | เหตุผลทางวิศวกรรม |
| :--- | :--- | :--- |
| **Frontend** | React + TypeScript + Tailwind CSS + Custom SVG Charts | Type-safe, พัฒนา UI โทน Dark Navy/Cyan/Emerald/Orange/Red ได้รวดเร็วและไม่หนักเครื่อง |
| **Backend** | Python + FastAPI + Uvicorn | ประสิทธิภาพสูง, รองรับ Async WebSocket ในตัว และเชื่อมต่อกับ `ai_engine` (Python) ได้โดยตรง |
| **Database** | SQLite (Prototype) → PostgreSQL (Production) | SQLite ไม่ต้องติดตั้ง Server แยกในขั้น Prototype; Schema ออกแบบผ่าน SQLAlchemy จึงย้ายไป PostgreSQL ได้ทันที |
| **Real-time** | REST API (`POST /api/sensor-data`) + WebSocket (`/ws/live`) | ESP32 ส่ง JSON ผ่าน HTTP POST พร้อม Header `X-Device-Key` ได้ง่าย และ Backend กระจายผลขึ้นหน้าจอทันทีผ่าน WebSocket |

---

## 2. SECURITY & DATA SEPARATION
1. **User Authentication:** ใช้ `POST /api/auth/login` รับ JWT (HS256) และเก็บรหัสผ่านด้วย `PBKDF2-HMAC-SHA256` (120,000 iterations + random salt)
2. **Device Authentication:** ESP32 ต้องส่ง Header `X-Device-Id` และ `X-Device-Key` ทุกครั้งที่ `POST /api/sensor-data` (ห้ามเปิด Endpoint รับข้อมูลสุขภาพโดยไม่มี Auth)
3. **DEMO DATA vs REAL SENSOR DATA:** ฐานข้อมูลและ UI แยก `is_demo = true` (`DEMO DATA (Simulated)`) ออกจาก `is_demo = false` (`REAL SENSOR DATA`) ด้วยป้ายกำกับสีส้ม/เขียวอย่างชัดเจน

---

## 3. API DOCUMENTATION (สรุป Endpoints หลัก)

| Method & Endpoint | Auth | คำอธิบาย |
| :--- | :---: | :--- |
| `POST /api/auth/login` | Public | เข้าสู่ระบบด้วย `username`, `password` (Form) → คืนค่า `access_token` |
| `GET /api/system/status` | Bearer JWT | สรุปจำนวนนักกีฬา, Active Devices, Normal/Warning/High Risk, Demo vs Real counts |
| `GET /api/athletes` / `POST /api/athletes` | Bearer JWT | ดูรายชื่อและลงทะเบียนนักกีฬาใหม่ |
| `GET /api/devices` | Bearer JWT | ดูสถานะอุปกรณ์, Battery %, Firmware Version, Sensor Health |
| `POST /api/sensor-data` | Device Key | รับข้อมูลจาก ESP32 (`device_id`, `athlete_id`, `heart_rate`, `spo2`, `temperature`, `humidity`, `sensor_status`, `sensor_quality`, `battery_level`) → ประมวลผลด้วย AI Engine → Broadcast ผ่าน `/ws/live` |
| `GET /api/sensor-data/{athlete_id}` | Bearer JWT | ดึงข้อมูลย้อนหลังล่าสุดของนักกีฬา |
| `GET /api/analytics/{athlete_id}?range_window=24h` | Bearer JWT | ดึงกราฟย้อนหลัง (`1h`, `6h`, `24h`, `7d`, `30d`) |
| `GET /api/alerts` | Bearer JWT | ประวัติการแจ้งเตือนความเสี่ยงและ Sensor Fault |
| `GET /api/export/{athlete_id}` | Bearer JWT | ดาวน์โหลดข้อมูล CSV |
| `WS /ws/live?token=<JWT>` | Bearer JWT | ช่องทาง WebSocket รับอัปเดต Telemetry แบบ Real-time |

---

## 4. INSTALLATION, RUNNING & ESP32 INTEGRATION GUIDE

### ขั้นที่ 1: รัน Backend (FastAPI + SQLite)
```powershell
cd d:\sensor\backend
python -m pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- API Docs (Swagger UI): `http://localhost:8000/docs`
- Default Admin Login: `admin` / `admin1234`
- Default Real ESP32 Device Credentials: `X-Device-Id: ASS-ARM-001`, `X-Device-Key: ass-dev-key-001`

### ขั้นที่ 2: รัน Frontend (React + Vite)
```powershell
cd d:\sensor\frontend
npm install
npm run dev
```
- เปิดเบราว์เซอร์ไปที่ `http://localhost:5173`

### ขั้นที่ 3: เชื่อมต่อ ESP32 เข้ากับระบบ Real-time
1. ใน [config.h](../firmware/include/config.h) ตั้งค่า `WIFI_SSID`, `WIFI_PASSWORD` และ `DASHBOARD_API_URL` เป็น `http://<IP_OF_BACKEND>:8000/api/sensor-data`
2. ใน [communication_manager.cpp](../firmware/src/communication_manager.cpp) เพิ่ม Header `http.addHeader("X-Device-Id", DEVICE_ID);` และ `http.addHeader("X-Device-Key", "ass-dev-key-001");` ก่อนเรียก `http.POST(payload)`

### ขั้นที่ 4: รันชุดทดสอบ (Testing Guide)
```powershell
# ทดสอบ AI Risk Engine (8 tests)
python -m unittest discover -s d:\sensor\ai_engine\tests -v

# ทดสอบ Backend API, SQLite, Auth, Security & WebSocket
python -m pytest d:\sensor\tests\test_backend_integration.py -v
```
