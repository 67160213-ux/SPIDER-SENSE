# ATHLETE SPIDER SENSE — V2 COMMERCIAL UPGRADE PLAN & IMPLEMENTATION

> **Document ID:** `ASS-V2-006`  
> **Scope:** ยกระดับจาก V1 Prototype (ESP32 DevKit V1) สู่ **V2 Commercial Wearable** ครบทั้ง 3 แกนหลัก

---

## 1. UPGRADE 1: IMU SENSOR (MPU6050 / BMI270) — พัฒนาโค้ดแล้ว
เพิ่มเซ็นเซอร์ตรวจจับความเคลื่อนไหว 3 แกนบน I2C Bus เดียวกัน (`ADDR_MPU6050 = 0x68` — ไม่ชนกับ `0x3C`, `0x57`, `0x76`):

- **Firmware Implementation:**
  - [imu_manager.h](../firmware/include/imu_manager.h) & [imu_manager.cpp](../firmware/src/imu_manager.cpp): อ่านความเร่ง 3 แกนที่ 50 Hz (`±8g`), คำนวณ Dynamic Acceleration (`dynAccelG`), นับก้าว (`stepCount`), และตรวจจับการล้ม 2 จังหวะ (**Free-fall `< 0.45g` → Impact `> 2.60g` ภายใน 600 ms**)
  - **PPG Motion Gating** ใน [max30102_manager.cpp](../firmware/src/max30102_manager.cpp): เมื่อ `dynAccelG >= 0.65g` ระบบจะ Flag Motion Artifact เพื่อป้องกันการคำนวณ HR/SpO2 ผิดพลาดขณะสปรินต์หรือกระโดด
- **AI Engine & Telemetry Upgrade:**
  - [communication_manager.cpp](../firmware/src/communication_manager.cpp) ส่ง `motion_g`, `steps`, และ `fall_detected` เข้า Backend
  - [risk_engine.py](../ai_engine/risk_engine.py) เพิ่ม `fall_detected` เป็น **Emergency Override** แจ้งเตือนฉุกเฉินทันที
- **Commercial V2 Note:** ในรุ่นผลิตจริงบน Custom PCB แนะนำเปลี่ยนจาก `MPU6050` เป็น **Bosch BMI270** (กินไฟต่ำกว่ามาก ~685 µA เทียบกับ ~3.8 mA และมี Step Counter / Wrist-Arm Gesture ในฮาร์ดแวร์)

---

## 2. UPGRADE 2: CUSTOM PCB ARCHITECTURE (ESP32-C3 / nRF52840)

### เปรียบเทียบ V1 Prototype vs V2 Commercial Custom PCB

| หัวข้อ | V1 Prototype (ปัจจุบัน) | V2 Commercial Custom PCB |
| :--- | :--- | :--- |
| **MCU / SoC** | ESP32 DevKit V1 (โมดูลใหญ่ + USB-UART) | **ESP32-C3-MINI-1** (Wi-Fi + BLE 5.0) หรือ **nRF52840** (BLE 5.0 Ultra-low power) |
| **Power Architecture** | TP4056 + MT3608 (5V) + AMS1117 (3.3V) — Eff **~58%** | **MCP73871 (Power-Path Charger)** + **TPS63020 (Buck-Boost 3.3V)** — Eff **~90–94%** |
| **ขนาดและน้ำหนัก** | ~65 × 42 × 18 mm (~85 g) | **~42 × 30 × 10.5 mm (< 35 g)** (บางลงเกือบครึ่ง) |
| **Charging Port** | USB-C + จุกซิลิโคน | **Pogo-Pin Magnetic Charger 4-Pin** (กันน้ำ IP67–IP68 ได้สนิท) |
| **Thermal Isolation** | แยกโซนบน Breadboard/Perfboard | **PCB Thermal Cutout Slot (U-Slot)** รอบ `BME280` ลด Self-Heating จาก MCU/PMIC |
| **Battery Life (BLE Mode)** | ~5.4 ชม. (1000 mAh) | **~12–16 ชม.** (600–800 mAh เมื่อใช้ Buck-Boost 3.3V + BLE 5.0) |

### V2 Custom PCB Block Diagram
```
[Magnetic Pogo-Pin 5V] ---> [MCP73871 Power-Path Charger] <---> [Li-Po 3.7V 700mAh]
                                     |
                                     v (3.0V - 4.2V)
                            [TPS63020 Buck-Boost] ---> Regulated 3.3V Rail (Eff ~92%)
                                     |
          +--------------------------+--------------------------+
          |                          |                          |
   [ESP32-C3 / nRF52840]      [I2C 3.3V Bus]            [OLED + RGB + Piezo]
   (1.8V Reg for MAX30102)    - MAX30102 (0x57)
                              - BME280 (0x76, Thermal U-Slot)
                              - BMI270 IMU (0x68)
```

