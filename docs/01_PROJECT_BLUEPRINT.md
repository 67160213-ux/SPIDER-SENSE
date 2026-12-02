# ATHLETE SPIDER SENSE
## AI-Powered Athlete Heat-Stress Monitoring System — Project Blueprint (ฉบับสมบูรณ์)

> **สถานะเอกสาร:** Phase 1 — Project Blueprint (ยังไม่มีการเขียน Firmware Code จนกว่าจะตรวจสอบ Hardware Architecture และ GPIO Wiring ใน Phase 2 เรียบร้อย)  
> **มาตรฐานการออกแบบ:** อ้างอิงหลักการประเมินความเครียดจากความร้อน (Heat Stress) ตามแนวทางของ National Weather Service (NWS / NOAA) และ American College of Sports Medicine (ACSM)

---

## 1. Project Overview (ภาพรวมโครงการ)

**ATHLETE SPIDER SENSE** คือระบบสวมใส่อัจฉริยะ (Smart Wearable System) รูปแบบปลอกรัดต้นแขน (Smart Armband) สำหรับตรวจวัดและเฝ้าระวังความเสี่ยงจากความร้อน (Heat-Stress Monitoring) ในนักกีฬาและผู้ที่ออกกำลังกายกลางแจ้งแบบเรียลไทม์ (Real-time)

ระบบทำงานโดยผสานข้อมูลทางสรีรวิทยา (Physiological Data) ได้แก่ อัตราการเต้นของหัวใจ (Heart Rate: HR) และค่าประมาณความอิ่มตัวของออกซิเจนในเลือด (Estimated SpO2) จากเซ็นเซอร์แสง (Photoplethysmography: PPG) ร่วมกับข้อมูลสภาพแวดล้อม (Environmental Data) ได้แก่ อุณหภูมิอากาศ (Ambient Temperature) และความชื้นสัมพัทธ์ (Relative Humidity: RH) เพื่อนำมาคำนวณดัชนีความร้อน (Heat Index) และวิเคราะห์แนวโน้มภาระความร้อนสะสมผ่านระบบประเมินความเสี่ยง (Heat-Stress Assessment Engine) บนไมโครคอนโทรลเลอร์ (ESP32) พร้อมแสดงผลบนหน้าจอ OLED แจ้งเตือนด้วยไฟ RGB LED และเสียง (Buzzer) รวมถึงส่งข้อมูลไปยัง Dashboard สำหรับนักกีฬาและผู้ฝึกสอน (Coach)

---

## 2. Problem Statement (ปัญหาที่ต้องการแก้ไข)

1. **ความเสี่ยงจากภาวะเจ็บป่วยจากความร้อน (Exertional Heat Illness: EHI):** ในประเทศไทยซึ่งมีภูมิอากาศร้อนชื้น นักกีฬาที่ฝึกซ้อมหรือแข่งขันกลางแจ้ง (เช่น วิ่งมาราธอน ฟุตบอล เทนนิส) มีความเสี่ยงสูงต่อภาวะขาดน้ำ (Dehydration), ตะคริวจากความร้อน (Heat Cramps), เพลียแดด (Heat Exhaustion) และโรคลมแดด (Exertional Heat Stroke) ซึ่งอาจเป็นอันตรายถึงชีวิตหากไม่ได้รับการแจ้งเตือนและหยุดพักทันเวลา
2. **ข้อจำกัดของการเฝ้าระวังแบบเดิม:** ปัจจุบันผู้ฝึกสอนและนักกีฬามักอาศัยความรู้สึกส่วนตัว (Perceived Exertion) หรือดูเพียงอุณหภูมิพยากรณ์อากาศทั่วไป ซึ่งไม่ได้สะท้อนสภาพอากาศจริง ณ จุดฝึกซ้อม (Microclimate) ร่วมกับภาระทางสรีรวิทยาของนักกีฬาแต่ละคน
3. **ช่องว่างของอุปกรณ์ในตลาด:** นาฬิกาอัจฉริยะ (Smartwatch) ทั่วไปมักเน้นติดตามการออกกำลังกายและ HR แต่ไม่ได้คำนวณความเสี่ยงจากความร้อนร่วมกับเซ็นเซอร์วัดอุณหภูมิ-ความชื้นสัมพัทธ์โดยตรง และมีราคาสูงสำหรับสโมสรระดับเยาวชนหรือโรงเรียนกีฬา

