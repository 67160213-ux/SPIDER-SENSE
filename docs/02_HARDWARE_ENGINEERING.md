# ATHLETE SPIDER SENSE — HARDWARE ENGINEERING (PROMPT 02)
## Complete Hardware Prototype Design, Circuit Schematics, GPIO Mapping & Power Management

> **Document ID:** `ASS-HW-002`  
> **Status:** Phase 2 — Hardware Engineering & Verification  
> **Scope Constraint:** เอกสารนี้ตรวจสอบอุปกรณ์ ออกแบบวงจร และยืนยัน Pin Mapping ทั้งหมด **ก่อนเริ่มเขียน Firmware เต็มระบบใน Phase 3**

---

## 1. HARDWARE COMPONENTS & COMPATIBILITY REVIEW

| ลำดับ | อุปกรณ์ | บทบาทในระบบ | ข้อควรระวัง / ทางเลือกที่แนะนำ |
| :---: | :--- | :--- | :--- |
| 1 | **ESP32 DevKit V1 (30-pin)** | MCU หลัก + Wi-Fi/BLE | Logic **3.3V (ไม่ทน 5V)**; ขา `VIN` ผ่าน AMS1117-3.3 ต้องการ ≥ 4.5V |
| 2 | **MAX30102 Breakout** | PPG Sensor (HR / SpO2) | **สำคัญ:** บอร์ดราคาประหยัดบางรุ่นต่อ I2C Pull-up เข้า 1.8V (ต้องตรวจด้วยมัลติมิเตอร์ หรือเลือกบอร์ดที่ Pull-up 3.3V / ตัด Trace แก้เป็น 3.3V) |
| 3 | **BME280 Breakout (3.3V)** | Temp / Humidity / Pressure | เลือกบอร์ด 4-pin/6-pin ที่ระบุ **BME280** (ไม่ใช่ BMP280 ซึ่งไม่มีวัดความชื้น!) ต่อ `VCC` เข้า `3V3` |
| 4 | **OLED 0.96" I2C (SSD1306)** | จอแสดงผล 128×64 px | ใช้ไฟ `3V3` และ I2C `0x3C` |
| 5 | **RGB LED (Common Cathode)** | แจ้งเตือน 3 สี | ต้องต่อ R จำกัดกระแส 220Ω–330Ω ทุกขา (R, G, B) |
| 6 | **Active Buzzer (3.3V–5V)** | แจ้งเตือนด้วยเสียง | กินกระแส ~20–35 mA (ใกล้ขีดจำกัด GPIO) **ต้องขับผ่าน NPN Transistor (2N2222 / S8050)** + Flyback Diode |
| 7 | **Li-Po Battery 3.7V (1000 mAh)** | แหล่งพลังงานหลัก | แนะนำขนาดบาง (เช่น 603450 หรือ 803040) มีวงจร PCM ในตัว + ขั้ว JST-PH 2.0 |
| 8 | **TP4056 + DW01A (USB-C)** | ชาร์จ + ป้องกัน Overcharge/Overdischarge | **ข้อจำกัด:** TP4056 ไม่มี Power-Path ในตัว หากชาร์จไปใช้งานไปควรเพิ่ม **Power-Path Load Sharing** (P-MOSFET + Schottky) หรือเปลี่ยนเป็น **MCP73871** ในรุ่น Custom PCB |
| 9 | **DC-DC Boost Converter (MT3608)** | แปลง 3.0–4.2V → 5.0V เข้า `VIN` | *ทางเลือกประสิทธิภาพสูง (Custom PCB):* ใช้ **Buck-Boost 3.3V (TPS63020)** จ่ายตรงเข้า `3V3` เพื่อข้าม AMS1117-3.3 (ลดการสูญเสียความร้อนได้ ~25–30%) |
| 10 | **Slide Switch (SPDT)** | สวิตช์เปิด-ปิดเครื่อง | ต่อคั่นหลัง Power-Path ก่อนเข้า MT3608 เพื่อปิดโหลดได้สนิทขณะชาร์จ |
| 11 | **Resistors & Semiconductors** | R 220Ω/330Ω, 1kΩ, 10kΩ, 100kΩ (1%), 2N2222, AO3401, 1N5819, 1N4148 | ใช้กับ RGB LED, Buzzer Driver, Battery ADC Divider, Power-Path |
| 12 | **Connecting Wires & Prototype PCB** | สายซิลิโคน 26–28 AWG / Perfboard | Phase 2 ต่อบน Breadboard → Phase 6 ย้ายลง Perfboard → อนาคตทำ **Custom 2-Layer PCB** |

