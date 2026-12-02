#include "bme280_manager.h"
#include "config.h"
#include <Wire.h>
#include <math.h>
#include <Adafruit_BME280.h>

static Adafruit_BME280 bmeSensor;

bool Bme280Manager::init() {
    _lastReadMs = 0;
    _lastRetryMs = millis();
    _hasFilterInit = false;
    _data.valid = false;

    if (!bmeSensor.begin(ADDR_BME280, &Wire)) {
        _data.connected = false;
        return false;
    }

    // Forced Mode minimizes self-heating on the PCB
    bmeSensor.setSampling(Adafruit_BME280::MODE_FORCED,
                          Adafruit_BME280::SAMPLING_X1,
                          Adafruit_BME280::SAMPLING_X1,
                          Adafruit_BME280::SAMPLING_X1,
                          Adafruit_BME280::FILTER_OFF);
    _data.connected = true;
    return true;
}

bool Bme280Manager::tryReconnect() {
    uint32_t now = millis();
    if (now - _lastRetryMs < SENSOR_RETRY_MS) {
        return false;
    }
    _lastRetryMs = now;
    return init();
}

void Bme280Manager::update() {
    if (!_data.connected) {
        tryReconnect();
        return;
    }

    uint32_t now = millis();
    if (now - _lastReadMs < ENV_READ_INTERVAL_MS) {
        return;
    }
    _lastReadMs = now;

    if (!bmeSensor.takeForcedMeasurement()) {
        _data.connected = false;
        _data.valid = false;
        return;
    }

    float t = bmeSensor.readTemperature();
    float h = bmeSensor.readHumidity();
    float p = bmeSensor.readPressure() / 100.0f;

    bool rangeOk = !isnan(t) && !isnan(h) &&
                   (t >= TEMP_MIN_VALID_C && t <= TEMP_MAX_VALID_C) &&
                   (h >= HUM_MIN_VALID_PCT && h <= HUM_MAX_VALID_PCT);

    if (!rangeOk) {
        _data.valid = false;
        return;
    }

    // Exponential smoothing (alpha = 0.3) to reject transient spikes
    if (!_hasFilterInit) {
        _data.temperatureC = t;
        _data.humidityPct = h;
        _data.pressureHpa = p;
        _hasFilterInit = true;
    } else {
        _data.temperatureC = 0.7f * _data.temperatureC + 0.3f * t;
        _data.humidityPct = 0.7f * _data.humidityPct + 0.3f * h;
        _data.pressureHpa = 0.7f * _data.pressureHpa + 0.3f * p;
    }
    _data.valid = true;
}

Bme280Data Bme280Manager::getData() const {
    return _data;
}

bool Bme280Manager::isConnected() const {
    return _data.connected;
}
