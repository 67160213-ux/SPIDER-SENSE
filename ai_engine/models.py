from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class RiskState(str, Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    HIGH_RISK = "HIGH_RISK"
    SENSOR_ERROR = "SENSOR_ERROR"
    UNKNOWN = "UNKNOWN"


@dataclass
class AthleteProfile:
    athlete_id: str
    age: Optional[int] = None              # User-entered (optional; default fallback used if None)
    sex: str = "unspecified"               # "male", "female", "other", "unspecified"
    resting_hr: float = 65.0               # Measured at rest or user-entered
    baseline_hr_active: Optional[float] = None  # Personal baseline during activity
    activity_type: str = "running"         # User-entered (sport or outdoor activity)
    heat_sensitive: bool = False           # Extra-protective mode (unacclimatized/chronic risk)
    on_beta_blocker: bool = False          # Medication that blunts HR rise (rely more on HI & delta HR)


@dataclass
class RawTelemetry:
    timestamp_ms: int
    athlete_id: str
    heart_rate_bpm: Optional[float]        # Measured (MAX30102)
    spo2_pct: Optional[float]              # Estimated (MAX30102)
    temperature_c: Optional[float]         # Measured (BME280)
    humidity_pct: Optional[float]          # Measured (BME280)
    sensor_quality: int                    # 0-100 SQI
    skin_contact: bool
    bme_connected: bool
    max_connected: bool
    activity_duration_min: float = 0.0     # Calculated session duration
    motion_g: Optional[float] = None       # V2 IMU dynamic acceleration (g)
    fall_detected: bool = False            # V2 IMU fall-detection flag


@dataclass
class ProcessedFeatures:
    valid_env: bool
    valid_hr: bool
    hr_filtered_bpm: Optional[float]
    spo2_filtered_pct: Optional[float]
    temp_filtered_c: Optional[float]
    humidity_filtered_pct: Optional[float]
    relative_hr_bpm: Optional[float]       # HR - resting_hr
    hr_pct_max: Optional[float]            # HR / (220 - age)
    hr_reserve_pct: Optional[float]        # Karvonen %HRR
    hr_trend_bpm_per_min: float            # Positive = upward cardiovascular drift
    heat_index_c: Optional[float]          # NWS Heat Index (NOT WBGT)
    wet_bulb_est_c: Optional[float]        # Stull (2011) shade estimate (NOT WBGT)
    baseline_hr_delta: Optional[float]     # HR - personal baseline
    quality_notes: List[str] = field(default_factory=list)


@dataclass
class RiskResult:
    state: RiskState
    heat_index_c: Optional[float]
    wet_bulb_est_c: Optional[float]
    hr_pct_max: Optional[float]
    hr_trend_bpm_per_min: float
    reasons: List[str]
    advice: str
    emergency_override: bool = False
    hydration_due: bool = False