---

## 2. CIRCUIT DESIGN (แผนผังวงจรทั้ง 10 ส่วน)

### 2.1 ESP32 Main Circuit
ESP32 DevKit V1 รับไฟ 5.0V จาก DC-DC Boost เข้าขา `VIN` (ผ่าน AMS1117-3.3 ลงเหลือ `3V3`) มี C decoupling `100µF` + `0.1µF` คร่อม `VIN-GND` และ `3V3-GND` เพื่อลด Noise จาก Wi-Fi TX Burst

```
[5.0V Boost] ---+---[100uF]---+---[GND]
                |             |
                +---[0.1uF]---+
                |
                v
        +---------------+
        | ESP32 DevKit  |
   +--- | VIN       3V3 | ---> 3.3V Sensor Bus (+ 0.1uF to GND)
   |    | GND       GND | ---> Common GND
   |    | GPIO 21   22  | ---> I2C Bus (SDA / SCL)
   |    | GPIO 19   18  | ---> MAX30102 INT / Buzzer Ctrl
   |    | GPIO 25,26,27 | ---> RGB LED (R, G, B)
   |    | GPIO 34 (ADC1)| <--- Battery Voltage Divider
        +---------------+
```

### 2.2 MAX30102 Circuit
ใช้ไฟ `3V3` (หรือ `VIN` ของบอร์ดโมดูลที่รองรับ 3.3V) ขา `INT` เป็น Open-Drain Active-Low ต่อเข้า `GPIO 19` (เปิด `INPUT_PULLUP` ภายใน ESP32)

```
ESP32 [3V3]  --------> MAX30102 [VIN / VCC]
ESP32 [GND]  --------> MAX30102 [GND]
ESP32 [GPIO21] <-----> MAX30102 [SDA]   (Verify 3.3V Pull-up!)
ESP32 [GPIO22] ------> MAX30102 [SCL]   (Verify 3.3V Pull-up!)
ESP32 [GPIO19] <------ MAX30102 [INT]   (Open-Drain, Internal Pull-up)
```

### 2.3 BME280 Circuit
ตั้ง Address เป็น `0x76` โดยต่อขา `SDO` ลง `GND` และต่อ `CSB` เข้า `3V3` (บังคับโหมด I2C)

```
ESP32 [3V3]  ----+---> BME280 [VCC]
                 +---> BME280 [CSB]  (Enable I2C Mode)
ESP32 [GND]  ----+---> BME280 [GND]
                 +---> BME280 [SDO]  (Set I2C Address = 0x76)
ESP32 [GPIO21] <-----> BME280 [SDA]
ESP32 [GPIO22] ------> BME280 [SCL]
```

### 2.4 OLED 0.96" I2C Circuit (SSD1306)
ใช้ I2C Address `0x3C` ต่อร่วม Bus เดียวกับ MAX30102 และ BME280

```
ESP32 [3V3]    ------> OLED [VCC]
ESP32 [GND]    ------> OLED [GND]
ESP32 [GPIO21] <-----> OLED [SDA]
ESP32 [GPIO22] ------> OLED [SCL]
```

### 2.5 RGB LED Circuit (Common Cathode)
คำนวณกระแสที่ `3.3V`:  
- Red ($V_f \approx 2.0\text{V}$): $I = (3.3 - 2.0) / 220\Omega \approx 5.9\text{ mA}$  
- Green/Blue ($V_f \approx 3.0\text{V}$): $I = (3.3 - 3.0) / 220\Omega \approx 1.4\text{ mA}$ (ปลอดภัยต่อ GPIO มาก; หากต้องการสว่างขึ้นใช้ 100Ω สำหรับ G/B จะได้ ~3 mA)

