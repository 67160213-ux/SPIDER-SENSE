#include <Arduino.h>
#include <esp_task_wdt.h>
#include "config.h"
#include "types.h"
#include "sensor_manager.h"
#include "risk_engine.h"
#include "display_manager.h"
#include "alert_manager.h"
#include "data_logger.h"
#include "communication_manager.h"
#include "battery_manager.h"

SensorManager        sensorMgr;
RiskEngine           riskEngine;
DisplayManager       displayMgr;
AlertManager         alertMgr;
DataLogger           dataLogger;
CommunicationManager commsMgr;
BatteryManager       batteryMgr;

SystemTelemetry      telemetry;
uint32_t             sosPressStartMs = 0;
uint32_t             lastHydrationMs = 0;

void setup() {
    Serial.begin(115200);
    delay(300);
    Serial.println("\n=== SPIDER SENSE BOOTING ===");

    // Enable Hardware Watchdog Timer (prevents lockups)
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    esp_task_wdt_config_t wdtCfg = {
        .timeout_ms = WDT_TIMEOUT_SEC * 1000,
        .idle_core_mask = (1 << portNUM_PROCESSORS) - 1,
        .trigger_panic = true
    };
    esp_task_wdt_init(&wdtCfg);
#else
    esp_task_wdt_init(WDT_TIMEOUT_SEC, true);
#endif
    esp_task_wdt_add(NULL);

    strncpy(telemetry.athleteId, DEFAULT_ATHLETE_ID, sizeof(telemetry.athleteId));
    pinMode(PIN_SOS_BUTTON, INPUT_PULLUP);
    lastHydrationMs = millis();

    sensorMgr.init();
    displayMgr.init();
    displayMgr.showSplash();
    alertMgr.init();
    batteryMgr.init();
    dataLogger.init();
    commsMgr.init();

    delay(800);
    Serial.println("[SYS] Initialization complete.");
}

void loop() {
    esp_task_wdt_reset();

    // 1. Update Sensors & Battery
    sensorMgr.update();
    batteryMgr.update();

    telemetry.timestampMs = millis();
    telemetry.ppg = sensorMgr.getPpgData();
    telemetry.env = sensorMgr.getEnvData();
    telemetry.imu = sensorMgr.getImuData();
    telemetry.battery = batteryMgr.getData();
    sensorMgr.getSensorStatusString(telemetry.sensorStatus, sizeof(telemetry.sensorStatus));

    // 1B. Check SOS Button (Hold >= 2 seconds)
    if (digitalRead(PIN_SOS_BUTTON) == LOW) {
        if (sosPressStartMs == 0) sosPressStartMs = millis();
        if (millis() - sosPressStartMs >= SOS_HOLD_MS) {
            telemetry.sosPressed = true;
        }
    } else {
        sosPressStartMs = 0;
        telemetry.sosPressed = false;
    }

    // 2. Assess Heat-Stress Risk
    telemetry.risk = riskEngine.evaluate(
        telemetry.ppg,
        telemetry.env,
        ATHLETE_AGE_YEARS,
        (float)ATHLETE_RESTING_HR
    );
    if (telemetry.sosPressed || telemetry.imu.fallDetected) {
        telemetry.risk.level = RISK_HIGH;
        telemetry.risk.levelLabel = telemetry.sosPressed ? "SOS" : "FALL";
        telemetry.risk.advice = "EMERGENCY! Check user & call help";
    }

    // 2B. Smart Hydration Reminder (every 15 min when Heat Index >= 30C)
    telemetry.hydrationDue = false;
    if (telemetry.env.valid && telemetry.risk.heatIndexC >= 30.0f) {
        if (millis() - lastHydrationMs >= HYDRATION_INTERVAL_MS) {
            lastHydrationMs = millis();
            telemetry.hydrationDue = true;
            alertMgr.triggerHydrationChime();
        }
    }

    // 3. Update Outputs (OLED, RGB LED, Buzzer)
    displayMgr.update(telemetry);
    alertMgr.update(telemetry.risk.level, telemetry.battery.isLow);

    // 4. Log Data (Serial CSV + LittleFS) & Wireless Telemetry (BLE + Wi-Fi)
    dataLogger.log(telemetry);
    commsMgr.update(telemetry);

    telemetry.wifiConnected = commsMgr.isWifiConnected();
    telemetry.bleConnected = commsMgr.isBleConnected();

    delay(10);
}
