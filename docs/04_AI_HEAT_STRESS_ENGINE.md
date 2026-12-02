# ATHLETE SPIDER SENSE — AI HEAT-STRESS ENGINE (PROMPT 04)

> **Document ID:** `ASS-AI-004`  
> **Implementation Package:** `d:\sensor\ai_engine\` (`data_processor.py`, `risk_engine.py`, `models.py`)  
> **Unit Test Status:** 8/8 tests passing (`python -m unittest discover -s d:\sensor\ai_engine\tests -v`)

---

## สถานะการพัฒนา (แยกส่วนที่สร้างแล้ว vs ส่วนที่รอข้อมูลจริง)

| ส่วนประกอบ | สถานะ | รายละเอียด |
| :--- | :---: | :--- |
| **Rule-Based Heat-Stress Engine + Data Processor** | **สร้างแล้ว (ใช้งานได้ทันที)** | พัฒนาและทดสอบ Unit Test ครบใน `d:\sensor\ai_engine\` |
| **Dataset Schema & Anti-Leakage Split Plan** | **ออกแบบแล้ว** | กำหนดโครงสร้างคอลัมน์และวิธี Split แบบ Group-by-Athlete + Time-Series |
| **ML Model Training & Evaluation Metrics** | **รอข้อมูลจริง (Future Phase)** | ต้องเก็บข้อมูลภาคสนามและ Ground Truth ก่อนฝึกโมเดล (**ห้ามสร้างผลลัพธ์/Accuracy เทียม**) |

---

## 1. INPUT DATA CLASSIFICATION (จำแนกประเภทข้อมูลนำเข้า)

| Input Parameter | แหล่งที่มา | ประเภทข้อมูล | หมายเหตุ |
| :--- | :--- | :--- | :--- |
| **Heart Rate (BPM)** | MAX30102 | **Measured (วัดจริง)** | ผ่านการตรวจ Skin Contact และ Motion Artifact |
| **SpO2 (%)** | MAX30102 | **Estimated (ค่าประมาณ)** | ประมาณจาก Ratio-of-Ratios (ไม่ใช่ Medical Pulse Oximeter) |
| **Temperature (°C)** | BME280 | **Measured (วัดจริง)** | วัดอากาศรอบตัวเรือน (ระวัง Self-heating) |
| **Relative Humidity (%)** | BME280 | **Measured (วัดจริง)** | ความแม่นยำ ±3% RH |
| **Sensor Quality (SQI 0–100)** | Firmware / DSP | **Calculated (คำนวณ)** | ประเมินจาก IR level, AC amplitude และ Motion spikes |
| **Resting Heart Rate (BPM)** | โปรไฟล์นักกีฬา | **User-Entered / Measured** | วัดขณะพักก่อนซ้อม หรือกรอกในโปรไฟล์ |
| **Age (Years)** | โปรไฟล์นักกีฬา | **User-Entered (Optional)** | ใช้ประมาณ `HRmax ≈ 220 - Age` (หากไม่กรอกใช้ค่าเริ่มต้น 25 ปี) |
| **Activity Type & Duration** | App / Session Timer | **User-Entered / Calculated** | เช่น Running, Football, Badminton และเวลาต่อเนื่อง (นาที) |
| **Relative HR / %HRmax / Baseline** | Feature Engineering | **Estimated / Derived** | `HR - RHR`, `HR / HRmax`, และ `HR - Personal Baseline` |

---

## 2. DATA PROCESSING PIPELINE (`data_processor.py`)

1. **Data Validation:** ตรวจสอบขอบเขตที่เป็นไปได้ทางสรีรวิทยาและสิ่งแวดล้อม (`HR: 35–230 BPM`, `SpO2: 70–100%`, `Temp: -10–65°C`, `RH: 0–100%`)
2. **Missing Value Handling:** ไม่เติมค่าเทียมเพื่ออ้างว่าปลอดภัย หาก BME280 ขาดหายจะตั้ง `valid_env = False` ทันที
3. **Outlier Detection:** ปฏิเสธค่า HR ที่กระโดดผิดปกติเกิน `25 BPM` ภายใน 1 รอบการสุ่ม (Motion Artifact Spike)
4. **Noise Filtering & Moving Average:** ใช้ Rolling Window Moving Average (ค่าเริ่มต้น `window_size = 10`) เพื่อลดความผันผวนระยะสั้น
5. **Feature Engineering & HR Trend Analysis:**
   - `relative_hr_bpm = HR - Resting_HR`
   - `hr_pct_max = HR / (220 - Age)` และ Karvonen `%HRR = (HR - RHR) / (HRmax - RHR)`
   - `hr_trend_bpm_per_min`: ความชันเชิงเส้น (Linear Regression Slope) ของ HR ในช่วงหน้าต่างเวลา เพื่อตรวจจับ **Cardiovascular Drift** (ชีพจรไต่สูงขึ้นเรื่อยๆ จากความร้อนสะสมและภาวะขาดน้ำ)

---

## 3. ENVIRONMENTAL HEAT ASSESSMENT (Heat Index vs Wet-Bulb vs WBGT)

| ตัวแปร | สูตร / วิธีการวัด | ปัจจัยที่รวมอยู่ | ข้อจำกัดกับ BME280 |
| :--- | :--- | :--- | :--- |
| **Heat Index (HI)** | สมการถดถอย **NWS / Rothfusz** | Air Temp ($T$) + Relative Humidity ($RH$) | วัดได้จาก BME280 แต่เป็นค่า **ในที่ร่ม/ลมอ่อน** (กลางแดดจัดอาจสูงกว่านี้ได้ถึง ~15°F / ~8°C) |
| **Wet-Bulb Temp ($T_w$)** | สมการ **Stull (2011)** (ค่าประมาณ) | $T$ + $RH$ (ที่ความกดอากาศมาตรฐาน) | เป็นเพียงค่าประมาณทางอุณหพลศาสตร์ ไม่ใช่การวัดด้วยกระเปาะเปียกจริง |
| **WBGT (Wet Bulb Globe Temp)** | $\text{WBGT} = 0.7 T_w + 0.2 T_g + 0.1 T_a$ | Wet-Bulb + **Black Globe ($T_g$)** + Dry-Bulb ($T_a$) | **BME280 ไม่มี Black Globe Sensor และไม่มี Anemometer วัดลม** จึง **ห้ามเรียกค่าประมาณจาก BME280 ว่า WBGT จริง** |

---

## 4. RULE-BASED RISK ASSESSMENT ENGINE (`risk_engine.py`)

อ้างอิงเกณฑ์ความร้อนของ **National Weather Service (NWS)** และแนวทางเฝ้าระวังภาวะเจ็บป่วยจากความร้อนของ **ACSM**:

- **`NORMAL`:** `Heat Index < 32°C` และ `HR < 80% HRmax` (ไม่มี Drift ผิดปกติ) → ออกกำลังกายได้ตามปกติ จิบน้ำสม่ำเสมอ
- **`WARNING`:** `Heat Index 32–40°C` หรือ `HR ≥ 80% HRmax` หรือ `HR Drift ≥ +3.0 BPM/min` (หลังซ้อม ≥ 20 นาที) → ลดความหนัก พักในที่ร่ม ดื่มน้ำและเกลือแร่
- **`HIGH_RISK`:** `Heat Index ≥ 40°C` หรือ (`HI ≥ 32°C` ร่วมกับ `HR ≥ 92% HRmax`) หรือ (`HR ≥ 92% HRmax` ร่วมกับ `HR Drift ≥ +3.0 BPM/min`) → **หยุดกิจกรรมทันที เข้าที่ร่ม ระบายความร้อน และประเมินอาการ**
- **`SENSOR_ERROR` / `UNKNOWN`:** แยกออกจาก `NORMAL` อย่างชัดเจนเมื่อเซ็นเซอร์หลุด หรือ `SQI < 60` (ยกเว้นหาก `HI ≥ 40°C` ยังคงแจ้ง `HIGH_RISK` ด้านสภาพแวดล้อมทันที)

---

## 5. MACHINE LEARNING PLAN (สำหรับ Phase 4 ในอนาคตเมื่อมีข้อมูลจริง)

### 5.1 เปรียบเทียบโมเดลที่พิจารณา

| โมเดล | จุดเด่น | ข้อจำกัด | ความเหมาะสมกับโครงการ |
| :--- | :--- | :--- | :--- |
| **Logistic Regression** | อธิบายเหตุผล (Coefficients) ง่าย, ใช้ทรัพยากรน้อยมาก | จับความสัมพันธ์แบบ Non-linear ระหว่าง T, RH และ HR ได้จำกัด | ใช้เป็น Baseline Model |
| **Random Forest** | ทน Outlier, จัดการ Non-linear ได้ดี, ไม่ต้อง Scale ข้อมูลซับซ้อน | ขนาดไฟล์โมเดลใหญ่กว่า Logistic Regression | เหมาะสำหรับ Server AI ระยะเริ่มต้น |
| **XGBoost** | ประสิทธิภาพสูงบน Tabular Data, ปรับ Class Weight ลด False Negative ได้ดี | ต้อง Tune Hyperparameters เพื่อป้องกัน Overfit | **แนะนำเป็นโมเดลหลักบน Local/Cloud Server** |
| **Neural Network (MLP/LSTM)** | เรียนรู้ Time-series HR Drift ได้ดี | ต้องการ Dataset ขนาดใหญ่ และอธิบายผลยากกว่า Tree models | เหมาะในระยะที่ 2 เมื่อมีข้อมูลหลายร้อยชั่วโมง |

### 5.2 Dataset Schema & การป้องกัน Data Leakage
- **Columns:** `athlete_id`, `timestamp`, `hr`, `spo2`, `temperature`, `humidity`, `heat_index`, `hr_trend`, `activity_type`, `activity_duration`, `sensor_quality`, `risk_label`
- **Data Collection & Annotation:** เก็บข้อมูลภาคสนามร่วมกับผู้เชี่ยวชาญ/ผู้ฝึกสอน โดยใช้ **เกณฑ์อ้างอิงที่วัดได้จริง** (เช่น การวัด WBGT มาตรฐานที่สนาม + RPE Score + การหยุดพักจริง/อาการทางคลินิกที่บันทึกโดยเจ้าหน้าที่) — **ห้ามใช้ผลจาก Rule-based หรือข้อมูลที่ไม่มี Ground Truth มาสร้างฉลากทางการแพทย์ขึ้นเอง**
- **Anti-Data Leakage Split:** ใช้ **GroupTimeSeriesSplit / GroupKFold แยกตาม `athlete_id` และช่วงเวลา (Session)** เพื่อไม่ให้ข้อมูลของนักกีฬาคนเดียวกันในเซสชันเดียวกันหลุดไปอยู่ในทั้ง Train และ Test Set

---

## 6. MODEL EVALUATION METRICS
ให้ความสำคัญสูงสุดกับการ **ไม่พลาดสัญญาณอันตราย (Minimize False Negative Rate: FNR)** ของคลาส `HIGH_RISK`:
- **Primary Metrics:** Recall (Sensitivity ของคลาส `HIGH_RISK`), FNR ($\text{FN} / (\text{TP}+\text{FN})$), F1-Score (Macro & Per-class)
- **Secondary Metrics:** Precision, False Positive Rate (FPR), Confusion Matrix

---

## 7. AI DEPLOYMENT ARCHITECTURE

| แนวทาง | ข้อดี | ข้อจำกัด | การเลือกใช้ |
| :--- | :--- | :--- | :--- |
| **Edge AI (บน ESP32)** | ทำงานออฟไลน์ 100%, Latency ต่ำมาก | RAM/Flash จำกัด (520 KB SRAM) | **ใช้ Rule-Based Engine บน ESP32** |
| **Local Server AI (FastAPI + Python)** | ประมวลผล XGBoost/RF ได้เต็มที่, คุมงบประมาณได้, ใช้ในสนามซ้อมได้แม้เน็ตช้า | ต้องมี Laptop/Raspberry Pi ในสนาม | **แนะนำสำหรับ Commercial Prototype (`ESP32 → Local Backend → AI → Dashboard`)** |
| **Cloud AI** | รองรับหลายสโมสร, วิเคราะห์ข้อมูลระยะยาว | มีค่า Server รายเดือนและต้องพึ่งอินเทอร์เน็ต | ขยายต่อใน Phase เชิงพาณิชย์ |

---

## 8. SAFETY REQUIREMENTS (ข้อกำหนดความปลอดภัยสูงสุด)
1. **Not a Medical Diagnostic Device:** ระบบนี้ช่วยเฝ้าระวังความเสี่ยงเบื้องต้นเท่านั้น **ไม่สามารถวินิจฉัย Heatstroke ได้**
2. **No Single-Metric Clearance:** ห้ามใช้ HR และ SpO2 เพียงอย่างเดียวเพื่อยืนยันว่าปลอดภัยเมื่อขาดข้อมูลความร้อน
3. **Emergency Override:** หากพบอาการ **สับสน, พูดไม่ชัด, เดินเซ, ชัก, หมดสติ หรือสงสัย Heatstroke** ระบบจะแสดงคำแนะนำให้ **หยุดกิจกรรมและขอความช่วยเหลือฉุกเฉินทันทีโดยไม่รอการประมวลผลของ AI**
4. **Low SQI Alert:** แจ้งเตือนเมื่อ `SQI < 60` หรือเซ็นเซอร์หลุด โดยไม่ปะปนกับสถานะ `NORMAL`