> **ข้อจำกัดทางการแพทย์ (Medical Disclaimer):** ระบบนี้เป็นเครื่องมือ **เฝ้าระวังและแจ้งเตือนความเสี่ยงเบื้องต้น (Early Warning & Monitoring)** เท่านั้น **ไม่สามารถใช้วินิจฉัยทางการแพทย์หรือยืนยันภาวะ Heatstroke ได้** หากนักกีฬามีอาการสับสน เวียนศีรษะรุนแรง พูดไม่ชัด หรือหมดสติ ต้องหยุดกิจกรรมทันทีและรับการปฐมพยาบาล/ช่วยเหลือฉุกเฉินโดยไม่รอผลจากอุปกรณ์

---

## 3. Project Objectives (วัตถุประสงค์ของโครงการ)

1. **ออกแบบและพัฒนาต้นแบบเชิงพาณิชย์ (Commercial Prototype):** สร้าง Smart Armband น้ำหนักเบา สวมใส่บริเวณต้นแขน กระชับ ไม่รบกวนการเคลื่อนไหว และทนเหงื่อ/ละอองน้ำ
2. **พัฒนาระบบตรวจวัดแบบ Multi-Sensor Fusion:** ผสานเซ็นเซอร์ PPG (MAX30102) และเซ็นเซอร์สภาพแวดล้อม (BME280) เข้ากับ ESP32 DevKit V1 อย่างถูกต้องตามหลักไฟฟ้าและสรีรวิทยา
3. **พัฒนาเอนจินประเมินความเสี่ยง (Heat-Stress Assessment Engine):** แบ่งระดับความเสี่ยงเป็น 3 ระดับ (`NORMAL`, `WARNING`, `HIGH RISK`) โดยแยกนิยาม **Heat Index** ออกจาก **WBGT (Wet Bulb Globe Temperature)** อย่างชัดเจน (ไม่เรียกค่าประมาณจาก T และ RH ว่า WBGT ที่วัดจริง)
4. **พัฒนาระบบแสดงผลและการเชื่อมต่อ (Dashboard & Connectivity):** ส่งข้อมูลแบบเรียลไทม์ผ่าน Wi-Fi/BLE เพื่อบันทึกและแสดงผลบน Dashboard สำหรับนักกีฬาและผู้ฝึกสอน พร้อมรองรับการต่อยอดสู่โมเดล AI/ML ในอนาคต
5. **ทดสอบและทวนสอบอย่างเป็นระบบ (Testing & Validation):** ทดสอบความแม่นยำเทียบกับอุปกรณ์อ้างอิง ความทนทานต่อการเคลื่อนไหว อายุการใช้งานแบตเตอรี่ และความปลอดภัยทางไฟฟ้า/ชีวภาพ

---

## 4. System Architecture (สถาปัตยกรรมระบบ)

ระบบแบ่งออกเป็น 4 ชั้นหลัก (4-Layer IoT & AI Architecture):

```
+-----------------------------------------------------------------------+
| 1. SENSING & POWER LAYER (ฮาร์ดแวร์ตรวจวัดและจัดการพลังงาน)            |
|  - MAX30102 (PPG: HR / SpO2) ----+                                    |
|  - BME280 (Temp / Humidity)  ----+--> I2C Bus (3.3V Logic)            |
|  - Li-Po 3.7V -> TP4056+Protection -> DC-DC Converter -> 5V/3.3V      |
|  - Battery Voltage Divider -> ADC1 (GPIO 34/35)                       |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
| 2. EDGE PROCESSING & ALERT LAYER (ESP32 DevKit V1)                    |
|  - Signal Filtering (Moving Average / Bandpass / Motion Artifact Check)|
|  - Heat Index Calculation (NWS/Rothfusz) + HR Drift / %HRmax Analysis |
|  - Risk State Machine: NORMAL / WARNING / HIGH RISK                   |
|  - Local Outputs: OLED 0.96" (I2C) + RGB LED (PWM) + Active Buzzer    |
+-----------------------------------------------------------------------+
                                   | (Wi-Fi / BLE / JSON Payload)
                                   v
+-----------------------------------------------------------------------+
| 3. DATA STORAGE & AI LAYER (ฐานข้อมูลและการวิเคราะห์)                  |
|  - Data Logging: CSV / JSON / SQLite                                  |
|  - Future AI Pipeline: Feature Engineering -> Random Forest / XGBoost |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
| 4. APPLICATION LAYER (Dashboard & Mobile/Web UI)                      |
|  - Real-time Athlete Monitoring, Alert History, Activity Summary      |
+-----------------------------------------------------------------------+
```

