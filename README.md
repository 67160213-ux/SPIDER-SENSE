# SPIDER SENSE — Heat & Pulse Monitor

**SPIDER SENSE** คือระบบสวมใส่อัจฉริยะรูปแบบปลอกรัดต้นแขน (**Smart Armband**) สำหรับเฝ้าระวังความเสี่ยงจากความร้อนและภาวะชีพจรผิดปกติแบบเรียลไทม์ ออกแบบให้รองรับ **นักกีฬาวัยกลางคน ผู้สูงอายุ และผู้ใช้งานทุกเพศทุกวัย** รวมถึงผู้ที่ทานยาลดความดัน/หัวใจ (Beta-Blockers)

> **ข้อจำกัดทางการแพทย์ (Medical Disclaimer):** ระบบนี้เป็นเครื่องมือ **เฝ้าระวังและแจ้งเตือนความเสี่ยงเบื้องต้นเท่านั้น** ไม่สามารถใช้วินิจฉัยภาวะ Heatstroke ทางการแพทย์ได้ หากพบอาการสับสน เวียนศีรษะรุนแรง ชัก หรือหมดสติ ต้องหยุดกิจกรรมทันทีและติดต่อหน่วยกู้ชีพฉุกเฉิน (`1669`)

---

## Key Features

- **Multi-Sensor Wearable (ESP32 DevKit V1):**
  - **MAX30102:** ตรวจวัด PPG เพื่อคำนวณ Heart Rate และประมาณค่า SpO2 พร้อมตรวจสอบการสัมผัสผิวหนังและคุณภาพสัญญาณ (SQI)
  - **BME280:** วัดอุณหภูมิและความชื้นสัมพัทธ์รอบตัวเพื่อคำนวณ **Heat Index (NWS / Rothfusz)** *(แยกออกจาก WBGT ที่วัดจริงอย่างชัดเจน)*
  - **MPU6050 (IMU):** ตรวจจับความเร่ง 3 แกนเพื่อคัดกรอง Motion Artifact, นับก้าว และตรวจจับการล้ม (**Fall Detection**)
  - **Safety Hardware:** ปุ่ม **SOS** (`GPIO 33`), ไฟ **RGB LED**, **Active Buzzer** (ผ่าน Transistor Driver), **OLED 0.96"**, วงจรชาร์จ/ป้องกัน **TP4056 + DW01A** พร้อม **Power-Path Load Sharing** และ **Offline Auto-Sync** บน LittleFS
- **Age-Adaptive & Clinical Risk Engine (`ai_engine/`):**
  - ใช้สูตร **Tanaka (2001): `208 - 0.7 × Age`** และเกณฑ์ป้องกันตามช่วงวัย (Standard Adult, Middle-Aged 40–59, Youth <18, Senior 60+ / Heat-Sensitive)
  - รองรับ **Beta-Blocker Mode** และ **Smart Hydration Reminder** (เตือนจิบน้ำทุก 15 นาทีเมื่อ Heat Index ≥ 30°C)
  - เตรียมพร้อม **ML Pipeline (`ml_pipeline.py`)** สำหรับ Random Forest / XGBoost ด้วย `GroupKFold` ป้องกัน Data Leakage
- **Real-Time Backend & Soft-Bento Dashboard (`backend/` & `frontend/`):**
  - **FastAPI + SQLite + WebSocket (`/ws/live`)** พร้อม **JWT Auth** และ **Device API Key (`X-Device-Id`, `X-Device-Key`)**
  - รองรับการแจ้งเตือนฉุกเฉินผ่าน **Telegram / LINE Messaging API Webhook** และ **Web Bluetooth (BLE) Companion**
  - UI สไตล์ **Soft-Bento HealthTech** รองรับ Light/Dark Mode, ภาษา **ไทย/EN**, โหมดผู้สูงอายุ, เสียงเตือนบนเบราว์เซอร์, ปุ่มรับทราบเหตุ (Acknowledge) และแสดงผลแยก **`DEMO DATA`** ออกจาก **`REAL SENSOR DATA`** ชัดเจน (รองรับ Desktop, iPad Mini และมือถือ)

---

## Repository Structure

```text
SPIDER-SENSE/
├── ai_engine/          # Rule-based Heat-Stress Engine, Data Processor & Phase 4 ML Pipeline
├── backend/            # FastAPI REST API, WebSocket Server, Auth & SQLite ORM
├── frontend/           # React + TypeScript + Tailwind CSS Soft-Bento Dashboard
├── firmware/           # ESP32 PlatformIO C++ Firmware + Unit Test Sketches
├── cad/                # Parametric 3D Printable Enclosure (OpenSCAD)
├── database/           # SQLite/PostgreSQL Schema Reference
├── docs/               # System Blueprint, Hardware Engineering, AI Plan & User Manual
├── tests/              # Backend Integration, Auth & WebSocket Tests (pytest)
└── tools/              # ESP32 Live Telemetry Simulator (DEMO DATA)
```

---

## Quick Start

### 1. Run Backend (FastAPI)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
- API Docs (Swagger): `http://127.0.0.1:8000/docs`
- Default Prototype Login: `admin` / `admin1234`

### 2. Run Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
- Dashboard URL: `http://127.0.0.1:5173/`

### 3. Run Live Telemetry Simulator (Optional Demo)
```powershell
python tools/esp32_live_simulator.py
```

### 4. Run Automated Tests
```powershell
# AI Engine Unit Tests
python -m unittest discover -s ai_engine/tests -v

# Backend Integration, Auth & WebSocket Tests
python -m pytest tests/test_backend_integration.py -v
```

---

## Documentation Index

- [01_SYSTEM_BLUEPRINT.md](docs/01_SYSTEM_BLUEPRINT.md) — สถาปัตยกรรมระบบและ Product Design
- [02_HARDWARE_ENGINEERING.md](docs/02_HARDWARE_ENGINEERING.md) — วงจรไฟฟ้า, GPIO Mapping, Power Management & BOM
- [04_AI_HEAT_STRESS_ENGINE.md](docs/04_AI_HEAT_STRESS_ENGINE.md) — ระบบประเมินความเสี่ยงและแผน Machine Learning
- [05_DASHBOARD_AND_INTEGRATION.md](docs/05_DASHBOARD_AND_INTEGRATION.md) — API, WebSocket และวิธีเชื่อมต่อ ESP32
- [06_V2_COMMERCIAL_UPGRADE.md](docs/06_V2_COMMERCIAL_UPGRADE.md) — แผน V2 Custom PCB (ESP32-C3/nRF52840) และพื้นที่เก็บข้อมูลจริงในชลบุรี
- [07_USER_MANUAL_AND_DEMO_SCRIPT.md](docs/07_USER_MANUAL_AND_DEMO_SCRIPT.md) — คู่มือการใช้งานและสคริปต์สาธิต 5 นาที
