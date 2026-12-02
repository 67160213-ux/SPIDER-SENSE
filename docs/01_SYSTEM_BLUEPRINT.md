# ATHLETE SPIDER SENSE — SYSTEM BLUEPRINT (PROMPT 01)
## AI-Powered Wearable Heat-Stress Monitoring System (Smart Armband)

> **Document ID:** `ASS-BP-001`  
> **Status:** Phase 1 — System Architecture & Product Blueprint (Reference Document for Phase 2–8)  
> **Scope Constraint:** เอกสารนี้ออกแบบสถาปัตยกรรมระบบทั้งหมดอย่างละเอียด **ยังไม่มีการเขียน Firmware/Software Code ในขั้นตอนนี้**  
> **Reference Standards:** National Weather Service (NWS / NOAA) Heat Index, American College of Sports Medicine (ACSM) Exertional Heat Illness Guidelines, Bosch Sensortec BME280 Datasheet, Analog Devices/Maxim MAX30102 Datasheet

---

## PART A: SYSTEM DESIGN & REQUIREMENTS (หัวข้อ 1–18)

### 1. Project Overview (ภาพรวมโครงการ)
**ATHLETE SPIDER SENSE** คืออุปกรณ์สวมใส่อัจฉริยะรูปแบบปลอกรัดต้นแขน (**Smart Armband**) สำหรับตรวจวัดและเฝ้าระวังความเสี่ยงจากความร้อน (**Heat-Stress Monitoring**) ในนักกีฬาและผู้ที่ออกกำลังกายกลางแจ้งแบบเรียลไทม์ (**Real-time**) ระบบทำงานด้วยการผสานข้อมูลทางสรีรวิทยา (**Physiological Signals**: Heart Rate และ Estimated SpO2 จาก MAX30102) ร่วมกับข้อมูลสภาพแวดล้อม (**Microclimate Data**: Ambient Temperature และ Relative Humidity จาก BME280) เพื่อประมวลผลบนไมโครคอนโทรลเลอร์ **ESP32 DevKit V1** แจ้งเตือนนักกีฬาผ่านหน้าจอ **OLED**, **RGB LED** และ **Active Buzzer** พร้อมส่งข้อมูลไปยัง **Dashboard** และฐานข้อมูลสำหรับผู้ฝึกสอน (**Coach**) รวมถึงรองรับการต่อยอดด้วย **AI/ML** ในอนาคต

### 2. Problem Statement (ปัญหาที่ต้องการแก้ไข)
1. **อันตรายจากการเจ็บป่วยจากความร้อน (Exertional Heat Illness: EHI):** การฝึกซ้อมและแข่งขันในสภาพอากาศร้อนชื้นก่อให้เกิดความเสี่ยงต่อภาวะขาดน้ำ (**Dehydration**), ตะคริวจากความร้อน (**Heat Cramps**), เพลียแดด (**Heat Exhaustion**) และโรคลมแดด (**Exertional Heat Stroke**)
2. **การขาดข้อมูล Microclimate + Physiological ควบคู่กัน:** การดูพยากรณ์อากาศทั่วไปไม่สามารถสะท้อนความร้อนจริงบริเวณสนามฝึกซ้อมร่วมกับการตอบสนองของหัวใจนักกีฬาแต่ละราย
3. **ข้อจำกัดด้านราคาและการเข้าถึง:** อุปกรณ์กีฬาเชิงพาณิชย์ระดับสูงมีราคาแพง และไม่ได้ออกแบบมาเพื่อคำนวณ Heat Stress พร้อมระบบแจ้งเตือนเฉพาะทางสำหรับสโมสร/โรงเรียนกีฬา

> **ข้อจำกัดทางการแพทย์ (Medical Disclaimer):** ระบบนี้ใช้เพื่อ **การเฝ้าระวังและแจ้งเตือนเบื้องต้น (Early Warning)** เท่านั้น **ไม่สามารถวินิจฉัยภาวะ Heatstroke ทางการแพทย์ได้** หากพบอาการผิดปกติรุนแรง (เช่น สับสน เวียนศีรษะรุนแรง หมดสติ) ต้องหยุดกิจกรรมทันทีและติดต่อหน่วยกู้ชีพฉุกเฉิน

### 3. Project Objectives (วัตถุประสงค์โครงการ)
1. ออกแบบ Smart Armband ต้นแบบเชิงพาณิชย์ (**Commercial Prototype**) ที่สวมใส่บริเวณต้นแขนได้อย่างกระชับ น้ำหนักเบา และไม่รบกวนการเคลื่อนไหวในกีฬาหลากหลายประเภท
2. บูรณาการเซ็นเซอร์ **MAX30102** และ **BME280** เข้ากับ **ESP32** โดยคำนึงถึงข้อจำกัดทางไฟฟ้า (3.3V/1.8V Logic, I2C Bus, ADC1) และข้อจำกัดทางกายภาพ (Motion Artifact, Self-Heating, Sweat/Condensation)
3. พัฒนา **Heat-Stress Assessment Engine** ที่แยก **Heat Index (HI)** ออกจาก **WBGT** อย่างชัดเจน และแบ่งความเสี่ยงเป็น 3 ระดับ (`NORMAL`, `WARNING`, `HIGH RISK`)
4. สร้างระบบ **Telemetry, Dashboard และ Database** สำหรับแสดงผลเรียลไทม์และบันทึกข้อมูลย้อนหลังเพื่อรองรับการพัฒนาโมเดล **AI/ML**

