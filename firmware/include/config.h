#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>

// ============================================================================
// 1. DEVICE & ATHLETE PROFILE CONFIGURATION
// ============================================================================
#define DEVICE_ID               "ASS-ARM-001"
#define DEFAULT_ATHLETE_ID      "ATH-001"
#define ATHLETE_AGE_YEARS       48      // Middle-aged default; supports all ages (5-95)
#define ATHLETE_RESTING_HR      65      // BPM (baseline resting heart rate)
#define ATHLETE_HEAT_SENSITIVE  false   // Set true for unacclimatized / chronic heat-risk users

// ============================================================================
// 2. GPIO PIN MAPPING (Verified against Prompt 02 Hardware Engineering)
// ============================================================================
#define PIN_I2C_SDA             21
#define PIN_I2C_SCL             22
#define PIN_MAX30102_INT        19

#define PIN_RGB_RED             25
#define PIN_RGB_GREEN           26
#define PIN_RGB_BLUE            27

#define PIN_BUZZER              18
#define PIN_BATTERY_ADC         34      // ADC1_CH6 (Safe with Wi-Fi)
#define PIN_SOS_BUTTON          33      // Active-LOW SOS button (hold 2s)
#define SOS_HOLD_MS             2000UL
#define HYDRATION_INTERVAL_MS   900000UL // 15 min reminder when HI >= 30C
#define OFFLINE_QUEUE_PATH      "/offline_queue.jsonl"
#define OFFLINE_QUEUE_MAX_BYTES 65536UL

// ============================================================================
// 3. I2C ADDRESSES
// ============================================================================
#define I2C_CLOCK_HZ            400000UL
#define ADDR_OLED_SSD1306       0x3C
#define ADDR_MAX30102           0x57
#define ADDR_BME280             0x76
#define ADDR_MPU6050            0x68

// ============================================================================
// 3B. V2 IMU (MPU6050) MOTION & FALL DETECTION THRESHOLDS
// ============================================================================
#define IMU_SAMPLE_INTERVAL_MS  20UL    // 50 Hz
#define IMU_HIGH_MOTION_DYN_G   0.65f   // Dynamic acceleration threshold for PPG gating
#define IMU_STEP_THRESHOLD_G    0.28f   // Step detection threshold
#define IMU_FALL_FREEFALL_G     0.45f   // Free-fall magnitude
#define IMU_FALL_IMPACT_G       2.60f   // Impact magnitude
#define IMU_FALL_WINDOW_MS      600UL   // Max time from free-fall to impact

// ============================================================================
// 4. OLED DISPLAY PARAMETERS
// ============================================================================
#define OLED_WIDTH              128
#define OLED_HEIGHT             64
#define OLED_RESET_PIN          -1

// ============================================================================
// 5. SENSOR THRESHOLDS & SIGNAL QUALITY (SQI)
// ============================================================================
#define IR_CONTACT_THRESHOLD    35000UL // Minimum IR raw count for valid skin contact
#define HR_MIN_VALID_BPM        40.0f
#define HR_MAX_VALID_BPM        220.0f
#define SPO2_MIN_VALID_PCT      70.0f
#define SPO2_MAX_VALID_PCT      100.0f
#define PPG_AC_MIN_THRESHOLD    80.0f   // Minimum pulsatile AC amplitude
#define PPG_MOTION_SPIKE_RATIO  4.5f    // Reject sudden step spikes > 4.5x avg AC

#define TEMP_MIN_VALID_C        -10.0f
#define TEMP_MAX_VALID_C        65.0f
#define HUM_MIN_VALID_PCT       0.0f
#define HUM_MAX_VALID_PCT       100.0f

// ============================================================================
// 6. HEAT-STRESS RISK THRESHOLDS (NWS Heat Index + HR Strain)
// ============================================================================
#define HI_WARNING_C            32.0f   // ~90 degF (NWS Extreme Caution)
#define HI_HIGH_RISK_C          40.0f   // ~104 degF (NWS Danger)
#define HR_PCT_WARNING          0.80f   // 80% HRmax
#define HR_PCT_HIGH_RISK        0.92f   // 92% HRmax

// ============================================================================
// 7. BATTERY MONITORING (100k + 100k Voltage Divider -> Factor 2.0)
// ============================================================================
#define BAT_DIVIDER_RATIO       2.0f
#define BAT_ADC_REF_MV          3300.0f
#define BAT_ADC_MAX_COUNTS      4095.0f
#define BAT_EMPTY_MV            3300.0f
#define BAT_FULL_MV             4200.0f
#define BAT_LOW_PCT_THRESHOLD   15

// ============================================================================
// 8. TIMING & WATCHDOG INTERVALS (ms / seconds)
// ============================================================================
#define WDT_TIMEOUT_SEC         10
#define ENV_READ_INTERVAL_MS    2000UL
#define RISK_UPDATE_INTERVAL_MS 1000UL
#define DISPLAY_INTERVAL_MS     500UL
#define TELEMETRY_INTERVAL_MS   2000UL
#define LOG_INTERVAL_MS         5000UL
#define SENSOR_RETRY_MS         5000UL

// ============================================================================
// 9. WI-FI & BLE CONFIGURATION
// ============================================================================
#define WIFI_SSID               "YOUR_WIFI_SSID"
#define WIFI_PASSWORD           "YOUR_WIFI_PASSWORD"
#define DASHBOARD_API_URL       "http://192.168.1.100:8000/api/sensor-data"
#define DEVICE_API_KEY          "ass-dev-key-001"
#define WIFI_RECONNECT_MS       15000UL

#define BLE_DEVICE_NAME         "SPIDER_SENSE"
#define BLE_SERVICE_UUID        "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define BLE_CHAR_TX_UUID        "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// ============================================================================
// 10. DATA LOGGING (LittleFS)
// ============================================================================
#define LOG_FILE_PATH           "/telemetry.csv"
#define LOG_MAX_BYTES           262144UL // 256 KB cap to protect flash

#endif // CONFIG_H
