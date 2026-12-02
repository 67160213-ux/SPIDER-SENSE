from typing import Iterable, List, Optional, Tuple

from .models import AthleteProfile, ProcessedFeatures, RiskResult, RiskState


RED_FLAG_SYMPTOMS = {
    "confusion",
    "disorientation",
    "fainting",
    "unconscious",
    "seizure",
    "slurred_speech",
    "ataxia",
}


class HeatStressRiskEngine:
    """
    Rule-based Heat-Stress Assessment Engine (NWS Heat Index + ACSM Cardiovascular Strain).
    Supports all ages and sexes with age-stratified protective thresholds
    (standard adult, middle-aged 40-59, youth <18, and senior 60+ / heat-sensitive).
    Explicitly separates SENSOR_ERROR and UNKNOWN from NORMAL.
    """

    @staticmethod
    def get_thresholds(age: Optional[int], heat_sensitive: bool = False) -> Tuple[float, float, float, float, str]:
        """Returns (hi_warn_c, hi_high_c, hr_pct_warn, hr_pct_high, cohort_label)."""
        eff_age = age if age is not None else 35
        if heat_sensitive or eff_age >= 60:
            return (28.0, 36.0, 0.70, 0.85, "Senior/Heat-Sensitive")
        if eff_age >= 40 or eff_age < 18:
            return (30.0, 38.0, 0.75, 0.88, "Middle-Aged/Youth")
        return (32.0, 40.0, 0.80, 0.92, "Standard Adult")

    DRIFT_WARNING_BPM_MIN = 3.0

    def evaluate(
        self,
        features: ProcessedFeatures,
        activity_duration_min: float = 0.0,
        reported_symptoms: Iterable[str] = (),
        fall_detected: bool = False,
        profile: Optional[AthleteProfile] = None,
        sos_pressed: bool = False,
    ) -> RiskResult:
        reasons: List[str] = []

        # 0. Safety Override: SOS Button, Red-flag symptoms, or IMU Fall Detection NEVER wait for AI
        symptom_set = {s.strip().lower() for s in reported_symptoms}
        if (symptom_set & RED_FLAG_SYMPTOMS) or fall_detected or sos_pressed:
            if sos_pressed:
                reason_msg = "SOS button pressed on wearable armband"
            elif fall_detected:
                reason_msg = "IMU Fall Detection triggered (free-fall + impact)"
            else:
                reason_msg = "Red-flag neurological symptom reported (suspected Heatstroke)"
            return RiskResult(
                state=RiskState.HIGH_RISK,
                heat_index_c=features.heat_index_c,
                wet_bulb_est_c=features.wet_bulb_est_c,
                hr_pct_max=features.hr_pct_max,
                hr_trend_bpm_per_min=features.hr_trend_bpm_per_min,
                reasons=[reason_msg],
                advice="EMERGENCY: Stop activity immediately, check athlete consciousness, initiate rapid cooling if needed, and call emergency services.",
                emergency_override=True,
                hydration_due=False,
            )

        # 1. Sensor Error / Insufficient Data Check (Never default to NORMAL)
        if not features.valid_env:
            return RiskResult(
                state=RiskState.SENSOR_ERROR,
                heat_index_c=None,
                wet_bulb_est_c=None,
                hr_pct_max=features.hr_pct_max,
                hr_trend_bpm_per_min=features.hr_trend_bpm_per_min,
                reasons=features.quality_notes or ["Environmental sensor unavailable"],
                advice="Sensor Error: Environmental data missing. Do not assume safe heat conditions.",
            )

        hi_warn, hi_high, hr_warn, hr_high, cohort = self.get_thresholds(
            profile.age if profile else None,
            profile.heat_sensitive if profile else False,
        )

        if not features.valid_hr:
            # Even without HR, extreme environmental heat must still trigger WARNING/HIGH_RISK
            assert features.heat_index_c is not None
            if features.heat_index_c >= hi_high:
                return RiskResult(
                    state=RiskState.HIGH_RISK,
                    heat_index_c=features.heat_index_c,
                    wet_bulb_est_c=features.wet_bulb_est_c,
                    hr_pct_max=None,
                    hr_trend_bpm_per_min=0.0,
                    reasons=[f"Heat Index {features.heat_index_c:.1f}C >= {hi_high:.0f}C ({cohort}, PPG unavailable)"],
                    advice="HIGH RISK: Extreme environmental heat. Stop strenuous activity and rest in shade.",
                )
            return RiskResult(
                state=RiskState.UNKNOWN,
                heat_index_c=features.heat_index_c,
                wet_bulb_est_c=features.wet_bulb_est_c,
                hr_pct_max=None,
                hr_trend_bpm_per_min=0.0,
                reasons=features.quality_notes or ["PPG signal quality insufficient"],
                advice="Unknown Physiological State: Adjust armband for valid HR signal.",
            )

        # 2. Both Environmental and Physiological Signals are Valid
        assert features.heat_index_c is not None
        assert features.hr_pct_max is not None

        hi = features.heat_index_c
        hr_pct = features.hr_pct_max
        drift = features.hr_trend_bpm_per_min

        on_beta_blocker = profile.on_beta_blocker if profile else False
        # Beta-blocker users have blunted HRmax response: rely on Heat Index and relative HR delta (+25/+40 BPM)
        rel_hr = features.relative_hr_bpm or 0.0
        high_env = hi >= hi_high
        warn_env = hi >= hi_warn
        if on_beta_blocker:
            warn_env = hi >= (hi_warn - 1.5)
            high_env = hi >= (hi_high - 1.5)
            high_hr = hr_pct >= hr_high or rel_hr >= 40.0
            warn_hr = hr_pct >= hr_warn or rel_hr >= 25.0
        else:
            high_hr = hr_pct >= hr_high
            warn_hr = hr_pct >= hr_warn
        high_drift = (activity_duration_min >= 20.0) and (drift >= self.DRIFT_WARNING_BPM_MIN)
        hydration_due = (hi >= 30.0) and (activity_duration_min >= 15.0)

        if on_beta_blocker and (warn_env or warn_hr):
            reasons.append("Beta-blocker protective mode active (blunted HR response)")
        if hydration_due:
            reasons.append("Hydration reminder due (>= 15 min in >= 30C Heat Index)")

        if high_env:
            reasons.append(f"Heat Index {hi:.1f}C >= {hi_high:.0f}C ({cohort} Danger)")
        elif warn_env:
            reasons.append(f"Heat Index {hi:.1f}C >= {hi_warn:.0f}C ({cohort} Caution)")

        if high_hr:
            reasons.append(f"Heart Rate at {hr_pct * 100:.0f}% HRmax (>= {hr_high * 100:.0f}%)")
        elif warn_hr:
            reasons.append(f"Heart Rate at {hr_pct * 100:.0f}% HRmax (>= {hr_warn * 100:.0f}%)")

        if high_drift:
            reasons.append(f"Upward HR drift (+{drift:.1f} BPM/min)")

        # Decision Matrix
        if high_env or (warn_env and high_hr) or (high_hr and high_drift):
            return RiskResult(
                state=RiskState.HIGH_RISK,
                heat_index_c=hi,
                wet_bulb_est_c=features.wet_bulb_est_c,
                hr_pct_max=hr_pct,
                hr_trend_bpm_per_min=drift,
                reasons=reasons,
                advice="HIGH RISK: Stop activity immediately, move to shade, cool down, and monitor symptoms.",
                hydration_due=hydration_due,
            )

        if warn_env or warn_hr or high_drift:
            return RiskResult(
                state=RiskState.WARNING,
                heat_index_c=hi,
                wet_bulb_est_c=features.wet_bulb_est_c,
                hr_pct_max=hr_pct,
                hr_trend_bpm_per_min=drift,
                reasons=reasons,
                advice="WARNING: Reduce intensity, take shade breaks, and hydrate with electrolytes.",
                hydration_due=hydration_due,
            )

        return RiskResult(
            state=RiskState.NORMAL,
            heat_index_c=hi,
            wet_bulb_est_c=features.wet_bulb_est_c,
            hr_pct_max=hr_pct,
            hr_trend_bpm_per_min=drift,
            reasons=reasons or ["Heat Index and Heart Rate within safe monitoring thresholds"],
            advice="Hydration reminder: Drink water/electrolytes now." if hydration_due else "NORMAL: Continue activity and maintain regular hydration.",
            hydration_due=hydration_due,
        )