### 4. Product Requirements (ข้อกำหนดผลิตภัณฑ์)
- **Form Factor:** ปลอกรัดต้นแขน (**Upper-Arm Smart Armband**) ปรับขนาดรอบแขนได้ 22–40 cm
- **Weight & Size:** น้ำหนักรวม < 85 กรัม, ขนาดตัวเรือนต้นแบบ ~65 × 42 × 18 mm
- **Supported Sports:** Running, Marathon, Football, Badminton, Basketball, Tennis, Outdoor Sports
- **Durability:** ทนเหงื่อและละอองน้ำ (เป้าหมาย IP64–IP65), สายรัดซักทำความสะอาดได้
- **Battery Autonomy:** ใช้งานต่อเนื่องได้ ≥ 6–8 ชั่วโมงต่อการชาร์จ 1 ครั้ง (สำหรับ 1 เซสชันฝึกซ้อม/แข่งขัน)

### 5. Functional Requirements (ข้อกำหนดด้านฟังก์ชันการทำงาน)
- **FR-01:** ตรวจวัดสัญญาณ PPG จาก MAX30102 เพื่อคำนวณ Heart Rate (BPM) และประมาณค่า SpO2 (%)
- **FR-02:** ตรวจวัด Ambient Temperature (°C) และ Relative Humidity (%) จาก BME280
- **FR-03:** ตรวจสอบคุณภาพสัญญาณ (**Signal Quality Index: SQI**) และสถานะการสัมผัสผิวหนัง (**Skin Contact Detection**)
- **FR-04:** คำนวณ **Heat Index (HI)** และวิเคราะห์ร่วมกับ **HR / %HRmax / HR Drift** เพื่อประเมินความเสี่ยง 3 ระดับ
- **FR-05:** แสดงผลค่า HR, SpO2, Temp, RH, Heat Index, Risk Level และ Battery % บนจอ **OLED 0.96"**
- **FR-06:** แจ้งเตือนด้วย **RGB LED** (เขียว/เหลือง/แดง) และ **Active Buzzer** ตามระดับความเสี่ยง
- **FR-07:** ส่งข้อมูล Telemetry แบบไร้สายผ่าน **Wi-Fi / BLE** ไปยัง Dashboard และบันทึกลง Database (SQLite/CSV/JSON)

### 6. Non-Functional Requirements (ข้อกำหนดเชิงคุณภาพ)
- **NFR-01 (Reliability):** ระบบต้องไม่ค้าง (Watchdog Timer enabled) และสามารถกู้คืนการเชื่อมต่อ Wi-Fi/BLE ได้อัตโนมัติ
- **NFR-02 (Safety):** ปลอดภัยทางไฟฟ้า (ไม่มีไฟรั่ว, มีวงจรป้องกัน Li-Po Overcharge/Over-discharge/Short-circuit) และไม่มีขอบคมบาดผิว
- **NFR-03 (Latency):** การอัปเดตสถานะแจ้งเตือนบนตัวอุปกรณ์ (Local Alert Latency) ≤ 2 วินาทีหลังประเมินความเสี่ยง
- **NFR-04 (Usability):** หน้าจอ OLED อ่านง่ายกลางแจ้ง, Dashboard แสดงสถานะนักกีฬาหลายคนได้ชัดเจนในหน้าเดียว

---

### 7. System Architecture (สถาปัตยกรรมระบบ End-to-End)

```mermaid
flowchart LR
    subgraph S1["1. Sensing Layer"]
        MAX["MAX30102\n(PPG: HR/SpO2)"]
        BME["BME280\n(Temp/RH)"]
        BAT["Battery Divider\n(ADC1)"]
    end

    subgraph S2["2. Edge Processing (ESP32 DevKit V1)"]
        ACQ["Data Acquisition\n& SQI Check"]
        DSP["Signal Filtering\n(Moving Avg / Bandpass)"]
        ENG["Risk Assessment Engine\n(Heat Index + HR Strain)"]
    end

    subgraph S3["3. Local Alert Layer"]
        OLED["OLED 0.96\" (I2C)"]
        LED["RGB LED (PWM)"]
        BUZ["Active Buzzer (NPN Driver)"]
    end

    subgraph S4["4. Backend & Storage"]
        API["Ingestion API\n(Wi-Fi HTTP/WS or BLE)"]
        DB["Database\n(SQLite / JSON / CSV)"]
    end

    subgraph S5["5. Presentation & Future AI"]
        DASH["Coach & Athlete\nDashboard"]
        AI["Future AI/ML Pipeline\n(RF / XGBoost)"]
    end

    MAX -->|"I2C (0x57)"| ACQ
    BME -->|"I2C (0x76/0x77)"| ACQ
    BAT -->|"Analog (GPIO 34)"| ACQ
    ACQ --> DSP --> ENG
    ENG -->|"I2C (0x3C)"| OLED
    ENG --> LED
    ENG --> BUZ
    ENG -->|"JSON Payload"| API
    API --> DB
    DB --> DASH
    DB -.->|"Historical Dataset"| AI
```

