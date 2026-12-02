#ifndef DISPLAY_MANAGER_H
#define DISPLAY_MANAGER_H

#include "types.h"

class DisplayManager {
public:
    bool init();
    void showSplash();
    void update(const SystemTelemetry& telemetry);

private:
    bool _ready;
    uint32_t _lastRenderMs;
    void drawSensorError(const SystemTelemetry& telemetry);
    void drawMainScreen(const SystemTelemetry& telemetry);
};

#endif // DISPLAY_MANAGER_H
