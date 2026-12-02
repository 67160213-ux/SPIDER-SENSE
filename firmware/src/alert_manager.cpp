#include "alert_manager.h"
#include "config.h"

#define PWM_CH_RED   0
#define PWM_CH_GREEN 1
#define PWM_CH_BLUE  2

void AlertManager::init() {
    _lastToggleMs = 0;
    _hydrationChimeEndMs = 0;
    _blinkState = false;

    pinMode(PIN_BUZZER, OUTPUT);
    digitalWrite(PIN_BUZZER, LOW);

#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    ledcAttach(PIN_RGB_RED, 5000, 8);
    ledcAttach(PIN_RGB_GREEN, 5000, 8);
    ledcAttach(PIN_RGB_BLUE, 5000, 8);
#else
    ledcSetup(PWM_CH_RED, 5000, 8);
    ledcSetup(PWM_CH_GREEN, 5000, 8);
    ledcSetup(PWM_CH_BLUE, 5000, 8);
    ledcAttachPin(PIN_RGB_RED, PWM_CH_RED);
    ledcAttachPin(PIN_RGB_GREEN, PWM_CH_GREEN);
    ledcAttachPin(PIN_RGB_BLUE, PWM_CH_BLUE);
#endif

    setRgb(0, 0, 0);
}

void AlertManager::setRgb(uint8_t r, uint8_t g, uint8_t b) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    ledcWrite(PIN_RGB_RED, r);
    ledcWrite(PIN_RGB_GREEN, g);
    ledcWrite(PIN_RGB_BLUE, b);
#else
    ledcWrite(PWM_CH_RED, r);
    ledcWrite(PWM_CH_GREEN, g);
    ledcWrite(PWM_CH_BLUE, b);
#endif
}

void AlertManager::setBuzzer(bool on) {
    digitalWrite(PIN_BUZZER, on ? HIGH : LOW);
}

void AlertManager::triggerHydrationChime() {
    _hydrationChimeEndMs = millis() + 400;
}

void AlertManager::update(RiskLevel level, bool batteryLow) {
    uint32_t now = millis();
    if (now < _hydrationChimeEndMs && level == RISK_NORMAL) {
        setRgb(0, 180, 220); // Cyan flash + short chime for hydration
        setBuzzer(((now / 120) % 2) == 0);
        return;
    }

    switch (level) {
        case RISK_NORMAL:
            if (batteryLow) {
                // Slow green/off blink if battery is low
                if (now - _lastToggleMs >= 1000) {
                    _lastToggleMs = now;
                    _blinkState = !_blinkState;
                }
                setRgb(0, _blinkState ? 180 : 20, 0);
            } else {
                setRgb(0, 180, 0);
            }
            setBuzzer(false);
            break;

        case RISK_WARNING:
            // Yellow LED + short beep every 2.5 seconds
            if (now - _lastToggleMs >= 500) {
                _lastToggleMs = now;
                _blinkState = !_blinkState;
            }
            setRgb(220, 140, 0);
            setBuzzer((now % 2500) < 150);
            break;

        case RISK_HIGH:
            // Fast blinking Red LED + urgent intermittent alarm
            if (now - _lastToggleMs >= 250) {
                _lastToggleMs = now;
                _blinkState = !_blinkState;
            }
            setRgb(_blinkState ? 255 : 0, 0, 0);
            setBuzzer(_blinkState);
            break;

        case RISK_SENSOR_ERROR:
        default:
            // Magenta blink (never show Green/NORMAL on error)
            if (now - _lastToggleMs >= 500) {
                _lastToggleMs = now;
                _blinkState = !_blinkState;
            }
            setRgb(_blinkState ? 180 : 0, 0, _blinkState ? 180 : 0);
            setBuzzer(false);
            break;
    }
}