```
ESP32 [GPIO 25] ---[ R1: 220 Ohm ]---> (R Anode)  \
ESP32 [GPIO 26] ---[ R2: 220 Ohm ]---> (G Anode)   [RGB LED Common Cathode] ---> [GND]
ESP32 [GPIO 27] ---[ R3: 220 Ohm ]---> (B Anode)  /
```

### 2.6 Active Buzzer Circuit (NPN Transistor Driver)
แยกโหลดกระแสสูง (~25–35 mA) ออกจาก `GPIO 18` และป้องกัน Back-EMF ด้วย Diode `1N4148`

```
                       [5.0V Boost Rail]
                              |
                       +------+------+
                       |             |
                    (+) Buzzer   [1N4148] (Cathode to 5V)
                       |             |
                       +------+------+
                              | (Collector)
ESP32 [GPIO 18] ---[1k Ohm]---+---> [Base]  2N2222 / S8050 (NPN)
                       |             | (Emitter)
                    [10k Ohm]        |
                       |             |
                      GND           GND
```

### 2.7 Battery & Voltage Divider Circuit (ADC1 Monitoring)
ลดแรงดัน Li-Po (`3.0V–4.2V`) ลงครึ่งหนึ่ง (`1.5V–2.1V`) ด้วย `100kΩ + 100kΩ` (1%) เพื่อให้อ่านได้ด้วย `GPIO 34 (ADC1_CH6)` อย่างปลอดภัยและไม่รบกวน Wi-Fi

```
Li-Po (+) [3.0V - 4.2V] ---[R_top: 100k Ohm]---+---[0.1uF]---+--- [GND]
                                               |             |
                                               +---> ESP32 [GPIO 34 (ADC1)]
                                               |
                                         [R_bot: 100k Ohm]
                                               |
                                             [GND]
```
*(กระแสไหลผ่าน Divider เพียง $4.2\text{V} / 200\text{k}\Omega = 21\,\mu\text{A}$)*

### 2.8 Charging & Protection Circuit (TP4056 + DW01A)
เปลี่ยนตัวต้านทาน `Rprog` (ขา 2 ของ TP4056) เป็น `2.0kΩ` หากต้องการชาร์จที่ ~580 mA (เหมาะกับ Li-Po 800–1000 mAh เพื่อยืดอายุแบต ≈ 0.5C–0.6C) หรือคง `1.2kΩ` (1A) สำหรับ 1000 mAh (1C)

```
[USB-C 5V] ---> TP4056 [IN+]       [B+] ---> Li-Po (+)
[USB GND]  ---> TP4056 [IN-]       [B-] ---> Li-Po (-)
                        |           |
                   (DW01A + FS8205A Protection)
                        |           |
                    [OUT+]       [OUT-]
```

### 2.9 Power Management Circuit (Power-Path + Switch + DC-DC Boost)
ใช้ **Schottky Diode (1N5819)** + **P-MOSFET (AO3401)** ทำหน้าที่ **Power-Path Load Sharing**: เมื่อเสียบสายชาร์จ USB 5V, Gate ของ P-MOSFET จะถูกดึงเป็น High (ปิดทางแบตเตอรี่) ทำให้โหลดรับไฟจาก USB ผ่าน Schottky Diode โดยตรงโดยไม่กวนกระแสชาร์จของ TP4056

```
[USB 5V] --------+----|>| (1N5819) ----+---> [SW1 Slide Switch] ---> [MT3608 IN+] ---> [5.0V OUT] ---> ESP32 [VIN]
                 |                     |
             [10k Ohm]            (D)  |  (S)
                 |                +---[AO3401 P-MOSFET]---+
                GND               |          ^ (G)        |
                                  |          +------------+---(ต่อ Gate เข้า USB 5V ก่อน Diode)
[TP4056 OUT+] --------------------+
```
*(แก้ไขรายละเอียดการต่อ Gate: Gate ของ AO3401 ต่อเข้าโหนด `[USB 5V]` ก่อน 1N5819 และมี `10kΩ` ดึง Gate ลง GND; Source ต่อเข้าโหลด/สวิตช์, Drain ต่อเข้า `TP4056 OUT+`)*

### 2.10 Complete System Circuit (ภาพรวมการเชื่อมต่อทั้งระบบ)

