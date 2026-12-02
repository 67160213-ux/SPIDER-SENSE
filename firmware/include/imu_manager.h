#ifndef IMU_MANAGER_H
#define IMU_MANAGER_H

#include "types.h"

class ImuManager {
public:
    bool init();
    void update();
    ImuData getData() const;
    bool isConnected() const;
    void clearFallFlag();

private:
    ImuData _data;
    uint32_t _lastReadMs;
    uint32_t _lastStepMs;
    uint32_t _freefallStartMs;
    bool _inFreefall;
    bool _stepArmed;
    float _gravityLp;
};

#endif // IMU_MANAGER_H