**หน้าที่และการเชื่อมต่อแต่ละส่วน:**
1. **Sensor → ESP32:** MAX30102 และ BME280 เชื่อมต่อผ่าน **I2C Bus (GPIO 21 = SDA, GPIO 22 = SCL)** ที่แรงดัน Logic **3.3V** ส่วนแรงดันแบตเตอรี่ผ่าน Voltage Divider เข้า **ADC1 (GPIO 34)**
2. **ESP32 → Data Processing:** กรองสัญญาณรบกวน (Motion Artifact / Baseline Wander) ตรวจสอบการสัมผัสผิวหนัง และปรับเทียบเวลา (Timestamp)
3. **Data Processing → Risk Assessment:** คำนวณ Heat Index (NWS) และวิเคราะห์ภาระหัวใจเทียบกับ Resting HR / %HRmax
4. **Risk Assessment → Alert System:** สั่งงาน OLED (I2C), RGB LED (PWM 3 ช่อง) และ Active Buzzer (ผ่าน Transistor 2N2222)
5. **ESP32 → Dashboard → Database:** ส่งข้อมูล JSON ผ่าน Wi-Fi (HTTP/WebSocket) หรือ BLE ไปยัง Backend API เพื่อบันทึกลง SQLite/CSV/JSON และแสดงผลบน Web Dashboard

---

### 8. Hardware Architecture & Sensor Limitations (สถาปัตยกรรมฮาร์ดแวร์และข้อจำกัด)

#### การตรวจสอบข้อจำกัดของเซ็นเซอร์หลัก (Datasheet-Verified Limitations)
1. **MAX30102 (Optical PPG Sensor):**
   - **ระดับแรงดันไฟฟ้า (1.8V Core vs 3.3V I2C):** ชิป MAX30102 ใช้ไฟเลี้ยง Core **1.7V–2.0V (typ 1.8V)** และไฟเลี้ยง LED **3.1V–5.0V** ขา I2C อ้างอิงกับ 1.8V ดังนั้น **ต้องตรวจสอบบอร์ด Breakout ก่อนต่อวงจรจริง** ว่ามี Level Shifter/Pull-up เป็น 3.3V หรือไม่ (บอร์ดราคาประหยัดบางรุ่นต่อ Pull-up ไว้ที่ 1.8V ซึ่งอาจทำให้ I2C Bus ร่วมกับ BME280/OLED ทำงานผิดพลาด)
   - **Motion Artifacts:** ไม่มีระบบตัดสัญญาณรบกวนจากการเคลื่อนไหวในตัวฮาร์ดแวร์ การวิ่งหรือแกว่งแขนจะทำให้เกิด Baseline Wander และ Pulse Spikes ต้องใช้ Digital Filtering (DSP) และสายรัดที่กระชับช่วยลดการขยับ
   - **Ambient Light Saturation:** มีวงจร Ambient Light Cancellation (ALC) ในตัว แต่แสงแดดจัดโดยตรงยังสามารถทำให้เกิด `ALC Overflow` และ ADC อิ่มตัวได้ จึงต้องมี **Light-Blocking Silicone Gasket** รอบหน้าต่างเซ็นเซอร์
   - **Skin Contact Pressure:** ต้องสัมผัสผิวด้วยแรงกดที่พอดี (หลวมเกินไป = แสงรั่ว; แน่นเกินไป = กดทับเส้นเลือดฝอยจนสัญญาณ AC หาย)

2. **BME280 (Environmental Sensor):**
   - **Self-Heating & Thermal Coupling:** แม้ใช้กระแสต่ำมาก (~3.6 µA ที่ 1 Hz) แต่หากวางใกล้ ESP32, AMS1117 Regulator หรือหน้าจอ OLED ความร้อนสะสมในตัวเรือนจะทำให้อุณหภูมิที่อ่านได้สูงเกินจริง และค่า %RH ต่ำกว่าจริง ต้องใช้ **Forced Mode** (อ่านแบบเป็นรอบแล้วเข้า Sleep) และแยกโซนความร้อนบน PCB พร้อมช่องระบายอากาศ
   - **Response Time & Airflow:** ค่า Time Constant ของความชื้น ($\tau_{63\%}$) อยู่ที่ ~1 วินาทีในอากาศเคลื่อนที่ การปิดด้วยแผ่นกันน้ำ (ePTFE Membrane) จะหน่วงเวลาตอบสนองเพิ่มขึ้นเล็กน้อย
   - **Accuracy & Condensation:** ความแม่นยำความชื้นอยู่ที่ $\pm 3\%\text{ RH}$ (Hysteresis $\pm 1\%\text{ RH}$) และ **ไม่สามารถวัดค่าได้ถูกต้องเมื่อมีหยดน้ำ/เหงื่อควบแน่นบนผิวเซ็นเซอร์** (จะค้างใกล้ 100% RH จนกว่าจะแห้ง) จึงต้องติดตั้งหันออกด้านข้าง/ด้านล่างหลังแผ่นกันน้ำแบบระบายอากาศ

