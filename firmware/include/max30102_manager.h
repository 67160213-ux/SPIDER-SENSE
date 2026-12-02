#ifndef MAX30102_MANAGER_H
#define MAX30102_MANAGER_H

#include "types.h"

class Max30102Manager {
public:
    bool init();
    void update();
    void setHighMotion(bool highMotion);
    Max30102Data getData() const;
    bool isConnected() const;
    bool tryReconnect();

private:
    Max30102Data _data;
    uint32_t _lastBeatMs;
    uint32_t _lastRetryMs;
    float _irDc;
    float _redDc;
    float _prevAc;
    float _prevPrevAc;
    float _acPeakPos;
    float _acPeakNeg;
    float _redAcPeakPos;
    float _redAcPeakNeg;
    float _hrBuffer[4];
    uint8_t _hrIdx;
    uint8_t _hrCount;
    float _avgAcAmplitude;
    bool _highMotion;

    void resetSignalState();
    void processSample(uint32_t ir, uint32_t red);
};

#endif // MAX30102_MANAGER_H
