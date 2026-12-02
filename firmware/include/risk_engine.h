#ifndef RISK_ENGINE_H
#define RISK_ENGINE_H

#include "types.h"

class RiskEngine {
public:
    RiskAssessment evaluate(const Max30102Data& ppg,
                            const Bme280Data& env,
                            uint8_t athleteAge,
                            float restingHr);
    float calculateHeatIndexC(float tempC, float humidityPct) const;
};

#endif // RISK_ENGINE_H