#### ตารางอุปกรณ์หลักและการตรวจสอบความเข้ากันได้ (Component Compatibility Table)

| ลำดับ | อุปกรณ์ | หน้าที่หลัก | แรงดันใช้งาน / Logic | Interface / Pin | ประเด็นความเข้ากันได้ (Compatibility Check) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | **ESP32 DevKit V1** | ประมวลผลหลัก + Wi-Fi/BLE | `VIN`: 5V (Regulated) / Logic: **3.3V** | GPIO / I2C / ADC1 / PWM | **GPIO ไม่ทน 5V**, ขา `VIN` ต้องได้ ≥4.5V (ห้ามต่อ Li-Po 3.7V ตรง) |
| 2 | **MAX30102** | วัด PPG (HR / SpO2) | VCC: 3.3V (onboard reg) / I2C: 3.3V* | I2C (`0x57`) | *ต้องตรวจ I2C Pull-up บนโมดูลให้เป็น 3.3V |
| 3 | **BME280** | วัด Temp / RH / Pressure | VCC: 3.3V / Logic: 3.3V | I2C (`0x76` or `0x77`) | Address ไม่ชนกับ MAX30102 และ OLED |
| 4 | **OLED 0.96" (SSD1306)** | แสดงผลข้อมูล Real-time | VCC: 3.3V / Logic: 3.3V | I2C (`0x3C`) | ใช้ I2C Bus เดียวกับเซ็นเซอร์ได้ |
| 5 | **RGB LED (Common Cathode)** | แสดงสถานะสี 3 ระดับ | 3.3V (ผ่าน R 220–330Ω) | 3x GPIO (PWM/LEDC) | ต้องต่อตัวต้านทานจำกัดกระแสทุกขา |
| 6 | **Active Buzzer** | แจ้งเตือนด้วยเสียง | 3.3V / 5V | 1x GPIO → NPN (2N2222) | ห้ามต่อตรงเข้า GPIO ให้ขับผ่าน Transistor |
| 7 | **Li-Po 3.7V (800–1000 mAh)** | แหล่งพลังงานหลัก | 3.0V – 4.2V | ต่อเข้า Protection/Charger | ห้ามต่อตรงเข้าขา `3V3` ของ ESP32 |
| 8 | **TP4056 + DW01A** | ชาร์จและป้องกันแบตเตอรี่ | Input USB 5V / Out 3.0–4.2V | B+/B- / OUT+/OUT- | ป้องกัน Overcharge/Over-discharge/Short |
| 9 | **DC-DC Converter** | แปลงไฟจาก Li-Po ให้ ESP32 | In: 3.0–4.2V → Out: **5.0V** (Boost) | เข้าขา `VIN` ของ ESP32 | รักษาแรงดันให้ AMS1117 ทำงานเสถียรตลอดช่วงแบต |
| 10 | **Smart Armband Strap** | ยึดอุปกรณ์กับต้นแขน | Mechanical | Nylon Elastic + Velcro | กว้าง 38–40 mm ลดแรงกดเฉพาะจุด |

---

### 9. Software Architecture (สถาปัตยกรรมซอฟต์แวร์)

```
+-------------------------------------------------------------------+
| FIRMWARE LAYER (ESP32 - C++ / Arduino Framework on PlatformIO)    |
|  - HAL / Drivers: MAX30102, BME280, SSD1306, ADC Battery, PWM/IO  |
|  - Signal Processing: DC Removal, Bandpass/MA Filter, SQI Check   |
|  - Core Engine: Heat Index (NWS), HR Strain, 3-State Risk Machine |
|  - Comms Manager: Wi-Fi HTTP/WebSocket Client + BLE GATT Server   |
+-------------------------------------------------------------------+
                                 |
                                 v
+-------------------------------------------------------------------+
| BACKEND & STORAGE LAYER (Python FastAPI + SQLite)                 |
|  - Telemetry Ingestion Endpoint (/api/v1/telemetry)               |
|  - Data Validator & Exporter (SQLite -> CSV / JSON)               |
+-------------------------------------------------------------------+
                                 |
                                 v
+-------------------------------------------------------------------+
| APPLICATION & AI LAYER                                            |
|  - Web Dashboard: Live Monitor, Risk Alerts, Athlete History      |
|  - AI Pipeline (Future): Feature Store -> Random Forest / XGBoost |
+-------------------------------------------------------------------+
```

---

### 10. Data Flow Diagram (DFD Level 1)