---

## 5. Product Specifications (ข้อมูลจำเพาะผลิตภัณฑ์)

| หัวข้อ | รายละเอียดจำเพาะ (Specification) |
| :--- | :--- |
| **ชื่อผลิตภัณฑ์** | ATHLETE SPIDER SENSE |
| **รูปแบบ (Form Factor)** | Smart Armband (สวมใส่บริเวณต้นแขนด้านบน — Upper Arm) |
| **กีฬาที่รองรับ** | Running, Marathon, Football, Badminton, Basketball, Tennis, Outdoor Sports |
| **ขนาดตัวเรือนเป้าหมาย (Prototype)** | ~65 mm × 42 mm × 18 mm (ปรับให้เหมาะกับ ESP32 DevKit V1 + Li-Po) |
| **น้ำหนักเป้าหมาย** | < 85 กรัม (รวมสายรัดและแบตเตอรี่) |
| **วัสดุตัวเรือน (Enclosure)** | 3D Printed PETG / ABS (Prototype) → Injection-Molded PC+ABS / TPU (Commercial) |
| **สายรัด (Strap)** | สายผ้ายืดระบายอากาศ (Breathable Elastic Nylon) + Velcro ปรับขนาดได้ |
| **การกันน้ำและเหงื่อ** | เป้าหมายระดับ IP64–IP65 (กันเหงื่อและละอองน้ำ พร้อมช่องระบายอากาศมีแผ่นกันน้ำแบบ Breathable Membrane สำหรับ BME280) |
| **หน้าจอแสดงผล** | OLED 0.96 นิ้ว (128×64 px, SSD1306) หันออกด้านนอกต้นแขน |
| **ระบบแจ้งเตือน** | RGB LED (3 สี: เขียว/เหลือง/แดง) + Active Buzzer (เสียงเตือนตามระดับความเสี่ยง) |
| **แหล่งพลังงาน** | แบตเตอรี่ Li-Po 3.7V (ความจุแนะนำ 800–1000 mAh) พร้อมวงจรชาร์จและป้องกัน (TP4056 + DW01A) |
| **การเชื่อมต่อ** | Wi-Fi (802.11 b/g/n) และ Bluetooth Low Energy (BLE 4.2) บน ESP32 |

---

## 6. Hardware Requirements (ข้อกำหนดด้านฮาร์ดแวร์และการตรวจสอบความเข้ากันได้)

### รายการอุปกรณ์หลัก 10 รายการ
1. **ESP32 DevKit V1 (30-pin / 38-pin):** ไมโครคอนโทรลเลอร์หลัก Dual-core 240 MHz, Wi-Fi/BLE, **Logic Level 3.3V (ไม่รองรับ 5V บน GPIO)**
2. **MAX30102 Pulse Oximeter & Heart-Rate Sensor:** ตรวจวัด PPG ผ่าน LED สีแดง (660 nm) และอินฟราเรด (880 nm) ใช้ไฟ 3.3V สื่อสารผ่าน I2C (`0x57`)
3. **BME280 Environmental Sensor:** วัดอุณหภูมิ ความชื้นสัมพัทธ์ และความกดอากาศ ใช้ไฟ 3.3V สื่อสารผ่าน I2C (`0x76` หรือ `0x77`)
4. **OLED Display 0.96 inch (SSD1306):** จอแสดงผล I2C (`0x3C`) ใช้ไฟ 3.3V
5. **RGB LED (Common Cathode) + ตัวต้านทานจำกัดกระแส:** 3 ช่อง (R, G, B) ต่อตัวต้านทาน 220Ω–330Ω เพื่อไม่ให้กระแสเกินขีดจำกัด GPIO
6. **Active Buzzer (3.3V/5V) + Transistor Driver (เช่น 2N2222 / S8050):** ใช้ทรานซิสเตอร์ขับ Buzzer แทนการต่อตรงเข้า GPIO เพื่อป้องกันกระแสเกิน (Overcurrent)
7. **Li-Po Battery 3.7V (800–1000 mAh):** แรงดันใช้งาน 3.0V–4.2V (ต้องมี NTC หรือ Protection Circuit)
8. **Battery Charging & Protection Circuit (TP4056 + DW01A):** ชาร์จผ่าน USB-C/Micro-USB พร้อมป้องกันไฟเกิน (Overcharge), ไฟต่ำ (Over-discharge) และลัดวงจร
9. **DC-DC Converter:**
   - *ประเด็นความเข้ากันได้สำคัญ:* ESP32 DevKit V1 ใช้ Linear Regulator (AMS1117-3.3) บนขา `VIN` ซึ่งต้องการแรงดันขาเข้าอย่างน้อย ~4.5V–5.0V ดังนั้น **ห้ามต่อ Li-Po 3.7V เข้า `VIN` โดยตรง (ไฟตกเมื่อแบตลด) และห้ามต่อเข้า `3V3` โดยตรง (4.2V จะทำลาย ESP32)** จึงต้องใช้ **DC-DC Boost Converter (3.7V → 5.0V)** เข้า `VIN` หรือใช้ Buck-Boost 3.3V ประสิทธิภาพสูงเข้า `3V3`
