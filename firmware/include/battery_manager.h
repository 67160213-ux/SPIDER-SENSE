#ifndef BATTERY_MANAGER_H
#define BATTERY_MANAGER_H

#include "types.h"

class BatteryManager {
public:
    void init();
    void update();
    BatteryData getData() const;

private:
    BatteryData _data;
    uint32_t _lastReadMs;
    float _filteredVoltage;
};

#endif // BATTERY_MANAGER_H
