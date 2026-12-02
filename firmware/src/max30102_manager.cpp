#include "max30102_manager.h"
#include "config.h"
#include <Wire.h>
#include <math.h>
#include "MAX30105.h"

static MAX30105 maxSensor;

bool Max30102Manager::init() {
    pinMode(PIN_MAX30102_INT, INPUT_PULLUP);
    resetSignalState();
    _lastRetryMs = millis();

    if (!maxSensor.begin(Wire, I2C_CLOCK_HZ)) {
        _data.connected = false;
        return false;
    }

    // LED Brightness=0x24 (~7mA), SampleAvg=4, Mode=Red+IR(2), SampleRate=100Hz, PulseWidth=411us, ADC=4096
    maxSensor.setup(0x24, 4, 2, 100, 411, 4096);
    maxSensor.clearFIFO();
    _data.connected = true;
    return true;
}

void Max30102Manager::resetSignalState() {
    _data.skinContact = false;
    _data.signalValid = false;
    _data.heartRateBpm = 0.0f;
    _data.spo2Pct = 0.0f;
    _data.irRaw = 0;
    _data.redRaw = 0;
    _data.sqiScore = 0;
    _lastBeatMs = 0;
    _irDc = 0.0f;
    _redDc = 0.0f;
    _prevAc = 0.0f;
    _prevPrevAc = 0.0f;
    _acPeakPos = 0.0f;
    _acPeakNeg = 0.0f;
    _redAcPeakPos = 0.0f;
    _redAcPeakNeg = 0.0f;
    _hrIdx = 0;
    _hrCount = 0;
    _avgAcAmplitude = 0.0f;
    _highMotion = false;
    for (int i = 0; i < 4; i++) _hrBuffer[i] = 0.0f;
}

void Max30102Manager::setHighMotion(bool highMotion) {
    _highMotion = highMotion;
}

bool Max30102Manager::tryReconnect() {
    uint32_t now = millis();
    if (now - _lastRetryMs < SENSOR_RETRY_MS) {
        return false;
    }
    _lastRetryMs = now;
    return init();
}

void Max30102Manager::update() {
    if (!_data.connected) {
        tryReconnect();
        return;
    }

    // Verify I2C presence
    Wire.beginTransmission(ADDR_MAX30102);
    if (Wire.endTransmission() != 0) {
        _data.connected = false;
        resetSignalState();
        return;
    }

    maxSensor.check();
    uint8_t samplesRead = 0;
    while (maxSensor.available() && samplesRead < 16) {
        uint32_t red = maxSensor.getFIFORed();
        uint32_t ir = maxSensor.getFIFOIR();
        maxSensor.nextSample();
        processSample(ir, red);
        samplesRead++;
    }

    // Invalidate stale beat if no beat detected for > 3 seconds
    if (_data.skinContact && _lastBeatMs > 0 && (millis() - _lastBeatMs > 3000)) {
        _data.signalValid = false;
        _data.sqiScore = 10;
    }
}

void Max30102Manager::processSample(uint32_t ir, uint32_t red) {
    _data.irRaw = ir;
    _data.redRaw = red;

    if (ir < IR_CONTACT_THRESHOLD) {
        resetSignalState();
        return;
    }
    _data.skinContact = true;

    // Exponential DC removal (alpha = 0.95)
    if (_irDc == 0.0f) {
        _irDc = (float)ir;
        _redDc = (float)red;
        return;
    }
    _irDc = 0.95f * _irDc + 0.05f * (float)ir;
    _redDc = 0.95f * _redDc + 0.05f * (float)red;

    float irAc = (float)ir - _irDc;
    float redAc = (float)red - _redDc;

    // Track peak-to-peak AC for SpO2 Ratio-of-Ratios & motion artifact check
    if (irAc > _acPeakPos) _acPeakPos = irAc;
    if (irAc < _acPeakNeg) _acPeakNeg = irAc;
    if (redAc > _redAcPeakPos) _redAcPeakPos = redAc;
    if (redAc < _redAcPeakNeg) _redAcPeakNeg = redAc;

    // Peak detection on IR AC waveform (local maximum)
    bool isPeak = (_prevAc > _prevPrevAc) && (_prevAc > irAc) && (_prevAc > PPG_AC_MIN_THRESHOLD);
    if (isPeak) {
        uint32_t now = millis();
        float acAmp = _acPeakPos - _acPeakNeg;
        float redAcAmp = _redAcPeakPos - _redAcPeakNeg;

        // Motion Artifact Rejection: reject sudden huge spikes OR IMU-flagged high motion
        bool motionArtifact = _highMotion;
        if (_avgAcAmplitude > 0.0f && acAmp > (_avgAcAmplitude * PPG_MOTION_SPIKE_RATIO)) {
            motionArtifact = true;
        }

        if (_lastBeatMs > 0 && !motionArtifact) {
            uint32_t deltaMs = now - _lastBeatMs;
            if (deltaMs >= 272 && deltaMs <= 1500) { // 40 - 220 BPM
                float instantBpm = 60000.0f / (float)deltaMs;
                _hrBuffer[_hrIdx] = instantBpm;
                _hrIdx = (_hrIdx + 1) % 4;
                if (_hrCount < 4) _hrCount++;

                float sum = 0.0f;
                for (uint8_t i = 0; i < _hrCount; i++) sum += _hrBuffer[i];
                float avgBpm = sum / (float)_hrCount;

                // Update running AC baseline
                _avgAcAmplitude = (_avgAcAmplitude == 0.0f) ? acAmp : (0.8f * _avgAcAmplitude + 0.2f * acAmp);

                // Estimate SpO2 via Ratio-of-Ratios: R = (ACred/DCred) / (ACir/DCir)
                if (_redDc > 0.0f && _irDc > 0.0f && acAmp > 0.0f) {
                    float ratio = (redAcAmp / _redDc) / (acAmp / _irDc);
                    float estSpo2 = 110.0f - 25.0f * ratio;
                    if (estSpo2 > SPO2_MAX_VALID_PCT) estSpo2 = SPO2_MAX_VALID_PCT;
                    if (estSpo2 < SPO2_MIN_VALID_PCT) estSpo2 = SPO2_MIN_VALID_PCT;

                    if (_hrCount >= 3 && avgBpm >= HR_MIN_VALID_BPM && avgBpm <= HR_MAX_VALID_BPM) {
                        _data.heartRateBpm = avgBpm;
                        _data.spo2Pct = estSpo2;
                        _data.signalValid = true;
                        _data.sqiScore = 85;
                    }
                }
            } else if (deltaMs > 1500) {
                _data.signalValid = false;
                _data.sqiScore = 30;
            }
        } else if (motionArtifact) {
            _data.signalValid = false;
            _data.sqiScore = 20;
        }

        if (!motionArtifact) {
            _lastBeatMs = now;
        }
        // Reset peak trackers for next cardiac cycle
        _acPeakPos = 0.0f;
        _acPeakNeg = 0.0f;
        _redAcPeakPos = 0.0f;
        _redAcPeakNeg = 0.0f;
    }

    _prevPrevAc = _prevAc;
    _prevAc = irAc;
}

Max30102Data Max30102Manager::getData() const {
    return _data;
}

bool Max30102Manager::isConnected() const {
    return _data.connected;
}
