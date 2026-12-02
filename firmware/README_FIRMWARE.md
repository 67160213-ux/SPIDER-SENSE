# ATHLETE SPIDER SENSE — ESP32 FIRMWARE GUIDE (PROMPT 03)

> **Target MCU:** ESP32 DevKit V1 (30-pin)  
> **Framework:** PlatformIO / Arduino Framework (C++)  
> **GPIO Mapping:** สอดคล้องกับ [02_HARDWARE_ENGINEERING.md](../docs/02_HARDWARE_ENGINEERING.md) 100%

---

## 1. โครงสร้างโฟลเดอร์ (Folder Structure)

```text
d:\sensor\firmware\
├── platformio.ini                  # ค่าคอนฟิก PlatformIO และ Libraries
├── README_FIRMWARE.md              # คู่มือติดตั้ง คอมไพล์ อัปโหลด และทดสอบ
├── include/
│   ├── config.h                    # Pinout, Thresholds, Wi-Fi/BLE, Timing
│   ├── types.h                     # Structs & Enums (Telemetry, RiskLevel)
│   ├── sensor_manager.h
│   ├── max30102_manager.h
│   ├── bme280_manager.h
│   ├── risk_engine.h
│   ├── display_manager.h
│   ├── alert_manager.h
│   ├── data_logger.h
│   ├── communication_manager.h
│   └── battery_manager.h
├── src/
│   ├── main.cpp                    # Entry point + Watchdog + Main Loop
│   ├── sensor_manager.cpp          # จัดการ I2C Bus Recovery และสถานะเซ็นเซอร์
│   ├── max30102_manager.cpp        # อ่าน PPG, กรอง Motion Artifact, คำนวณ HR/SpO2
│   ├── bme280_manager.cpp          # อ่าน Temp/RH (Forced Mode + Smoothing Filter)
│   ├── risk_engine.cpp             # คำนวณ Heat Index (NWS) + ประเมินความเสี่ยง 3 ระดับ
│   ├── display_manager.cpp         # แสดงผล OLED 0.96" + หน้าจอ Sensor Error
│   ├── alert_manager.cpp           # ควบคุม RGB LED (PWM) และ Active Buzzer แบบ Non-blocking
│   ├── data_logger.cpp             # บันทึก CSV ลง Serial และ LittleFS (Flash)
│   ├── communication_manager.cpp   # ส่ง JSON ผ่าน BLE Notify และ Wi-Fi HTTP POST
│   └── battery_manager.cpp         # อ่านแรงดันแบตผ่าน ADC1 (GPIO 34)
└── test_sketches/                  # โค้ดทดสอบแยกโมดูลก่อนรวมระบบ
    ├── 01_i2c_scanner.cpp
    ├── 02_max30102_test.cpp
    ├── 03_bme280_test.cpp
    └── 04_oled_rgb_buzzer_test.cpp
```

---

## 2. การติดตั้ง Libraries (Library Installation)

### วิธีที่ 1: PlatformIO (แนะนำ — อัตโนมัติ)
PlatformIO จะดาวน์โหลด Libraries ทั้งหมดจาก `platformio.ini` ให้อัตโนมัติเมื่อกด Build:
- `sparkfun/SparkFun MAX3010x Pulse and Proximity Sensor Library`
- `adafruit/Adafruit BME280 Library`
- `adafruit/Adafruit Unified Sensor`
- `adafruit/Adafruit SSD1306`
- `adafruit/Adafruit GFX Library`
- `bblanchon/ArduinoJson`

### วิธีที่ 2: Arduino IDE 2.x
1. ติดตั้ง Board Manager: `esp32 by Espressif Systems`
2. เปิด **Library Manager** (`Ctrl+Shift+I`) แล้วค้นหาและติดตั้งทั้ง 6 ไลบรารีด้านบน

---

## 3. การตั้งค่าก่อนใช้งาน (Configuration)
แก้ไขไฟล์ [config.h](include/config.h) ตามข้อมูลจริงของคุณ:
- `ATHLETE_AGE_YEARS` และ `ATHLETE_RESTING_HR`
- `WIFI_SSID`, `WIFI_PASSWORD` และ `DASHBOARD_API_URL` (ชี้ไปยัง IP ของเครื่องที่รัน Dashboard Backend)

---