10. **Smart Armband Strap:** สายรัดต้นแขนแบบปรับระดับได้ ไม่กดทับเส้นเลือดเกินไปจนรบกวนสัญญาณ PPG

### ข้อควรระวังทางฮาร์ดแวร์ที่ต้องตรวจสอบใน Phase 2 (ก่อนต่อวงจรจริง)
- **I2C Pull-up Voltage บน MAX30102:** บอร์ด MAX30102 ราคาประหยัดบางรุ่นต่อ Pull-up ของ SDA/SCL ไว้ที่ 1.8V แทน 3.3V ต้องตรวจสอบ/แก้ไขให้ตรง 3.3V ก่อนใช้งานร่วมกับ BME280 และ OLED
- **I2C Address Conflict Check:** OLED (`0x3C`), MAX30102 (`0x57`), BME280 (`0x76`/`0x77`) ไม่มี Address ซ้ำกัน สามารถใช้ I2C Bus เดียวกัน (GPIO 21 = SDA, GPIO 22 = SCL) ได้
- **ADC2 กับ Wi-Fi:** ขาอ่านแรงดันแบตเตอรี่ (ผ่าน Voltage Divider 100kΩ + 100kΩ) **ต้องใช้ ADC1 (เช่น GPIO 34 หรือ GPIO 35)** เท่านั้น เพราะ ADC2 ใช้งานไม่ได้เมื่อเปิด Wi-Fi

---

## 7. Software Requirements (ข้อกำหนดด้านซอฟต์แวร์)

| ส่วนประกอบ | เทคโนโลยี / เครื่องมือที่เลือกใช้ | วัตถุประสงค์ |
| :--- | :--- | :--- |
| **Firmware IDE** | PlatformIO (VS Code) หรือ Arduino IDE 2.x | พัฒนา คอมไพล์ และอัปโหลดโค้ด C++/Arduino ลง ESP32 |
| **Firmware Libraries** | `SparkFun MAX3010x`, `Adafruit BME280`, `Adafruit SSD1306`, `Adafruit GFX`, `ArduinoJson` | อ่านค่าเซ็นเซอร์ ประมวลผล และแสดงผลบน OLED |
| **Communication Protocol** | Wi-Fi (HTTP REST / WebSocket) และ BLE GATT | ส่งข้อมูล Telemetry แบบเรียลไทม์ไปยัง Dashboard/Mobile |
| **Backend & Database** | Python (FastAPI / Flask) + SQLite + CSV/JSON Exporter | รับข้อมูล บันทึกประวัติ และเตรียมข้อมูลสำหรับ AI/ML |
| **Frontend Dashboard** | Web Dashboard (HTML/CSS/JS + Chart.js หรือ React) | แสดงผลกราฟเรียลไทม์ สถานะความเสี่ยง และประวัติแจ้งเตือน |
| **AI/ML Pipeline (Future)** | Python (`scikit-learn`, `XGBoost`, `pandas`, `numpy`) | วิเคราะห์ข้อมูลย้อนหลังและฝึกโมเดลพยากรณ์ความเสี่ยงเฉพาะบุคคล |

---

## 8. System Workflow (ขั้นตอนการทำงานของระบบ)

