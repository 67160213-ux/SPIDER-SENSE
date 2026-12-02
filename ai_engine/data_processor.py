import math
from collections import deque
from typing import Deque, List, Optional, Tuple

from .models import AthleteProfile, ProcessedFeatures, RawTelemetry


class DataProcessor:
    """Validates, filters, and engineers physiological & environmental features."""

    def __init__(self, window_size: int = 10, max_hr_jump_per_sample: float = 25.0):
        self.window_size = window_size
        self.max_hr_jump = max_hr_jump_per_sample
        self._hr_history: Deque[Tuple[int, float]] = deque(maxlen=window_size)
        self._temp_history: Deque[float] = deque(maxlen=window_size)
        self._hum_history: Deque[float] = deque(maxlen=window_size)
        self._last_valid_hr: Optional[float] = None

    @staticmethod
    def calculate_heat_index_c(temp_c: float, humidity_pct: float) -> float:
        """NWS / Rothfusz Heat Index equation (shade/light-wind). NOT WBGT."""
        t_f = temp_c * 1.8 + 32.0
        rh = max(0.0, min(100.0, humidity_pct))

        hi_f = 0.5 * (t_f + 61.0 + ((t_f - 68.0) * 1.2) + (rh * 0.094))
        if hi_f >= 80.0:
            hi_f = (
                -42.379
                + 2.04901523 * t_f
                + 10.14333127 * rh
                - 0.22475541 * t_f * rh
                - 0.00683783 * (t_f ** 2)
                - 0.05481717 * (rh ** 2)
                + 0.00122874 * (t_f ** 2) * rh
                + 0.00085282 * t_f * (rh ** 2)
                - 0.00000199 * (t_f ** 2) * (rh ** 2)
            )
            if rh < 13.0 and 80.0 <= t_f <= 112.0:
                hi_f -= ((13.0 - rh) / 4.0) * math.sqrt((17.0 - abs(t_f - 95.0)) / 17.0)
            elif rh > 85.0 and 80.0 <= t_f <= 87.0:
                hi_f += ((rh - 85.0) / 10.0) * ((87.0 - t_f) / 5.0)

        return (hi_f - 32.0) / 1.8

    @staticmethod
    def estimate_wet_bulb_stull_c(temp_c: float, humidity_pct: float) -> float:
        """
        Stull (2011) empirical psychrometric Wet-Bulb estimate from T and RH.
        Valid for standard sea-level pressure; does NOT include solar radiation or wind (NOT WBGT).
        """
        rh = max(5.0, min(99.0, humidity_pct))
        tw = (
            temp_c * math.atan(0.151977 * math.sqrt(rh + 8.313659))
            + math.atan(temp_c + rh)
            - math.atan(rh - 1.676331)
            + 0.00391838 * (rh ** 1.5) * math.atan(0.023101 * rh)
            - 4.686035
        )
        return tw

    def _compute_hr_trend_bpm_per_min(self) -> float:
        """Linear regression slope of filtered HR over the active history window."""
        n = len(self._hr_history)
        if n < 3:
            return 0.0
        t0 = self._hr_history[0][0]
        xs = [(ts - t0) / 60000.0 for ts, _ in self._hr_history]  # minutes
        ys = [hr for _, hr in self._hr_history]

        mean_x = sum(xs) / n
        mean_y = sum(ys) / n
        denom = sum((x - mean_x) ** 2 for x in xs)
        if denom < 1e-6:
            return 0.0
        num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
        return num / denom

    def process(self, raw: RawTelemetry, profile: AthleteProfile) -> ProcessedFeatures:
        notes: List[str] = []

        # 1. Environmental Validation & Moving Average
        valid_env = False
        temp_filt: Optional[float] = None
        hum_filt: Optional[float] = None
        hi_c: Optional[float] = None
        tw_c: Optional[float] = None

        if not raw.bme_connected or raw.temperature_c is None or raw.humidity_pct is None:
            notes.append("BME280 disconnected or missing values")
        elif not (-10.0 <= raw.temperature_c <= 65.0 and 0.0 <= raw.humidity_pct <= 100.0):
            notes.append("BME280 out-of-range environmental reading")
        else:
            self._temp_history.append(raw.temperature_c)
            self._hum_history.append(raw.humidity_pct)
            temp_filt = sum(self._temp_history) / len(self._temp_history)
            hum_filt = sum(self._hum_history) / len(self._hum_history)
            hi_c = self.calculate_heat_index_c(temp_filt, hum_filt)
            tw_c = self.estimate_wet_bulb_stull_c(temp_filt, hum_filt)
            valid_env = True

        # 2. Physiological Validation, Outlier Detection & SQI Check
        valid_hr = False
        hr_filt: Optional[float] = None
        spo2_filt: Optional[float] = None

        if not raw.max_connected:
            notes.append("MAX30102 disconnected")
        elif not raw.skin_contact:
            notes.append("No skin contact detected")
        elif raw.sensor_quality < 60:
            notes.append(f"Low PPG signal quality (SQI={raw.sensor_quality})")
        elif raw.heart_rate_bpm is None or not (35.0 <= raw.heart_rate_bpm <= 230.0):
            notes.append("Invalid or missing HR value")
        elif self._last_valid_hr is not None and abs(raw.heart_rate_bpm - self._last_valid_hr) > self.max_hr_jump:
            notes.append(f"HR outlier rejected (jump > {self.max_hr_jump} BPM)")
        else:
            self._last_valid_hr = raw.heart_rate_bpm
            self._hr_history.append((raw.timestamp_ms, raw.heart_rate_bpm))
            hr_filt = sum(hr for _, hr in self._hr_history) / len(self._hr_history)
            if raw.spo2_pct is not None and 70.0 <= raw.spo2_pct <= 100.0:
                spo2_filt = raw.spo2_pct
            valid_hr = True

        # 3. Feature Engineering (Tanaka 2001 HRmax: 208 - 0.7 * age, validated across ages & sexes)
        age = profile.age if profile.age is not None else 35
        hr_max = max(110.0, 208.0 - 0.7 * float(age))

        rel_hr = (hr_filt - profile.resting_hr) if hr_filt is not None else None
        hr_pct_max = (hr_filt / hr_max) if hr_filt is not None else None
        hr_reserve_pct = None
        if hr_filt is not None and hr_max > profile.resting_hr:
            hr_reserve_pct = (hr_filt - profile.resting_hr) / (hr_max - profile.resting_hr)

        baseline_delta = None
        if hr_filt is not None and profile.baseline_hr_active is not None:
            baseline_delta = hr_filt - profile.baseline_hr_active

        hr_trend = self._compute_hr_trend_bpm_per_min()

        return ProcessedFeatures(
            valid_env=valid_env,
            valid_hr=valid_hr,
            hr_filtered_bpm=hr_filt,
            spo2_filtered_pct=spo2_filt,
            temp_filtered_c=temp_filt,
            humidity_filtered_pct=hum_filt,
            relative_hr_bpm=rel_hr,
            hr_pct_max=hr_pct_max,
            hr_reserve_pct=hr_reserve_pct,
            hr_trend_bpm_per_min=hr_trend,
            heat_index_c=hi_c,
            wet_bulb_est_c=tw_c,
            baseline_hr_delta=baseline_delta,
            quality_notes=notes,
        )