```mermaid
flowchart TD
    P1["1.0 Sensor Acquisition\n(MAX30102, BME280, ADC)"] -->|"Raw PPG, T, RH, Vbat"| P2["2.0 Signal Filtering & SQI\n(Motion/Contact Check)"]
    P2 -->|"Clean HR, SpO2, T, RH"| P3["3.0 Heat-Stress Engine\n(Heat Index + HR Drift)"]
    D1[("Athlete Profile\n(Age, Resting HR)")] -->|"Thresholds"| P3
    P3 -->|"Risk State\n(NORMAL/WARN/HIGH)"| P4["4.0 Local Alert Controller\n(OLED, RGB, Buzzer)"]
    P3 -->|"JSON Telemetry"| P5["5.0 Telemetry Sync\n(Wi-Fi / BLE)"]
    P5 -->|"Validated Records"| D2[("Time-Series DB\n(SQLite / CSV / JSON)")]
    D2 -->|"Live & Historical Data"| P6["6.0 Coach Dashboard"]
```

---

### 11. System Workflow (ขั้นตอนการทำงานของระบบ)

```mermaid
flowchart TD
    START([Power ON]) --> INIT["Initialize I2C (OLED, MAX30102, BME280)\n& Check Battery Level"]
    INIT --> CHECK_HW{"All Sensors\nOK?"}
    CHECK_HW -- No --> ERR["Show Hardware Error on OLED\n& Blink Red LED"]
    CHECK_HW -- Yes --> READ["Read PPG (MAX30102), T/RH (BME280),\nVbat (ADC1)"]
    READ --> CONTACT{"Skin Contact\n& SQI Valid?"}
    CONTACT -- No --> WAIT_SKIN["OLED: 'Place on Arm'\nPause HR Risk Calc"] --> READ
    CONTACT -- Yes --> CALC["Calculate Heat Index (HI)\n& Analyze HR Strain"]
    CALC --> RISK{"Evaluate\nRisk Level"}
    RISK -->|Normal| OUT_N["OLED: NORMAL\nLED: Green | Buzzer: OFF"]
    RISK -->|Warning| OUT_W["OLED: WARNING\nLED: Yellow | Buzzer: Beep"]
    RISK -->|High Risk| OUT_H["OLED: HIGH RISK\nLED: Red Blink | Buzzer: Alarm"]
    OUT_N & OUT_W & OUT_H --> SEND["Send JSON via Wi-Fi / BLE\nto Dashboard & DB"]
    SEND --> READ
```

---

### 12. Sensor Placement (การออกแบบตำแหน่งติดตั้งเซ็นเซอร์)
- **MAX30102 (ด้านใน — สัมผัสผิวหนัง):** วางบริเวณ **กล้ามเนื้อต้นแขนด้านนอก/ด้านหน้า (Lateral/Anterior Upper Arm)** ซึ่งเป็นจุดที่มีเนื้อเยื่อสม่ำเสมอ ลดการเคลื่อนไหวเมื่อเทียบกับข้อมือขณะตีแบดมินตันหรือเทนนิส ล้อมด้วย **Light-Blocking Silicone Gasket** เพื่อกันแสงแดดรั่ว
- **BME280 (ด้านข้าง/ขอบล่าง — สัมผัสอากาศภายนอก):** แยกออกจากโซน ESP32/แบตเตอรี่ เพื่อป้องกัน Self-Heating หันช่องรับอากาศออกด้านข้าง/ล่างผ่านแผ่น **Hydrophobic Breathable Membrane (ePTFE)** เพื่อกันเหงื่อและละอองน้ำ
- **OLED 0.96" & RGB LED (ด้านนอก):** หันออกด้านนอกต้นแขนในมุมมองที่นักกีฬาเหลือบมองได้สะดวกขณะวิ่ง
- **Active Buzzer (ด้านข้าง/บน):** มีช่องเสียงขนาดเล็กพร้อมเมมเบรนกันน้ำ หันขึ้นด้านบนใกล้ศีรษะนักกีฬาเพื่อความชัดเจน

---

### 13. Power Management (การจัดการพลังงาน)
- **Power Chain:** `Li-Po 3.7V (800–1000 mAh)` → `TP4056 + DW01A (Protection)` → `DC-DC Boost Converter (5.0V)` → `ESP32 VIN (AMS1117-3.3V)`
- **Battery Monitoring:** แบ่งแรงดันแบตเตอรี่ผ่าน Voltage Divider ($100\text{ k}\Omega + 100\text{ k}\Omega$) เพื่อลดช่วงแรงดัน 3.0V–4.2V เหลือ 1.5V–2.1V ก่อนเข้าขา **ADC1 (GPIO 34)** (ปลอดภัยต่อ GPIO 3.3V และไม่ชนกับ Wi-Fi)
- **Power Saving Strategy:** ใช้ BME280 ในโหมด Forced Mode (1 Hz), ปรับลดความสว่าง OLED เมื่อไม่มีการแจ้งเตือน และใช้ BLE หรือส่ง Wi-Fi แบบ Batch/Interval (ทุก 1–2 วินาที) แทนการส่งถี่เกินจำเป็น

---

### 14. Communication Architecture (สถาปัตยกรรมการสื่อสาร)
- **Local Bus:** I2C Standard/Fast Mode (100–400 kHz) เชื่อมต่อ OLED (`0x3C`), MAX30102 (`0x57`), BME280 (`0x76/0x77`)
- **Wireless Telemetry:**
  - **โหมดสนามซ้อม (Wi-Fi):** ESP32 ส่ง JSON ผ่าน HTTP POST หรือ WebSocket ไปยัง Local Server / Cloud Dashboard สำหรับเฝ้าระวังนักกีฬาหลายคนพร้อมกัน
  - **โหมดพกพา (BLE GATT):** ส่งข้อมูลไปยังสมาร์ทโฟนของนักกีฬาโดยตรงเมื่อออกวิ่งกลางแจ้งนอกพื้นที่ Wi-Fi