```
[USB 5V] ---> [TP4056+DW01A] ---> [Li-Po 3.7V 1000mAh] ---> [Voltage Divider 100k/100k] ---> GPIO 34 (ADC1)
    |               |
    +--> [Power-Path (1N5819 + AO3401)] ---> [Slide Switch] ---> [MT3608 Boost 5.0V] ---> ESP32 [VIN]
                                                                          |                    |
                                                                     [Buzzer 5V]          [ESP32 3V3]
                                                                     (GPIO 18 NPN)             |
                                                                                  +------------+------------+
                                                                                  |            |            |
                                                                              MAX30102      BME280        OLED
                                                                               (0x57)       (0x76)       (0x3C)
                                                                               GPIO19       SDA=21       SCL=22
```

---

## 3. GPIO CONNECTION TABLE (ตรวจสอบกับ ESP32 DevKit V1 30-pin)

| Device | Pin | ESP32 GPIO | Voltage / Mode | สถานะการตรวจสอบบน ESP32 DevKit V1 |
| :--- | :--- | :--- | :--- | :--- |
| **MAX30102** | SDA | `GPIO 21` | 3.3V Logic (I2C) | **ผ่าน:** ขา Default I2C SDA |
| **MAX30102** | SCL | `GPIO 22` | 3.3V Logic (I2C) | **ผ่าน:** ขา Default I2C SCL |
| **MAX30102** | INT | `GPIO 19` | 3.3V Logic (Input Pull-up) | **ผ่าน:** รองรับ Input/Interrupt ไม่มีผลต่อการ Boot |
| **BME280** | SDA | `GPIO 21` | 3.3V Logic (I2C) | **ผ่าน:** ใช้ Bus เดียวกัน (`0x76`) |
| **BME280** | SCL | `GPIO 22` | 3.3V Logic (I2C) | **ผ่าน:** ใช้ Bus เดียวกัน (`0x76`) |
| **OLED 0.96"** | SDA | `GPIO 21` | 3.3V Logic (I2C) | **ผ่าน:** ใช้ Bus เดียวกัน (`0x3C`) |
| **OLED 0.96"** | SCL | `GPIO 22` | 3.3V Logic (I2C) | **ผ่าน:** ใช้ Bus เดียวกัน (`0x3C`) |
| **RGB LED** | Red | `GPIO 25` | 3.3V PWM via 220Ω | **ผ่าน:** รองรับ LEDC PWM, ปลอดภัยต่อการ Boot |
| **RGB LED** | Green | `GPIO 26` | 3.3V PWM via 220Ω | **ผ่าน:** รองรับ LEDC PWM, ปลอดภัยต่อการ Boot |
| **RGB LED** | Blue | `GPIO 27` | 3.3V PWM via 220Ω | **ผ่าน:** รองรับ LEDC PWM, ปลอดภัยต่อการ Boot |
| **Active Buzzer** | Signal | `GPIO 18` | 3.3V Logic → 1kΩ → 2N2222 | **ผ่าน:** ขับผ่าน Transistor เพื่อป้องกัน Overcurrent |
| **Battery Sense** | Vbat/2 | `GPIO 34` | 1.5V–2.1V (ADC1_CH6) | **ผ่าน:** Input-only ADC1 ใช้งานได้แม้เปิด Wi-Fi |

> **Strapping Pins Safety Check:** ขา `GPIO 0, 2, 5, 12, 15` ไม่ได้ถูกนำมาต่อโหลดใดๆ จึงไม่รบกวน Boot Mode หรือ Flash Voltage ของ ESP32

---

## 4. POWER MANAGEMENT & CALCULATIONS

### 4.1 Current & Power Consumption Budget (โหมดทำงานปกติ)

