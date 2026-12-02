#include "display_manager.h"
#include "config.h"
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

static Adafruit_SSD1306 oled(OLED_WIDTH, OLED_HEIGHT, &Wire, OLED_RESET_PIN);

bool DisplayManager::init() {
    _lastRenderMs = 0;
    if (!oled.begin(SSD1306_SWITCHCAPVCC, ADDR_OLED_SSD1306)) {
        _ready = false;
        return false;
    }
    _ready = true;
    oled.clearDisplay();
    oled.setTextColor(SSD1306_WHITE);
    return true;
}

void DisplayManager::showSplash() {
    if (!_ready) return;
    oled.clearDisplay();
    oled.setTextSize(1);
    oled.setCursor(0, 12);
    oled.println("SPIDER SENSE");
    oled.setCursor(0, 28);
    oled.println("Heat-Stress Monitor");
    oled.setCursor(0, 44);
    oled.println("Initializing...");
    oled.display();
}

void DisplayManager::update(const SystemTelemetry& telemetry) {
    if (!_ready) return;
    uint32_t now = millis();
    if (now - _lastRenderMs < DISPLAY_INTERVAL_MS) return;
    _lastRenderMs = now;

    oled.clearDisplay();
    if (telemetry.risk.level == RISK_SENSOR_ERROR) {
        drawSensorError(telemetry);
    } else {
        drawMainScreen(telemetry);
    }
    oled.display();
}

void DisplayManager::drawSensorError(const SystemTelemetry& t) {
    oled.setTextSize(1);
    oled.setCursor(0, 0);
    oled.printf("SPIDER SENSE  BAT:%d%%", t.battery.percentage);
    oled.drawLine(0, 10, 127, 10, SSD1306_WHITE);

    oled.setCursor(0, 16);
    oled.println("! SENSOR / SIGNAL !");
    oled.setCursor(0, 28);
    oled.printf("STAT: %s\n", t.sensorStatus);
    oled.setCursor(0, 42);
    if (t.env.valid) {
        oled.printf("T:%.1fC  H:%.0f%%\n", t.env.temperatureC, t.env.humidityPct);
    } else {
        oled.println("ENV: DISCONNECTED");
    }
    oled.setCursor(0, 54);
    oled.println(t.risk.advice);
}

void DisplayManager::drawMainScreen(const SystemTelemetry& t) {
    oled.setTextSize(1);
    oled.setCursor(0, 0);
    oled.printf("ATHLETE SPIDER %3d%%", t.battery.percentage);
    oled.drawLine(0, 9, 127, 9, SSD1306_WHITE);

    oled.setCursor(0, 13);
    if (t.ppg.signalValid) {
        oled.printf("HR:  %3.0f BPM", t.ppg.heartRateBpm);
    } else {
        oled.print("HR:  --- BPM");
    }

    oled.setCursor(0, 23);
    if (t.ppg.signalValid) {
        oled.printf("SpO2: %2.0f %%", t.ppg.spo2Pct);
    } else {
        oled.print("SpO2: -- %");
    }

    oled.setCursor(0, 33);
    oled.printf("TEMP: %.1f C  HI:%.1f", t.env.temperatureC, t.risk.heatIndexC);

    oled.setCursor(0, 43);
    oled.printf("HUM:  %.0f %%", t.env.humidityPct);

    oled.drawLine(0, 52, 127, 52, SSD1306_WHITE);
    oled.setCursor(0, 55);
    if (t.battery.isLow) {
        oled.printf("RISK:%s [LOW BAT]", t.risk.levelLabel);
    } else {
        oled.printf("RISK: %s", t.risk.levelLabel);
    }
}
