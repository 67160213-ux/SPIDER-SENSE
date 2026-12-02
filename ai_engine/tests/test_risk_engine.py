import unittest
from ai_engine import (
    AthleteProfile,
    DataProcessor,
    HeatStressRiskEngine,
    RawTelemetry,
    RiskState,
)


class TestHeatStressEngine(unittest.TestCase):
    def setUp(self):
        self.processor = DataProcessor(window_size=5)
        self.engine = HeatStressRiskEngine()
        self.profile = AthleteProfile(
            athlete_id="ATH-001",
            age=20,                # HRmax = 200
            resting_hr=60.0,
            baseline_hr_active=145.0,
            activity_type="running",
        )

    def _make_raw(self, ts=1000, hr=130.0, spo2=98.0, temp=27.0, hum=55.0, sqi=85,
                  contact=True, bme=True, max_ok=True, dur=10.0):
        return RawTelemetry(
            timestamp_ms=ts,
            athlete_id="ATH-001",
            heart_rate_bpm=hr,
            spo2_pct=spo2,
            temperature_c=temp,
            humidity_pct=hum,
            sensor_quality=sqi,
            skin_contact=contact,
            bme_connected=bme,
            max_connected=max_ok,
            activity_duration_min=dur,
        )

    def test_heat_index_known_value(self):
        # 32C (89.6F) @ 70% RH -> NWS Heat Index ~ 40.6C (~105F)
        hi = DataProcessor.calculate_heat_index_c(32.0, 70.0)
        self.assertGreater(hi, 39.0)
        self.assertLess(hi, 42.5)

    def test_normal_state(self):
        feats = self.processor.process(self._make_raw(hr=135.0, temp=26.0, hum=50.0), self.profile)
        res = self.engine.evaluate(feats)
        self.assertEqual(res.state, RiskState.NORMAL)

    def test_warning_state_on_high_hr(self):
        feats = self.processor.process(self._make_raw(hr=165.0, temp=27.0, hum=50.0), self.profile)
        res = self.engine.evaluate(feats)
        self.assertEqual(res.state, RiskState.WARNING)

    def test_high_risk_on_extreme_heat_index(self):
        feats = self.processor.process(self._make_raw(hr=140.0, temp=34.0, hum=75.0), self.profile)
        res = self.engine.evaluate(feats)
        self.assertEqual(res.state, RiskState.HIGH_RISK)

    def test_sensor_error_when_bme_disconnected(self):
        feats = self.processor.process(self._make_raw(bme=False, temp=None, hum=None), self.profile)
        res = self.engine.evaluate(feats)
        self.assertEqual(res.state, RiskState.SENSOR_ERROR)

    def test_unknown_state_when_low_sqi(self):
        feats = self.processor.process(self._make_raw(sqi=25, temp=27.0, hum=55.0), self.profile)
        res = self.engine.evaluate(feats)
        self.assertEqual(res.state, RiskState.UNKNOWN)

    def test_outlier_hr_jump_rejected(self):
        self.processor.process(self._make_raw(ts=1000, hr=130.0), self.profile)
        feats = self.processor.process(self._make_raw(ts=2000, hr=195.0), self.profile)
        self.assertFalse(feats.valid_hr)
        self.assertTrue(any("outlier" in n.lower() for n in feats.quality_notes))

    def test_red_flag_symptom_emergency_override(self):
        feats = self.processor.process(self._make_raw(hr=120.0, temp=25.0, hum=50.0), self.profile)
        res = self.engine.evaluate(feats, reported_symptoms=["confusion"])
        self.assertEqual(res.state, RiskState.HIGH_RISK)
        self.assertTrue(res.emergency_override)

    def test_imu_fall_detection_emergency_override(self):
        feats = self.processor.process(self._make_raw(hr=120.0, temp=25.0, hum=50.0), self.profile)
        res = self.engine.evaluate(feats, fall_detected=True)
        self.assertEqual(res.state, RiskState.HIGH_RISK)
        self.assertTrue(res.emergency_override)

    def test_middle_aged_protective_thresholds(self):
        # Age 48: Tanaka HRmax = 208 - 33.6 = 174.4; HI ~ 30.8C (30C @ 55% RH) triggers WARNING
        mid_profile = AthleteProfile(athlete_id="ATH-MID", age=48, sex="female", resting_hr=66.0)
        proc = DataProcessor(window_size=5)
        feats = proc.process(self._make_raw(hr=135.0, temp=30.0, hum=55.0), mid_profile)
        res = self.engine.evaluate(feats, profile=mid_profile)
        self.assertEqual(res.state, RiskState.WARNING)

    def test_senior_heat_sensitive_high_risk(self):
        # Age 65: HI ~ 37C (31C @ 70% RH) >= 36C triggers HIGH_RISK for seniors
        sen_profile = AthleteProfile(athlete_id="ATH-SEN", age=65, sex="male", resting_hr=68.0, heat_sensitive=True)
        proc = DataProcessor(window_size=5)
        feats = proc.process(self._make_raw(hr=115.0, temp=31.0, hum=70.0), sen_profile)
        res = self.engine.evaluate(feats, profile=sen_profile)
        self.assertEqual(res.state, RiskState.HIGH_RISK)

    def test_beta_blocker_and_hydration_reminder(self):
        bb_profile = AthleteProfile(athlete_id="ATH-BB", age=52, sex="male", resting_hr=58.0, on_beta_blocker=True)
        proc = DataProcessor(window_size=5)
        # HR only 88 BPM (+30 BPM above resting), HI ~ 30.8C, duration 20 min
        feats = proc.process(self._make_raw(hr=88.0, temp=30.0, hum=55.0), bb_profile)
        res = self.engine.evaluate(feats, activity_duration_min=20.0, profile=bb_profile)
        self.assertEqual(res.state, RiskState.WARNING)
        self.assertTrue(res.hydration_due)

    def test_sos_button_emergency_override(self):
        feats = self.processor.process(self._make_raw(hr=110.0, temp=25.0, hum=50.0), self.profile)
        res = self.engine.evaluate(feats, sos_pressed=True)
        self.assertEqual(res.state, RiskState.HIGH_RISK)
        self.assertTrue(res.emergency_override)


if __name__ == "__main__":
    unittest.main()
