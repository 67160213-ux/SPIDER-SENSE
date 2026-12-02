#include "risk_engine.h"
#include "config.h"
#include <math.h>

/**
 * NWS / Rothfusz Heat Index Regression (NOT a direct WBGT measurement).
 * Converts C -> F, computes NWS Heat Index, and converts back to C.
 */
float RiskEngine::calculateHeatIndexC(float tempC, float humidityPct) const {
    float tF = tempC * 1.8f + 32.0f;
    float rh = humidityPct;

    // Simple Steadman formula below 80 degF
    float hiF = 0.5f * (tF + 61.0f + ((tF - 68.0f) * 1.2f) + (rh * 0.094f));
    if (hiF >= 80.0f) {
        hiF = -42.379f + 2.04901523f * tF + 10.14333127f * rh
              - 0.22475541f * tF * rh - 0.00683783f * tF * tF
              - 0.05481717f * rh * rh + 0.00122874f * tF * tF * rh
              + 0.00085282f * tF * rh * rh - 0.00000199f * tF * tF * rh * rh;

        if (rh < 13.0f && tF >= 80.0f && tF <= 112.0f) {
            hiF -= ((13.0f - rh) / 4.0f) * sqrtf((17.0f - fabsf(tF - 95.0f)) / 17.0f);
        } else if (rh > 85.0f && tF >= 80.0f && tF <= 87.0f) {
            hiF += ((rh - 85.0f) / 10.0f) * ((87.0f - tF) / 5.0f);
        }
    }
    return (hiF - 32.0f) / 1.8f;
}

RiskAssessment RiskEngine::evaluate(const Max30102Data& ppg,
                                    const Bme280Data& env,
                                    uint8_t athleteAge,
                                    float restingHr) {
    RiskAssessment res;
    res.heatIndexC = 0.0f;
    res.hrPctMax = 0.0f;

    // Never report NORMAL if critical sensors are disconnected or invalid
    if (!env.connected || !env.valid || !ppg.connected) {
        res.level = RISK_SENSOR_ERROR;
        res.levelLabel = "ERR";
        res.advice = "Check sensor wiring/contact";
        return res;
    }

    res.heatIndexC = calculateHeatIndexC(env.temperatureC, env.humidityPct);

    // Tanaka (2001) HRmax formula validated across ages and sexes: 208 - 0.7 * age
    float hrMax = 208.0f - (0.7f * (float)athleteAge);
    if (hrMax < 110.0f) hrMax = 110.0f;

    // Age-stratified protective thresholds (Middle-Aged 40-59 / Youth <18 / Senior 60+)
    float hiWarn = HI_WARNING_C;
    float hiHigh = HI_HIGH_RISK_C;
    float hrWarnPct = HR_PCT_WARNING;
    float hrHighPct = HR_PCT_HIGH_RISK;

    if (ATHLETE_HEAT_SENSITIVE || athleteAge >= 60) {
        hiWarn = 28.0f; hiHigh = 36.0f;
        hrWarnPct = 0.70f; hrHighPct = 0.85f;
    } else if (athleteAge >= 40 || athleteAge < 18) {
        hiWarn = 30.0f; hiHigh = 38.0f;
        hrWarnPct = 0.75f; hrHighPct = 0.88f;
    }

    bool hrValid = ppg.skinContact && ppg.signalValid;
    if (hrValid) {
        res.hrPctMax = ppg.heartRateBpm / hrMax;
    }

    // Rule-based Hybrid Assessment (Heat Index + Cardiovascular Strain)
    bool highEnv = (res.heatIndexC >= hiHigh);
    bool warnEnv = (res.heatIndexC >= hiWarn);
    bool highHr  = hrValid && (res.hrPctMax >= hrHighPct);
    bool warnHr  = hrValid && (res.hrPctMax >= hrWarnPct || (ppg.heartRateBpm - restingHr) > 85.0f);

    if (highEnv || (warnEnv && highHr)) {
        res.level = RISK_HIGH;
        res.levelLabel = "HIGH";
        res.advice = "STOP! Rest in shade, cool down & assess symptoms";
    } else if (warnEnv || warnHr || !hrValid) {
        // If PPG quality is temporarily low, do not clear to NORMAL under heat
        if (!hrValid && !warnEnv) {
            res.level = RISK_SENSOR_ERROR;
            res.levelLabel = "WAIT";
            res.advice = "Adjust armband for PPG signal";
        } else {
            res.level = RISK_WARNING;
            res.levelLabel = "WARNING";
            res.advice = "Slow down, hydrate & take shade break";
        }
    } else {
        res.level = RISK_NORMAL;
        res.levelLabel = "NORMAL";
        res.advice = "Safe to continue, stay hydrated";
    }
    return res;
}
