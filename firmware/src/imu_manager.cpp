#include "imu_manager.h"
#include "config.h"
#include <Wire.h>
#include <math.h>

#define MPU6050_REG_PWR_MGMT_1   0x6B
#define MPU6050_REG_ACCEL_CONFIG 0x1C
#define MPU6050_REG_ACCEL_XOUT_H 0x3B
#define MPU6050_REG_WHO_AM_I     0x75

bool ImuManager::init() {
    _data = {false, 1.0f, 0.0f, 0, false, false};
    _lastReadMs = 0;
    _lastStepMs = 0;
    _freefallStartMs = 0;
    _inFreefall = false;
    _stepArmed = true;
    _gravityLp = 1.0f;

    Wire.beginTransmission(ADDR_MPU6050);
    if (Wire.endTransmission() != 0) {
        return false;
    }

    // Wake up MPU6050
    Wire.beginTransmission(ADDR_MPU6050);
    Wire.write(MPU6050_REG_PWR_MGMT_1);
    Wire.write(0x00);
    Wire.endTransmission();

    // Set +/- 8g full-scale range (4096 LSB/g) for sports impacts
    Wire.beginTransmission(ADDR_MPU6050);
    Wire.write(MPU6050_REG_ACCEL_CONFIG);
    Wire.write(0x10);
    Wire.endTransmission();

    _data.connected = true;
    return true;
}

void ImuManager::update() {
    if (!_data.connected) return;
    uint32_t now = millis();
    if (now - _lastReadMs < IMU_SAMPLE_INTERVAL_MS) return;
    _lastReadMs = now;

    Wire.beginTransmission(ADDR_MPU6050);
    Wire.write(MPU6050_REG_ACCEL_XOUT_H);
    if (Wire.endTransmission(false) != 0) {
        _data.connected = false;
        return;
    }

    if (Wire.requestFrom((uint8_t)ADDR_MPU6050, (uint8_t)6) != 6) {
        _data.connected = false;
        return;
    }

    int16_t rawX = (Wire.read() << 8) | Wire.read();
    int16_t rawY = (Wire.read() << 8) | Wire.read();
    int16_t rawZ = (Wire.read() << 8) | Wire.read();

    float ax = rawX / 4096.0f;
    float ay = rawY / 4096.0f;
    float az = rawZ / 4096.0f;

    float mag = sqrtf(ax * ax + ay * ay + az * az);
    _gravityLp = 0.92f * _gravityLp + 0.08f * mag;
    float dyn = fabsf(mag - _gravityLp);

    _data.accelMagG = mag;
    _data.dynAccelG = dyn;
    _data.highMotion = (dyn >= IMU_HIGH_MOTION_DYN_G);

    // Step counter with 280 ms refractory window
    if (_stepArmed && dyn >= IMU_STEP_THRESHOLD_G && (now - _lastStepMs) > 280) {
        _data.stepCount++;
        _lastStepMs = now;
        _stepArmed = false;
    } else if (dyn < (IMU_STEP_THRESHOLD_G * 0.5f)) {
        _stepArmed = true;
    }

    // Two-stage Fall Detection (Free-fall -> Impact)
    if (mag <= IMU_FALL_FREEFALL_G) {
        _inFreefall = true;
        _freefallStartMs = now;
    } else if (_inFreefall) {
        if ((now - _freefallStartMs) <= IMU_FALL_WINDOW_MS) {
            if (mag >= IMU_FALL_IMPACT_G) {
                _data.fallDetected = true;
                _inFreefall = false;
            }
        } else {
            _inFreefall = false;
        }
    }
}

ImuData ImuManager::getData() const {
    return _data;
}

bool ImuManager::isConnected() const {
    return _data.connected;
}

void ImuManager::clearFallFlag() {
    _data.fallDetected = false;
}
