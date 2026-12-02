"""
ESP32 Live Telemetry Simulator for ATHLETE SPIDER SENSE.
Streams clearly-tagged DEMO DATA (is_demo=True) to /api/sensor-data every 2 seconds
to demonstrate real-time WebSocket charts, Hydration reminders, and Risk Alerts.
"""

import argparse
import time
import math
import httpx


def main():
    parser = argparse.ArgumentParser(description="ESP32 Live Telemetry Simulator")
    parser.add_argument("--url", default="http://127.0.0.1:8000/api/sensor-data")
    parser.add_argument("--athlete", default="DEMO-ATH-01")
    parser.add_argument("--device-id", default="DEMO-ARM-01")
    parser.add_argument("--device-key", default="demo-key-01")
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument(
        "--mode",
        choices=["full", "normal", "stress"],
        default="full",
        help="full: normal baseline -> warning -> high risk; normal: resting/light only; stress: heat stress",
    )
    args = parser.parse_args()

    print(f"Streaming DEMO telemetry ({args.mode} mode) for {args.athlete} -> {args.url} (Ctrl+C to stop)")
    step = 0
    while True:
        phase = (step % 36) / 36.0
        wave = 0.5 * (1.0 - math.cos(2.0 * math.pi * phase))

        if args.mode == "normal":
            # Healthy resting / light walking baseline (NORMAL zone)
            hr = round(68.0 + wave * 28.0, 1)      # 68.0 - 96.0 BPM
            temp = round(25.5 + wave * 2.5, 2)     # 25.5 - 28.0 °C
            hum = round(48.0 + wave * 10.0, 1)     # 48.0 - 58.0 %
            spo2 = round(99.0 - wave * 1.0, 1)     # 99.0 - 98.0 %
        elif args.mode == "stress":
            hr = round(115.0 + wave * 58.0, 1)     # 115.0 - 173.0 BPM
            temp = round(29.0 + wave * 5.0, 2)     # 29.0 - 34.0 °C
            hum = round(56.0 + wave * 16.0, 1)     # 56.0 - 72.0 %
            spo2 = round(98.5 - wave * 1.5, 1)     # 98.5 - 97.0 %
        else:
            # Full cycle: starts from healthy normal baseline (68 BPM, 25.5C, 48%) -> peak -> recovery
            hr = round(68.0 + wave * 97.0, 1)      # 68.0 - 165.0 BPM
            temp = round(25.5 + wave * 8.0, 2)     # 25.5 - 33.5 °C
            hum = round(48.0 + wave * 22.0, 1)     # 48.0 - 70.0 %
            spo2 = round(99.0 - wave * 2.2, 1)     # 99.0 - 96.8 %

        payload = {
            "device_id": args.device_id,
            "athlete_id": args.athlete,
            "heart_rate": hr,
            "spo2": spo2,
            "temperature": temp,
            "humidity": hum,
            "sensor_status": "OK",
            "sensor_quality": 88,
            "battery_level": max(20, 92 - (step // 10)),
            "activity_duration_min": round(step * (args.interval / 60.0) + 15.0, 1),
            "is_demo": True,
        }
        try:
            r = httpx.post(
                args.url,
                headers={"X-Device-Id": args.device_id, "X-Device-Key": args.device_key},
                json=payload,
                timeout=3.0,
            )
            data = r.json()
            print(f"[{step:03d}] HR={hr} T={temp}C H={hum}% -> RISK={data.get('risk_level')} (DEMO)")
        except Exception as exc:
            print(f"[ERR] {exc}")

        step += 1
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
