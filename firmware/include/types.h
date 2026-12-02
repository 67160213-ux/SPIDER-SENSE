#ifndef TYPES_H
#define TYPES_H

#include <Arduino.h>

enum RiskLevel {
    RISK_NORMAL = 0,
    RISK_WARNING = 1,
    RISK_HIGH = 2,
    RISK_SENSOR_ERROR = 3
};

struct Max30102Data {
    bool connected;
    bool skinContact;
    bool signalValid;
    float heartRateBpm;
    float spo2Pct;
    uint32_t irRaw;
    uint32_t redRaw;
    uint8_t sqiScore;       // 0-100 Signal Quality Index
};

struct Bme280Data {
    bool connected;
    bool valid;
    float temperatureC;
    float humidityPct;
    float pressureHpa;
};

struct ImuData {
    bool connected;
    float accelMagG;
    float dynAccelG;
    uint32_t stepCount;
    bool highMotion;
    bool fallDetected;
};

struct BatteryData {
    float voltageV;
    uint8_t percentage;
    bool isLow;
};

struct RiskAssessment {
    RiskLevel level;
    float heatIndexC;
    float hrPctMax;
    const char* levelLabel;
    const char* advice;
};

struct SystemTelemetry {
    uint32_t timestampMs;
    char athleteId[16];
    Max30102Data ppg;
    Bme280Data env;
    ImuData imu;
    BatteryData battery;
    RiskAssessment risk;
    char sensorStatus[32];
    bool wifiConnected;
    bool bleConnected;
    bool sosPressed;
    bool hydrationDue;
};

#endif // TYPES_H