1. **Boot & Self-Check:** เปิดเครื่อง → ตรวจสอบการเชื่อมต่อ I2C (`0x3C`, `0x57`, `0x76`) → ตรวจสอบระดับแบตเตอรี่ → แสดงหน้าจอ Welcome บน OLED
2. **Data Acquisition (ทุก 20–50 ms สำหรับ PPG / ทุก 1–2 s สำหรับ Env):**
   - อ่านค่า IR/Red จาก MAX30102 → ตรวจจับการสัมผัสผิวหนัง (Skin Contact Detection) → คำนวณ HR และประมาณค่า SpO2 พร้อมกรองสัญญาณรบกวน
   - อ่านค่า Temperature และ Humidity จาก BME280
3. **Heat-Stress Assessment (ทุก 1–2 วินาที):**
   - ตรวจสอบคุณภาพสัญญาณ (Signal Quality Index: SQI)
   - คำนวณ **Heat Index (HI)** จาก Temperature และ Humidity
   - วิเคราะห์การเพิ่มขึ้นของ HR เทียบกับ Resting HR / %HRmax
   - ประเมินสถานะความเสี่ยง (`NORMAL`, `WARNING`, `HIGH RISK`)
4. **Local Feedback & Telemetry:**
   - อัปเดตหน้าจอ OLED (HR, SpO2, Temp, RH, Heat Index, Risk Level, Battery %)
   - สั่งงาน RGB LED และ Buzzer ตามระดับความเสี่ยง
   - ส่งแพ็กเกจ JSON ไปยัง Dashboard ผ่าน Wi-Fi/BLE และบันทึก Log

---

## 9. Risk Assessment Concept (แนวคิดการประเมินความเสี่ยงจากความร้อน)

ระบบใช้ **Rule-Based Hybrid Engine** ในระยะต้นแบบ โดยผสาน 2 มิติหลัก:

1. **มิติสภาพแวดล้อม — Heat Index (HI):**
   - คำนวณจากสมการถดถอยของ **National Weather Service (NWS / Rothfusz)** โดยใช้ Air Temperature ($T$) และ Relative Humidity ($RH$)
   - **หมายเหตุสำคัญ:** ค่า HI ที่คำนวณได้คือ *ดัชนีความร้อนในที่ร่ม/ลมอ่อน* **ไม่ใช่ค่า WBGT (Wet Bulb Globe Temperature) ที่วัดจริง** (เพราะไม่มีเซ็นเซอร์วัด Black Globe Temperature สำหรับรังสีดวงอาทิตย์และความเร็วลม) ระบบจะระบุคำว่า `Heat Index` เสมอ
2. **มิติสรีรวิทยา — Cardiovascular Strain:**
   - ติดตามการเปลี่ยนแปลงของ HR เทียบกับค่า Resting HR (`ΔHR`) หรือเปอร์เซ็นต์ของอัตราการเต้นหัวใจสูงสุด (`%HRmax ≈ 220 - Age`) รวมถึงภาวะ Cardiovascular Drift (HR พุ่งสูงต่อเนื่องแม้ความหนักของกิจกรรมคงที่)

| ระดับความเสี่ยง | เกณฑ์เบื้องต้น (Conceptual Thresholds) | การแจ้งเตือน (LED / Buzzer) | คำแนะนำผู้ใช้งาน |
| :--- | :--- | :--- | :--- |
| **NORMAL** | Heat Index < 32°C (90°F) และ HR อยู่ในโซนปลอดภัย | LED สีเขียว / Buzzer เงียบ | ออกกำลังกายได้ตามปกติ จิบน้ำสม่ำเสมอ |
| **WARNING** | Heat Index 32–40°C (90–103°F) หรือ HR สูงต่อเนื่องผิดปกติ | LED สีเหลือง / เสียงเตือนเป็นจังหวะ | ลดความหนักลง พักในที่ร่ม ดื่มน้ำและเกลือแร่ |
| **HIGH RISK** | Heat Index > 40°C (>103°F) หรือ HR เข้าใกล้ขีดอันตรายร่วมกับความร้อนสูง | LED สีแดงกระพริบ / เสียงเตือนต่อเนื่อง | **หยุดออกกำลังกายทันที** เข้าที่ร่ม ระบายความร้อน และสังเกตอาการผิดปกติ |

---

## 10. Target Customers (กลุ่มลูกค้าเป้าหมาย — พื้นที่เริ่มต้น: จังหวัดชลบุรี)

