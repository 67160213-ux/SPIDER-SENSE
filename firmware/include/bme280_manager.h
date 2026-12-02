#ifndef BME280_MANAGER_H
#define BME280_MANAGER_H

#include "types.h"

class Bme280Manager {
public:
    bool init();
    void update();
    Bme280Data getData() const;
    bool isConnected() const;
    bool tryReconnect();

private:
    Bme280Data _data;
    uint32_t _lastReadMs;
    uint32_t _lastRetryMs;
    bool _hasFilterInit;
};

#endif // BME280_MANAGER_H