---

### 15. Risk Assessment Concept (แนวคิดการประเมินความเสี่ยง)
ระบบใช้ **Rule-Based Hybrid Engine** (เตรียมพร้อมสำหรับต่อยอดเป็น AI ใน Phase 4):
1. **Environmental Dimension — Heat Index (HI):**
   - คำนวณจาก Air Temperature ($T$) และ Relative Humidity ($RH$) ตามสมการ **NWS / Rothfusz**
   - **ข้อกำหนดด้านความถูกต้อง:** แยกคำว่า **Heat Index** ออกจาก **WBGT** อย่างเด็ดขาด (ไม่เรียกค่าประมาณจาก $T$ และ $RH$ ว่า WBGT ที่วัดจริง)
2. **Physiological Dimension — Cardiovascular Strain:**
   - พิจารณา $\Delta HR = HR_{\text{current}} - HR_{\text{resting}}$ และ $\%HR_{\max}$ (ประมาณการจาก $220 - \text{Age}$) ร่วมกับแนวโน้ม **Cardiovascular Drift**
3. **3-Level Risk Classification:**
   - `NORMAL`: Heat Index < 32°C และ HR อยู่ในเกณฑ์ปกติของกิจกรรม
   - `WARNING`: Heat Index 32–40°C หรือ HR สูงต่อเนื่องเกินโซนปลอดภัย
   - `HIGH RISK`: Heat Index > 40°C หรือ HR เข้าใกล้ขีดสูงสุดร่วมกับความร้อนสูง → แนะนำให้หยุดพักทันที และหากมีอาการผิดปกติทางระบบประสาทให้ขอความช่วยเหลือฉุกเฉินทันที

---

### 16. Database Design (การออกแบบฐานข้อมูล)
รองรับการจัดเก็บ 3 รูปแบบ: **SQLite** (ฐานข้อมูลหลักบน Backend), **CSV** (สำหรับวิเคราะห์ใน Excel/Python), และ **JSON** (สำหรับแลกเปลี่ยนข้อมูล/API)

**ตารางหลักที่ออกแบบไว้:**
1. `athletes` (`athlete_id` PK, `name`, `age`, `resting_hr`, `sport_type`, `created_at`)
2. `sessions` (`session_id` PK, `athlete_id` FK, `device_id`, `start_time`, `end_time`, `location`)
3. `telemetry_logs` (`log_id` PK, `session_id` FK, `timestamp`, `hr_bpm`, `spo2_pct`, `temp_c`, `humidity_pct`, `heat_index_c`, `risk_level`, `sensor_status`, `battery_pct`)
4. `alert_history` (`alert_id` PK, `session_id` FK, `timestamp`, `risk_level`, `trigger_reason`, `acknowledged`)

---

### 17. Dashboard Concept (แนวคิดหน้าจอ Dashboard)
1. **Team Overview (มุมมองผู้ฝึกสอน):** แสดงการ์ดนักกีฬาทุกคนพร้อมสถานะสี (`NORMAL` เขียว / `WARNING` เหลือง / `HIGH RISK` แดง) เพื่อระบุผู้ที่มีความเสี่ยงได้ทันที
2. **Athlete Detail View:** แสดงกราฟ Real-time (HR, SpO2, Temp, Humidity, Heat Index), Athlete Profile, ประวัติการแจ้งเตือน (Warning History) และสรุปกิจกรรม (Activity Summary)

---

### 18. Security & Privacy (ความปลอดภัยและความเป็นส่วนตัวของข้อมูล)
- **Privacy by Design:** แยกข้อมูลส่วนบุคคล (ชื่อ-นามสกุล) ออกจาก Telemetry Stream โดยใช้ `athlete_id` แบบ Pseudonymized ID
- **Transport & Access Security:** เข้ารหัสการส่งข้อมูลผ่าน HTTPS/WSS (เมื่อใช้งานผ่านอินเทอร์เน็ต) และจำกัดสิทธิ์การเข้าถึง Dashboard ด้วย Role-Based Access Control (Athlete vs Coach)
- **Data Retention:** กำหนดนโยบายการลบหรือส่งออกข้อมูลสุขภาพของนักกีฬาตามความยินยอม (PDPA Compliance)

---

## PART B: PRODUCT DESIGN (Smart Armband ระดับ Commercial)

> **หมายเหตุภาพต้นแบบ:** ระบบสร้างภาพอัตโนมัติไม่สามารถสร้างไฟล์ภาพได้ชั่วคราว (Server Capacity Error HTTP 503) จึงแสดงแบบโครงสร้าง 4 มุมมอง (Orthographic & Exploded Blueprint) ด้านล่าง และสามารถสั่งสร้างภาพ Render เชิงพาณิชย์เพิ่มเติมได้ในภายหลัง