---

## 3. UPGRADE 3: CHONBURI FIELD DATA COLLECTION & ML PIPELINE (PHASE 4)

- **ML Pipeline Implementation:** พัฒนาแล้วที่ [ml_pipeline.py](../ai_engine/ml_pipeline.py)
  - กรองข้อมูล `sensor_quality < 60` ออกก่อนฝึก
  - ใช้ **`GroupKFold` แยกตาม `athlete_id`** เพื่อป้องกัน Data Leakage
  - เปรียบเทียบ **Logistic Regression**, **Random Forest** และ **XGBoost** โดยเน้นลด **False Negative Rate (FNR)** ของคลาส `HIGH_RISK`
  - **ห้ามสร้างข้อมูล Ground-Truth หรือ Accuracy เทียม** — ต้องใช้ข้อมูลภาคสนามจริงเท่านั้น

### พื้นที่เก็บข้อมูลภาคสนามจริง 10 แห่งในจังหวัดชลบุรี (Verified Locations)

| ลำดับ | ชื่อสถานที่ / สโมสร | ที่ตั้ง (จ.ชลบุรี) | ประเภทสถานที่ | กลุ่มนักกีฬาเป้าหมาย |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **ชลบุรี ไดกิ้น สเตเดียม & สวนหลวง ร.9** | ซ.นารถมนตเสวี 18 ถ.พระยาสัจจา ต.เสม็ด อ.เมือง | สนามกีฬา & สวนสาธารณะ | นักฟุตบอลอาชีพ/เยาวชน, นักวิ่ง |
| 2 | **โรงเรียนกีฬาจังหวัดชลบุรี** | 222 หมู่ 1 ถ.บางนา-ตราด ต.หนองไม้แดง อ.เมือง | โรงเรียนกีฬา | นักเรียนนักกีฬาหลายประเภท |
| 3 | **ม.การกีฬาแห่งชาติ วิทยาเขตชลบุรี** | ต.หนองไม้แดง อ.เมืองชลบุรี | มหาวิทยาลัยกีฬา | นักกรีฑา, ฟุตบอล, กีฬาในร่ม/กลางแจ้ง |
| 4 | **สนามกีฬากลาง ม.บูรพา (เชาว์ มณีวงษ์)** | 169 ถ.ลงหาดบางแสน ต.แสนสุข อ.เมือง | สนามกีฬามหาวิทยาลัย | นิสิตนักกีฬา, นักวิ่งลู่มาตรฐาน |
| 5 | **สวนนันทนาการ ม.บูรพา** | 169 ถ.ลงหาดบางแสน ต.แสนสุข อ.เมือง | สวนวิ่ง (รอบละ 1.35 กม.) | นักวิ่งทั่วไปและชมรมวิ่งบางแสน |
| 6 | **สวนสาธารณะหาดบางแสนล่าง (หาดวอนนภา)** | ถ.บางแสนสาย 1 ต.แสนสุข อ.เมือง | พื้นที่ออกกำลังกายริมทะเล | นักวิ่งมาราธอน/ไตรกีฬาช่วงเช้า-เย็น |
| 7 | **สวนสาธารณะเกาะลอยศรีราชา** | ต.ศรีราชา อ.ศรีราชา | สวนสาธารณะริมทะเล | นักวิ่งโซนศรีราชา |
| 8 | **Fitness First (เซ็นทรัล ชลบุรี)** | ถ.สุขุมวิท ต.เสม็ด อ.เมือง | ฟิตเนสครบวงจร | ผู้ฝึกซ้อมคาร์ดิโอ/เวทเทรนนิ่ง |
| 9 | **The 9th Fitness อมตะ** | ย่านอมตะนคร ต.คลองตำหรุ อ.เมือง | ฟิตเนส & มวยไทย | พนักงานนิคมฯ ที่ออกกำลังกายหนัก |
| 10 | **Muscle Factory Pattaya** | ย่านเขาพระตำหนัก เมืองพัทยา อ.บางละมุง | ฟิตเนสเฉพาะทาง | นักกีฬาเพาะกายและฟิตเนสโซนพัทยา |

> **จริยธรรมการเก็บข้อมูลภาคสนาม (Ethical Field Protocol):** เก็บข้อมูลระหว่างการฝึกซ้อมตามปกติของนักกีฬาเท่านั้น **ห้ามจงใจทำให้เกิดภาวะร้อนเกินหรือ Heatstroke** โดยใช้เครื่องวัด WBGT มาตรฐานภาคสนาม + แบบประเมิน RPE และบันทึกการหยุดพักจริงจากผู้ฝึกสอนเป็น Ground Truth