| อุปกรณ์ | แรงดันที่จ่าย | กระแสเฉลี่ย (BLE / Wi-Fi Periodic) | กำลังไฟฟ้า (mW) |
| :--- | :---: | :---: | :---: |
| ESP32 DevKit V1 (Active + BLE/Wi-Fi Periodic) | 3.3V | ~75 mA (BLE) / ~130 mA (Wi-Fi) | 247.5 – 429.0 mW |
| MAX30102 (LED Red+IR @ ~20% duty / avg) | 3.3V | ~12 mA | 39.6 mW |
| BME280 (Forced Mode 1 Hz) | 3.3V | < 0.01 mA (3.6 µA) | ~0.01 mW |
| OLED 0.96" (SSD1306 ~30% pixels on) | 3.3V | ~10 mA | 33.0 mW |
| RGB LED (1-2 channels @ PWM 50%) | 3.3V | ~3 mA | 9.9 mW |
| Active Buzzer (Idle 98% / Beep 2%) | 5.0V | ~1 mA avg (30 mA peak) | 5.0 mW |
| **รวมโหลดฝั่ง 3.3V/5V** | | **~101 mA (BLE) / ~156 mA (Wi-Fi)** | **~335 – 516 mW** |

### 4.2 Regulator Efficiency & Battery Life Estimation
- **Regulator Efficiency (Prototype):**
  - `MT3608 Boost (3.7V → 5.0V)` ประสิทธิภาพ ~88%
  - `AMS1117-3.3 Linear (5.0V → 3.3V)` ประสิทธิภาพ $= 3.3 / 5.0 = 66\%$
  - **Combined Efficiency:** $0.88 \times 0.66 \approx \mathbf{58.1\%}$ *(หากเปลี่ยนเป็น Buck-Boost 3.3V ใน Custom PCB ประสิทธิภาพจะเพิ่มเป็น ~90%)*
- **Battery Capacity:** Li-Po `3.7V 1000 mAh` = **3.7 Wh (3,700 mWh)** (ใช้จริงได้ ~85% ก่อนตัด = **3,145 mWh**)
- **Estimated Battery Life:**
  - **โหมด BLE / Wi-Fi ส่งทุก 2 วินาที (Load ~335 mW):** กำลังไฟจากแบต $= 335 / 0.581 \approx 577\text{ mW}$ → $3,145 / 577 \approx \mathbf{5.4\text{ ชั่วโมง}}$
  - **โหมดประหยัดพลังงาน / Custom PCB Buck-Boost 3.3V (Eff 90%):** กำลังไฟจากแบต $= 335 / 0.90 \approx 372\text{ mW}$ → $3,145 / 372 \approx \mathbf{8.4\text{ ชั่วโมง}}$
- **Charging Time:**
  - ชาร์จด้วย TP4056 ที่กระแส **580 mA** (`Rprog = 2kΩ`): $\approx (1000 / 580) \times 1.25 \approx \mathbf{2.15\text{ ชั่วโมง}}$ (รวมช่วง CV)

### 4.3 Protection Circuits Summary
1. **Overcharge:** TP4056 ตัดการชาร์จอัตโนมัติที่ $4.20\text{V} \pm 1\%$
2. **Overdischarge:** DW01A ตัดโหลดเมื่อแบตต่ำกว่า $2.4\text{V}–2.5\text{V}$ (และ Firmware แจ้ง Low Battery ที่ $3.3\text{V}$)
3. **Short Circuit & Overcurrent:** DW01A + Dual MOSFET FS8205A ตัดวงจรภายในเสี้ยววินาทีเมื่อกระแสเกิน ~2.5–3.0A
4. **Reverse Polarity:** ใช้ขั้ว **JST-PH 2.0 (Keyed Connector)** ป้องกันเสียบกลับขั้ว + 1N5819 ป้องกันฝั่ง USB

---

## 5. SENSOR PLACEMENT ON SMART ARMBAND

1. **MAX30102 (ด้านในตัวเรือน — สัมผัสต้นแขนด้านนอก/หน้า):**
   - **แรงกด (Pressure):** สายรัด Elastic กว้าง 38 mm ให้แรงกดสม่ำเสมอ ไม่กดทับเส้นเลือดฝอยจนสัญญาณหาย
   - **การเคลื่อนไหว (Motion):** ต้นแขนแกว่งน้อยกว่าข้อมือในการวิ่งและกีฬาไม้ (แบดมินตัน/เทนนิส) ลด Motion Artifact
   - **เหงื่อและแสง:** ล้อมด้วย Silicone Gasket กันแสงแดดรั่วและกันเหงื่อซึมเข้าขอบกระจก
