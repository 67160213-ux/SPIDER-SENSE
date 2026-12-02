#ifndef ALERT_MANAGER_H
#define ALERT_MANAGER_H

#include "types.h"

class AlertManager {
public:
    void init();
    void update(RiskLevel level, bool batteryLow);
    void triggerHydrationChime();

private:
    uint32_t _lastToggleMs;
    uint32_t _hydrationChimeEndMs;
    bool _blinkState;
    void setRgb(uint8_t r, uint8_t g, uint8_t b);
    void setBuzzer(bool on);
};

#endif // ALERT_MANAGER_H
