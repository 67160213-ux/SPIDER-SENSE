#ifndef SENSOR_MANAGER_H
#define SENSOR_MANAGER_H

#include "types.h"
#include "max30102_manager.h"
#include "bme280_manager.h"
#include "imu_manager.h"

class SensorManager {
public:
    void init();
    void update();
    Max30102Data getPpgData() const;
    Bme280Data getEnvData() const;
    ImuData getImuData() const;
    void getSensorStatusString(char* buf, size_t len) const;
    bool areAllSensorsHealthy() const;

private:
    Max30102Manager _max30102;
    Bme280Manager _bme280;
    ImuManager _imu;
    uint32_t _lastI2cCheckMs;

    void recoverI2cBus();
};

#endif // SENSOR_MANAGER_H
