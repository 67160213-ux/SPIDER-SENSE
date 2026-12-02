#include "data_logger.h"
#include "config.h"
#include <LittleFS.h>

bool DataLogger::init() {
    _lastLogMs = 0;
    if (!LittleFS.begin(true)) {
        _fsReady = false;
        Serial.println("[LOG] LittleFS mount failed, falling back to Serial CSV only.");
        return false;
    }
    _fsReady = true;
    ensureHeader();
    return true;
}

void DataLogger::ensureHeader() {
    if (!_fsReady) return;
    if (!LittleFS.exists(LOG_FILE_PATH)) {
        File f = LittleFS.open(LOG_FILE_PATH, FILE_WRITE);
        if (f) {
            f.println("timestamp,athlete_id,heart_rate,spo2,temperature,humidity,risk_level,sensor_status,battery_level");
            f.close();
        }
    }
}

void DataLogger::formatCsvRow(const SystemTelemetry& t, char* buf, size_t len) const {
    snprintf(buf, len,
             "%lu,%s,%.1f,%.1f,%.2f,%.2f,%s,%s,%u",
             (unsigned long)t.timestampMs,
             t.athleteId,
             t.ppg.signalValid ? t.ppg.heartRateBpm : -1.0f,
             t.ppg.signalValid ? t.ppg.spo2Pct : -1.0f,
             t.env.valid ? t.env.temperatureC : -99.0f,
             t.env.valid ? t.env.humidityPct : -1.0f,
             t.risk.levelLabel,
             t.sensorStatus,
             t.battery.percentage);
}

void DataLogger::log(const SystemTelemetry& telemetry) {
    uint32_t now = millis();
    if (now - _lastLogMs < LOG_INTERVAL_MS) return;
    _lastLogMs = now;

    char row[160];
    formatCsvRow(telemetry, row, sizeof(row));
    Serial.printf("[CSV] %s\n", row);

    if (!_fsReady) return;

    // Rotate file if exceeding flash cap
    File check = LittleFS.open(LOG_FILE_PATH, FILE_READ);
    if (check) {
        size_t sz = check.size();
        check.close();
        if (sz > LOG_MAX_BYTES) {
            LittleFS.remove(LOG_FILE_PATH);
            ensureHeader();
        }
    }

    File f = LittleFS.open(LOG_FILE_PATH, FILE_APPEND);
    if (f) {
        f.println(row);
        f.close();
    }
}
