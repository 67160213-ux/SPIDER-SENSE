#include "sensor_manager.h"
#include "config.h"
#include <Wire.h>

void SensorManager::init() {
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
    _lastI2cCheckMs = millis();
    _max30102.init();
    _bme280.init();
    _imu.init();
}

void SensorManager::recoverI2cBus() {
    Wire.end();
    delay(10);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
}

void SensorManager::update() {
    _imu.update();
    _max30102.setHighMotion(_imu.getData().highMotion);
    _max30102.update();
    _bme280.update();

    uint32_t now = millis();
    if (!_max30102.isConnected() && !_bme280.isConnected()) {
        if (now - _lastI2cCheckMs > SENSOR_RETRY_MS) {
            _lastI2cCheckMs = now;
            recoverI2cBus();
            _max30102.init();
            _bme280.init();
        }
    }
}

Max30102Data SensorManager::getPpgData() const {
    return _max30102.getData();
}

Bme280Data SensorManager::getEnvData() const {
    return _bme280.getData();
}

ImuData SensorManager::getImuData() const {
    return _imu.getData();
}

bool SensorManager::areAllSensorsHealthy() const {
    return _max30102.isConnected() && _bme280.isConnected() && _bme280.getData().valid;
}

void SensorManager::getSensorStatusString(char* buf, size_t len) const {
    if (!_max30102.isConnected() && !_bme280.isConnected()) {
        snprintf(buf, len, "ERR_ALL_SENSORS");
    } else if (!_max30102.isConnected()) {
        snprintf(buf, len, "ERR_MAX30102");
    } else if (!_bme280.isConnected() || !_bme280.getData().valid) {
        snprintf(buf, len, "ERR_BME280");
    } else if (!_max30102.getData().skinContact) {
        snprintf(buf, len, "NO_SKIN_CONTACT");
    } else if (!_max30102.getData().signalValid) {
        snprintf(buf, len, "LOW_PPG_QUALITY");
    } else {
        snprintf(buf, len, "OK");
    }
}