```
+---------------------------+     +---------------------------+
|       1. FRONT VIEW       |     |       2. SIDE VIEW        |
|  +---------------------+  |     |   _.-""""""""""""""-._    |
|  | [=== RGB LED ===]   |  |     |  /  OLED  |  BME280   \   |
|  | +-----------------+ |  |     | |  Bezel  | [ePTFE Vent] |
|  | | HR: 142 | 35°C  | |  |     | |         | [USB-C Flap] |
|  | | HI: 39°C [WARN] | |  |     |  \_PPG_Window_(Bottom)_/  |
|  | +-----------------+ |  |     +---------------------------+
|  +---------------------+  |
|  ==== Elastic Strap ====  |     +---------------------------+
+---------------------------+     |     4. EXPLODED VIEW      |
                                  |  [1] Top Bezel + OLED/LED |
+---------------------------+     |  [2] ESP32 + BME280 + Buz |
|       3. BACK VIEW        |     |  [3] Li-Po + TP4056/Boost |
|  +---------------------+  |     |  [4] Base + MAX30102 +    |
|  |   ( Silicone Pad )  |  |     |      Silicone Gasket      |
|  |      +-------+      |  |     |  [5] Nylon-Spandex Strap  |
|  |      |MAX30102|     |  |     +---------------------------+
|  |      +-------+      |  |
|  |  Light-Block Gasket |  |
|  +---------------------+  |
+---------------------------+
```

### รายละเอียดมุมมองทั้ง 4 ด้าน (Orthographic & Exploded Engineering Layout)

1. **Front View (ด้านหน้า — หันออกนอกต้นแขน):**
   - ตัวเรือนทรงโค้งเพรียวบาง (Curved Rectangular Profile) สีดำด้าน (Matte Black) เสริมลวดลาย Carbon Texture
   - หน้าจอ **OLED 0.96"** ฝังเรียบใต้กระจก/อะคริลิกใสกันรอย (Flush Recessed Lens)
   - แถบ **RGB LED Status Bar** ด้านบนจอ มองเห็นชัดแม้เหลือบมองขณะวิ่ง
2. **Side View (ด้านข้าง):**
   - ความหนาตัวเรือน ~18 mm ออกแบบขอบลบมุม (Chamfered/Filleted Edges) เพื่อลดแรงต้านและไม่เกี่ยวเสื้อผ้าขณะตีแบดมินตันหรือเล่นบาสเกตบอล
   - ช่องระบายอากาศขนาดเล็ก (**Micro-Ventilation Slot**) พร้อมเมมเบรนกันน้ำสำหรับ BME280
   - พอร์ตชาร์จ USB-C (จากโมดูล TP4056) พร้อมจุกซิลิโคนปิดกันเหงื่อ
3. **Back View (ด้านหลัง — สัมผัสผิวหนังต้นแขน):**
   - ช่องหน้าต่างแสง (**Optical PPG Window**) สำหรับ MAX30102 อยู่ตรงกลาง ล้อมรอบด้วยปะเก็นซิลิโคนสีดำนุ่ม (**Light-Blocking Silicone Gasket**) สูง ~1 mm เพื่อแนบผิวและป้องกันแสงภายนอกรั่วเข้า
4. **Exploded View & Internal Component Layout (การประกอบภายใน 4 ชั้น):**
   - **Layer 1 (Top Cover):** กรอบบน + แผ่นปิดจอ + OLED 0.96" + ท่อนำแสง RGB LED
   - **Layer 2 (Electronics Core):** ESP32 DevKit V1 + Buzzer Driver + BME280 (วางแยกโซนมุมล่างใกล้ช่องลม)
   - **Layer 3 (Power Core):** Li-Po 3.7V (วางใต้แผ่นฉนวนกันความร้อน) + TP4056 + DC-DC Boost Converter
   - **Layer 4 (Bottom Housing & Strap):** ฐานล่าง + MAX30102 + Silicone Gasket + ช่องร้อยสายรัด Nylon-Spandex Elastic Strap
5. **Material Selection & Ergonomic Design:**
   - **ตัวเรือน:** Prototype ใช้ **PETG / ABS** (ทนความร้อนจากแดดและการซ้อมกลางแจ้งได้ดีกว่า PLA); Commercial ใช้ **PC+ABS** เคลือบผิวด้าน + **Medical-Grade Silicone** บริเวณสัมผัสผิว
   - **สายรัด:** ผ้ายืด **Breathable Nylon-Spandex** กว้าง 38 mm พร้อมแถบ **Velcro** แบบ Low-Profile ไม่ระคายเคืองผิว รองรับการเคลื่อนไหวเต็มรูปแบบในกีฬา Running, Football, Badminton, Basketball และ Tennis

---

## PART C: PROJECT ROADMAP, BOM, BUDGET & CHECKLIST

### 1. Project Roadmap (8 Phases — ระยะเวลารวม 16 สัปดาห์)