### กลุ่มเป้าหมายหลัก (Customer Segments)
1. **สโมสรกีฬาและโรงเรียนกีฬา (B2B / Institutional):** ต้องการระบบดูแลนักกีฬาแบบกลุ่ม (Team Monitoring) ลดความเสี่ยงบาดเจ็บจากความร้อนระหว่างซ้อม
2. **นักกีฬาและนักวิ่งมาราธอน/กลางแจ้ง (B2C):** ผู้ที่ฝึกซ้อมหนักในสภาพอากาศร้อนชื้นของภาคตะวันออก
3. **สนามกีฬา ฟิตเนส และร้านจำหน่ายอุปกรณ์กีฬา (B2B2C / Channel Partners):** จุดทดลองใช้งานและจัดจำหน่ายในพื้นที่จังหวัดชลบุรี

### ตัวอย่างสถานที่เป้าหมายจริงในจังหวัดชลบุรี (Verified Locations)
- **สโมสรฟุตบอลชลบุรี (ชลบุรี ไดกิ้น สเตเดียม / สนามกีฬา อบจ.ชลบุรี):** ซอยนารถมนตเสวี 18 ถนนพระยาสัจจา ต.เสม็ด อ.เมืองชลบุรี จ.ชลบุรี 20000 (กลุ่มนักฟุตบอลอาชีพ/อะคาเดมี และนักวิ่งรอบสนาม)
- **โรงเรียนกีฬาจังหวัดชลบุรี:** 222 หมู่ 1 ถนนบางนา-ตราด ต.หนองไม้แดง อ.เมืองชลบุรี จ.ชลบุรี 20000 (กลุ่มนักเรียนนักกีฬาหลายประเภทและผู้ฝึกสอน)
*(หมายเหตุ: รายชื่อกลุ่มลูกค้าเป้าหมายจริงครบทั้ง 10 แห่ง พร้อมที่อยู่ ประเภทธุรกิจ วิธีเข้าถึง และแผนที่ จะจัดทำใน Part 11 โดยอ้างอิงข้อมูลจริงที่ตรวจสอบแล้วทั้งหมด)*

---

## 11. Development Roadmap (แผนการพัฒนาโครงการ 8 ระยะ)

| Phase | ชื่อระยะ | กิจกรรมหลัก | เกณฑ์ความสำเร็จ (Exit Criteria) |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Research & Planning | จัดทำ Project Blueprint, ศึกษาข้อจำกัดเซ็นเซอร์/มาตรฐานความร้อน | เอกสาร Blueprint ผ่านการทบทวนครบถ้วน |
| **Phase 2** | Hardware Prototype | ออกแบบวงจร, ตรวจระดับแรงดัน/I2C, ต่อ Breadboard & BOM | อุปกรณ์ทุกตัวจ่ายไฟถูกต้อง ไม่เกิดความร้อน/Address ชนกัน |
| **Phase 3** | Firmware Development | พัฒนาโค้ดอ่านค่า MAX30102, BME280, OLED, LED, Buzzer, Wi-Fi/BLE | Firmware อ่านค่าและส่งข้อมูลได้เสถียร ไม่มี Crash |
| **Phase 4** | Risk Assessment Engine | พัฒนาสมการ Heat Index, กรองสัญญาณ PPG, State Machine | แยก 3 ระดับความเสี่ยงได้ถูกต้องตามเกณฑ์ทดสอบ |
| **Phase 5** | Dashboard Development | สร้าง Web Dashboard และฐานข้อมูล SQLite/CSV/JSON | แสดงผลเรียลไทม์และบันทึกข้อมูลย้อนหลังได้ครบ |
| **Phase 6** | Product Enclosure | ออกแบบ 3D CAD ตัวเรือน Smart Armband และสายรัดต้นแขน | สวมใส่กระชับ น้ำหนักเบา ระบายอากาศให้ BME280 ได้ |
| **Phase 7** | Field Testing | ทดสอบความแม่นยำเทียบอุปกรณ์อ้างอิง ทดสอบการเคลื่อนไหวและแบตเตอรี่ | ผ่านเกณฑ์ความคลาดเคลื่อนและความปลอดภัยในการใช้งานจริง |
| **Phase 8** | Commercial Prototype | ปรับปรุงต้นแบบ ทำคู่มือ สไลด์นำเสนอ และแผนธุรกิจในชลบุรี | ต้นแบบพร้อมสาธิตเชิงพาณิชย์ครบทั้ง 16 Deliverables |

