#include "battery_manager.h"
#include "config.h"

void BatteryManager::init() {
    analogReadResolution(12);
    analogSetPinAttenuation(PIN_BATTERY_ADC, ADC_11db);
    _lastReadMs = 0;
    _filteredVoltage = 3.7f;
    _data.voltageV = 3.7f;
    _data.percentage = 50;
    _data.isLow = false;
}

void BatteryManager::update() {
    uint32_t now = millis();
    if (_lastReadMs != 0 && (now - _lastReadMs < 2000)) {
        return;
    }
    _lastReadMs = now;

    // 16-sample averaging to reduce ADC noise
    uint32_t sum = 0;
    for (int i = 0; i < 16; i++) {
        sum += analogRead(PIN_BATTERY_ADC);
    }
    float avgCounts = (float)sum / 16.0f;
    float pinMv = (avgCounts / BAT_ADC_MAX_COUNTS) * BAT_ADC_REF_MV;
    float batMv = pinMv * BAT_DIVIDER_RATIO;
    float batV = batMv / 1000.0f;

    _filteredVoltage = 0.8f * _filteredVoltage + 0.2f * batV;
    _data.voltageV = _filteredVoltage;

    float pct = ((_filteredVoltage * 1000.0f) - BAT_EMPTY_MV) / (BAT_FULL_MV - BAT_EMPTY_MV) * 100.0f;
    if (pct > 100.0f) pct = 100.0f;
    if (pct < 0.0f) pct = 0.0f;

    _data.percentage = (uint8_t)pct;
    _data.isLow = (_data.percentage <= BAT_LOW_PCT_THRESHOLD);
}

BatteryData BatteryManager::getData() const {
    return _data;
}