| Phase | ชื่อระยะ | ระยะเวลา | งานที่ต้องทำ | ผลลัพธ์ (Deliverables) |
| :---: | :--- | :---: | :--- | :--- |
| **1** | Research & Planning | สัปดาห์ 1–2 | ศึกษาข้อจำกัดเซ็นเซอร์ มาตรฐาน Heat Index และออกแบบ Blueprint | System Blueprint (เอกสารฉบับนี้) |
| **2** | Hardware Development | สัปดาห์ 3–4 | ตรวจ I2C Pull-up 3.3V, ออกแบบ Circuit/GPIO Wiring, ต่อ Breadboard | Circuit Diagram, GPIO Table, Breadboard Prototype |
| **3** | Firmware Development | สัปดาห์ 5–7 | เขียนโค้ดอ่านค่า MAX30102, BME280, OLED, LED, Buzzer, Wi-Fi/BLE | Working ESP32 Firmware |
| **4** | AI & Risk Engine | สัปดาห์ 8–9 | พัฒนา Rule-Based Engine + วาง Pipeline เตรียมข้อมูลสำหรับ AI/ML | Risk Engine Module + AI Data Schema |
| **5** | Dashboard Development | สัปดาห์ 10–11 | สร้าง Backend API, SQLite/CSV/JSON DB และ Web Dashboard | Real-time Dashboard & Database |
| **6** | Product Integration | สัปดาห์ 12–13 | ออกแบบ 3D CAD, พิมพ์ตัวเรือน 3D Print, ประกอบลง Armband Strap | Integrated Wearable Prototype |
| **7** | Testing & Validation | สัปดาห์ 14–15 | ทดสอบความแม่นยำเทียบอุปกรณ์อ้างอิง ทดสอบการเคลื่อนไหว แบตเตอรี่ และภาคสนาม | Testing & Validation Report |
| **8** | Commercial Prototype | สัปดาห์ 16 | ปรับปรุงงานประกอบ จัดทำคู่มือ สไลด์นำเสนอ และแผนธุรกิจในชลบุรี | Commercial Prototype + 16 Final Deliverables |

### 2. Bill of Materials (BOM) & Estimated Budget (ต้นแบบ 1 ชุด)

| ลำดับ | รายการ (Component) | สเปกสำคัญ | จำนวน | ราคาประมาณการ (บาท) |
| :---: | :--- | :--- | :---: | :---: |
| 1 | ESP32 DevKit V1 | 30-pin, 3.3V Logic, Wi-Fi/BLE | 1 | 150 – 220 |
| 2 | MAX30102 Module | PPG HR/SpO2, 3.3V I2C-ready | 1 | 80 – 150 |
| 3 | BME280 Module | Temp/RH/Pressure, 3.3V I2C | 1 | 120 – 200 |
| 4 | OLED Display 0.96" | SSD1306, 128×64, I2C (`0x3C`) | 1 | 90 – 140 |
| 5 | RGB LED + Resistors | Common Cathode + 3× 220–330Ω | 1 ชุด | 15 – 30 |
| 6 | Active Buzzer + Driver | 3.3V/5V Buzzer + 2N2222 + R 1kΩ | 1 ชุด | 20 – 40 |
| 7 | Li-Po Battery 3.7V | 800–1000 mAh | 1 | 150 – 250 |
| 8 | TP4056 + DW01A | USB-C Charger + Protection | 1 | 25 – 50 |
| 9 | DC-DC Boost Converter | 3.7V → 5.0V (MT3608 หรือเทียบเท่า) | 1 | 40 – 120 |
| 10 | Voltage Divider Resistors | 2× 100kΩ (1%) สำหรับ ADC1 | 1 ชุด | 10 – 20 |
| 11 | Smart Armband Strap | Elastic Nylon + Velcro 38 mm | 1 | 80 – 150 |
| 12 | 3D Printed Enclosure + Wires | PETG/ABS + Silicone Gasket + สายไฟ | 1 ชุด | 150 – 300 |
| | **รวมงบประมาณต้นแบบ 1 ชุด** | | | **~930 – 1,670 บาท** |

### 3. Development Checklist (รายการตรวจสอบก่อนเข้าสู่ Phase 2–8)
- [x] **Phase 1:** กำหนดขอบเขตระบบ ข้อจำกัดทางการแพทย์ และตรวจสอบ Datasheet ของ MAX30102 / BME280 เรียบร้อย
- [ ] **Phase 2:** ตรวจสอบแรงดัน I2C Pull-up บนโมดูล MAX30102 ให้เป็น 3.3V ก่อนต่อร่วม Bus
- [ ] **Phase 2:** ยืนยัน GPIO Pinout (I2C = 21/22, Battery ADC = ADC1 เท่านั้น, Buzzer ผ่าน Transistor)
- [ ] **Phase 2:** ทดสอบ DC-DC Boost Converter ให้จ่ายไฟ 5.0V นิ่งก่อนต่อเข้าขา `VIN` ของ ESP32
- [ ] **Phase 3–5:** พัฒนา Firmware, Risk Engine และ Dashboard ตาม Blueprint นี้
- [ ] **Phase 6–8:** ประกอบตัวเรือน ทดสอบเทียบอุปกรณ์อ้างอิงอย่างปลอดภัย และสรุปต้นแบบเชิงพาณิชย์