---

## 12. Project Budget (งบประมาณประมาณการสำหรับต้นแบบ 1 ชุด)

> **หมายเหตุ:** ราคาเป็นค่าประมาณการจากตลาดอุปกรณ์อิเล็กทรอนิกส์ในประเทศไทย (บาท) สำหรับการสร้างต้นแบบ 1 ชุด (ยังไม่รวมค่าเครื่องมือบัดกรีและค่าจัดส่ง)

| ลำดับ | รายการอุปกรณ์ | จำนวน | ราคาประมาณการ (บาท) |
| :---: | :--- | :---: | :---: |
| 1 | ESP32 DevKit V1 (30-pin) | 1 | 150 – 220 |
| 2 | MAX30102 Sensor Module | 1 | 80 – 150 |
| 3 | BME280 Sensor Module (3.3V/5V) | 1 | 120 – 200 |
| 4 | OLED Display 0.96" I2C (SSD1306) | 1 | 90 – 140 |
| 5 | RGB LED (Common Cathode) + Resistors (220Ω–330Ω) | 1 ชุด | 15 – 30 |
| 6 | Active Buzzer 3.3V/5V + Transistor 2N2222 + Resistor 1kΩ | 1 ชุด | 20 – 40 |
| 7 | Li-Po Battery 3.7V 800–1000 mAh | 1 | 150 – 250 |
| 8 | TP4056 Charging Module (with Protection DW01A, USB-C) | 1 | 25 – 50 |
| 9 | DC-DC Boost Converter (3.7V → 5V) หรือ Buck-Boost 3.3V | 1 | 40 – 120 |
| 10 | สายรัดต้นแขน (Smart Armband Strap) | 1 | 80 – 150 |
| 11 | ตัวเรือน 3D Print (PETG/ABS) + สายไฟซิลิโคน/PCB ต้นแบบ | 1 ชุด | 150 – 300 |
| | **รวมงบประมาณต้นแบบฮาร์ดแวร์ 1 ชุด** | | **~920 – 1,650 บาท** |

---

## ลำดับขั้นตอนการพัฒนา (Step-by-Step Execution Plan)

เพื่อไม่ให้ข้ามขั้นตอนและรับประกันว่าต้นแบบสามารถประกอบและสาธิตได้จริง ลำดับการทำงานถัดไปมีดังนี้:

1. **Step 1 (ปัจจุบัน — เสร็จสมบูรณ์):** จัดทำเอกสาร Project Blueprint ฉบับสมบูรณ์
2. **Step 2 (ถัดไป — Part 2 & Part 4):** ออกแบบผลิตภัณฑ์ (Product Design) และกำหนดตำแหน่งติดตั้งเซ็นเซอร์ (Sensor Placement) เพื่อสรุปมิติทางกายภาพของต้นแขน ช่องเปิดแสง PPG และช่องระบายอากาศของ BME280
3. **Step 3 (Part 3 — บังคับทำก่อนเขียนโค้ด):** ตรวจสอบและออกแบบ **Hardware Architecture, Circuit Diagram, GPIO Wiring Table, Power Management และ Battery Life Estimation** อย่างละเอียด รวมถึงตรวจสอบระดับแรงดัน 3.3V/5V และ I2C Pull-up ของทุกโมดูล
4. **Step 4 (Part 5 & Part 6):** เมื่อ Hardware Architecture และ GPIO Wiring ผ่านการตรวจสอบแล้ว จึงเริ่มเขียน **Firmware (ESP32)** และ **Heat-Stress Assessment Engine** พร้อมคู่มือ Compile/Upload/Debug
5. **Step 5 (Part 8 & Part 9):** พัฒนา **Dashboard & Data Storage** (CSV, JSON, SQLite) และเชื่อมต่อข้อมูลแบบเรียลไทม์จาก ESP32
6. **Step 6 (Part 7 & Part 10):** วางแผน **AI/ML Pipeline** และดำเนินการ **Testing & Validation** (Sensor Accuracy, Movement, Battery, Field Test)
7. **Step 7 (Part 11, 12, 13):** วิเคราะห์ **Business & Target Customers (10 แห่งจริงในชลบุรี)** และสรุป **Final Deliverables** ครบทั้ง 16 รายการสำหรับสาธิตต้นแบบ