2. **BME280 (ขอบข้าง/ด้านล่างตัวเรือน):**
   - **ความร้อนวงจร:** วางห่างจาก MT3608 และ AMS1117 อย่างน้อย 15–20 mm และมีผนังกั้นความร้อนภายในตัวเรือน
   - **เหงื่อและการควบแน่น:** หันออกด้านข้าง/ล่างหลังแผ่น **ePTFE Breathable Membrane** เพื่อรับอากาศภายนอกโดยไม่ให้หยดเหงื่อเกาะผิวเซ็นเซอร์
3. **ESP32 & OLED:** ESP32 อยู่ชั้นกลางของตัวเรือน; OLED 0.96" หันออกด้านนอกต้นแขน
4. **Li-Po Battery:** วางในช่องแยกมีแผ่นฉนวน Nomex/Kapton กั้นระหว่างแบตเตอรี่และด้านหลัง PCB เพื่อความปลอดภัยทางความร้อนและการกระแทก

---

## 6. BILL OF MATERIALS (BOM — ต้นแบบ 1 ชุด)

| No. | Component | Specification | Quantity | Estimated Price (THB) | แหล่งซื้ออ้างอิงในไทย |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | ESP32 DevKit V1 | 30-pin, CP2102/CH340, 3.3V | 1 | 120 – 180 | Arduitronics / MyArduino |
| 2 | MAX30102 Module | Heart Rate & SpO2 I2C Breakout | 1 | 150 – 250 | Cybertice / Arduitronics |
| 3 | BME280 Module | Temp/RH/Press 3.3V I2C (GY-BME280) | 1 | 80 – 150 | Arduitronics / ThaiEasyElec |
| 4 | OLED 0.96" I2C | SSD1306, 128×64, Blue/White | 1 | 50 – 90 | MCUcity / Lazada / Shopee |
| 5 | RGB LED | 5mm Common Cathode | 1 | 5 – 10 | MyArduino / Ban Mo |
| 6 | Active Buzzer | 3.3V–5V Electromagnetic/Piezo | 1 | 10 – 20 | Arduitronics / MyArduino |
| 7 | Li-Po Battery 3.7V | 1000 mAh with PCM + JST-PH | 1 | 150 – 250 | ThaiEasyElec / Shopee |
| 8 | TP4056 + Protection | USB-C, DW01A + FS8205A | 1 | 15 – 35 | Arduitronics / ab.in.th |
| 9 | MT3608 Boost Converter | DC-DC Step-Up 2A (Set to 5.0V) | 1 | 25 – 50 | ArtronShop / MyArduino |
| 10 | AO3401 + 1N5819 + 2N2222 + 1N4148 | Power-Path & Buzzer Driver Kit | 1 ชุด | 25 – 45 | Ban Mo / Shopee |
| 11 | Resistors & Capacitors | 220Ω(×3), 1kΩ, 10kΩ, 100kΩ(×2), 100µF, 0.1µF | 1 ชุด | 20 – 40 | MyArduino / Ban Mo |
| 12 | Slide Switch + JST-PH + Wires | SPDT Switch + 28AWG Silicone Wire | 1 ชุด | 40 – 70 | MyArduino / Shopee |
| 13 | Breadboard & Armband Strap | 400-pt Breadboard (Test) + 38mm Strap | 1 ชุด | 120 – 200 | Arduitronics / Shopee |
| | **รวมงบประมาณฮาร์ดแวร์ต้นแบบ** | | | **810 – 1,390 บาท** | *(ไม่รวมค่าส่งและ 3D Print)* |

---

## 7. BREADBOARD WIRING GUIDE & ASSEMBLY INSTRUCTIONS