## 4. ขั้นตอนการ Compile & Upload (PlatformIO)

```powershell
# 1. เข้าไปที่โฟลเดอร์ firmware
cd d:\sensor\firmware

# 2. คอมไพล์โปรเจกต์
pio run

# 3. อัปโหลดลงบอร์ด ESP32 (เสียบสาย USB และเลือก COM Port)
pio run --target upload

# 4. เปิด Serial Monitor (115200 bps)
pio device monitor -b 115200
```
*(หมายเหตุ: หาก ESP32 ค้างอยู่ที่ `Connecting........` ให้กดปุ่ม **BOOT** บนบอร์ดค้างไว้ขณะอัปโหลด แล้วปล่อยเมื่อเริ่มเขียนข้อมูล)*

---

## 5. Unit Testing & Integration Testing (ลำดับการทดสอบ)

### ขั้นที่ 1: ทดสอบแยกโมดูล (Unit Testing ด้วย `test_sketches/`)
1. นำโค้ดจาก `test_sketches/01_i2c_scanner.cpp` ไปรันแทน `main.cpp` ชั่วคราว → ต้องพบ `0x3C`, `0x57`, `0x76` ครบ 3 ตัว
2. ทดสอบ `02_max30102_test.cpp` → ตรวจสอบว่าเมื่อแตะผิวหนัง ค่า `IR` เกิน `35000` และ `Contact=YES`
3. ทดสอบ `03_bme280_test.cpp` → ตรวจสอบค่า `Temp` และ `Humidity` สมเหตุสมผล ไม่เป็น `NaN`
4. ทดสอบ `04_oled_rgb_buzzer_test.cpp` → ตรวจจอ OLED, สี RGB 3 สี, เสียง Buzzer และค่า `Vbat` จาก `GPIO 34`

### ขั้นที่ 2: ทดสอบรวมระบบ (Integration Testing ด้วย Full Firmware)
1. **Normal Operation:** สวมใส่ที่ต้นแขน → จอ OLED แสดง `HR`, `SpO2`, `TEMP`, `HUMIDITY`, `RISK: NORMAL`, LED สีเขียว, Buzzer เงียบ
2. **Error Handling Test:**
   - ถอดสาย MAX30102 ออก 1 เส้น → ระบบต้องไม่ค้าง และเปลี่ยนเป็นหน้าจอ `SENSOR / SIGNAL` พร้อมไฟสีม่วงกระพริบ (ห้ามแสดง `NORMAL`)
   - เสียบสายกลับ → ระบบกู้คืนตัวเองภายใน 5 วินาที
3. **CSV & Telemetry Test:** ตรวจสอบ Serial Monitor ต้องเห็นบรรทัด `[CSV] timestamp,athlete_id,heart_rate,spo2,temperature,humidity,risk_level,sensor_status,battery_level` และสามารถสแกนเจอ BLE ชื่อ `ATHLETE_SPIDER_SENSE` ได้

---

## 6. คู่มือ Debug ปัญหาที่พบบ่อย (Debugging Guide)

| อาการที่พบ | สาเหตุที่เป็นไปได้ | วิธีแก้ไข |
| :--- | :--- | :--- |
| **I2C Scanner ไม่เจอ `0x57` (MAX30102)** | บอร์ด MAX30102 ต่อ Pull-up ไว้ที่ 1.8V หรือหลวม | วัดแรงดัน SDA/SCL (ต้องได้ 3.3V), แก้ Pull-up ตามคู่มือ Hardware |
| **HR/SpO2 แสดง `---` ตลอด** | สายรัดหลวม/ขยับแรงเกินไป หรือแสงแดดรั่วเข้า | ปรับสายรัดให้กระชับพอดี และติด Silicone Gasket กันแสง |
| **Brownout detector was triggered** | ไฟเลี้ยงไม่พอขณะเปิด Wi-Fi TX | ตรวจแรงดัน `VIN` (ต้องได้ 5.0V นิ่ง) และใส่ Capacitor 100µF คร่อม `VIN-GND` |
| **ค่า Battery % ค้างที่ 0% หรือ 100%** | ต่อ Voltage Divider ผิดขา หรือใช้ ADC2 | ตรวจสอบ `GPIO 34 (ADC1)` และตัวต้านทาน `100kΩ + 100kΩ` |