### ขั้นตอนการประกอบและทดสอบบน Breadboard (ทำตามลำดับเพื่อความปลอดภัย)
1. **ประกอบภาคจ่ายไฟก่อน (ห้ามเพิ่งต่อ ESP32):** ต่อ `TP4056` เข้ากับ `Li-Po 3.7V` → ต่อ `Power-Path (AO3401 + 1N5819)` → ต่อ `Slide Switch` → ต่อ `MT3608`
2. **ปรับแรงดัน MT3608:** เปิดสวิตช์ ใช้มัลติมิเตอร์วัดขาออกของ MT3608 และหมุน Potentiometer จนได้ **5.00V ± 0.05V** แล้วปิดสวิตช์
3. **ตรวจสอบ MAX30102 Pull-up:** จ่ายไฟ `3.3V` ให้ MAX30102 ลอยๆ แล้ววัดแรงดันที่ขา `SDA` และ `SCL` เทียบ `GND` ต้องได้ **~3.3V** (หากได้ 1.8V ต้องแก้ไข Pull-up บนบอร์ดก่อนนำมาต่อร่วม Bus)
4. **วาง ESP32 DevKit V1 บน Breadboard:** ต่อ `VIN` (5.0V จาก MT3608 พร้อม C 100µF/0.1µF) และ `GND` ร่วมกันทั้งหมด
5. **ต่อ I2C Bus:** เชื่อม `3V3`, `GND`, `GPIO 21 (SDA)`, `GPIO 22 (SCL)` เข้ากับ **OLED**, **BME280** (`SDO=GND`, `CSB=3V3`) และ **MAX30102** (`INT=GPIO 19`)
6. **ต่อ Output & ADC:** ต่อ `RGB LED` (GPIO 25, 26, 27 ผ่าน R 220Ω), `Buzzer Driver` (GPIO 18 ผ่าน 1kΩ → 2N2222) และ `Battery Divider` (`100kΩ/100kΩ` → GPIO 34)

---

## 8. HARDWARE TESTING & CHECKLIST (ขั้นตอนทดสอบก่อนเขียน Firmware เต็มระบบ)

| ลำดับ | การทดสอบ | วิธีการทดสอบ (Procedure) | เกณฑ์ผ่าน (Pass Criteria) | สถานะ |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **Power Test** | วัดแรงดัน MT3608 (ก่อนต่อ ESP32) และวัดขา `3V3` บน ESP32 | `VIN` = 5.0V ± 0.1V, `3V3` = 3.3V ± 0.05V, ไม่มีไอซีร้อน | [ ] |
| 2 | **I2C Scanner** | อัปโหลด Sketch I2C Scanner ขนาดเล็กสแกน `0x01–0x7F` | พบครบ 3 Address: `0x3C` (OLED), `0x57` (MAX30102), `0x76` (BME280) | [ ] |
| 3 | **MAX30102 Test** | วางนิ้ว/ผิวต้นแขนบนเซ็นเซอร์ด้วยตัวอย่างพื้นฐาน | ไฟ LED สีแดงติดสว่าง อ่านค่า IR/Red เปลี่ยนตามชีพจรได้ | [ ] |
| 4 | **BME280 Test** | อ่านค่า Temp/RH เทียบกับเทอร์โมมิเตอร์/ไฮโกรมิเตอร์อ้างอิง | อ่านค่าได้ต่อเนื่อง ไม่ค้าง 0 หรือ NaN | [ ] |
| 5 | **OLED Test** | แสดงข้อความและกรอบสี่เหลี่ยมทดสอบบนจอ 128×64 | ภาพคมชัด ไม่กลับหัว/ไม่เพี้ยน | [ ] |
| 6 | **RGB LED Test** | สั่ง HIGH ทีละขา GPIO 25, 26, 27 | แสดงสีแดง เขียว น้ำเงิน ครบถ้วน สว่างสม่ำเสมอ | [ ] |
| 7 | **Buzzer Test** | สั่ง HIGH/LOW ที่ GPIO 18 ผ่าน Transistor | เสียงดังชัดเจน และ ESP32 ไม่ Reset ขณะเสียงดัง | [ ] |
| 8 | **Battery & Power-Path Test** | เสียบ/ถอดสาย USB-C และวัดแรงดันที่ GPIO 34 | จอไม่ดับเมื่อถอด USB; แรงดัน GPIO 34 = $V_{\text{bat}} / 2$ ($\le 2.1\text{V}$) | [ ] |
| 9 | **Full System Test** | เปิดอุปกรณ์ทั้งหมดพร้อมกัน 15 นาที | ระบบทำงานนิ่ง ไม่มี Brownout Detector Reset | [ ] |
