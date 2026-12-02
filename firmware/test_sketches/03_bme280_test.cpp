/**
 * TEST 03: BME280 Environmental Sensor Test (Forced Mode)
 */
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_BME280.h>

Adafruit_BME280 bme;

void setup() {
    Serial.begin(115200);
    Wire.begin(21, 22);
    if (!bme.begin(0x76, &Wire)) {
        Serial.println("[ERROR] BME280 not found at 0x76! Check SDO=GND & CSB=3V3.");
        while (1) delay(1000);
    }
    bme.setSampling(Adafruit_BME280::MODE_FORCED,
                    Adafruit_BME280::SAMPLING_X1,
                    Adafruit_BME280::SAMPLING_X1,
                    Adafruit_BME280::SAMPLING_X1,
                    Adafruit_BME280::FILTER_OFF);
    Serial.println("[OK] BME280 initialized.");
}

void loop() {
    bme.takeForcedMeasurement();
    float t = bme.readTemperature();
    float h = bme.readHumidity();
    float p = bme.readPressure() / 100.0f;
    Serial.printf("Temp=%.2f C, Humidity=%.2f %%, Pressure=%.2f hPa\n", t, h, p);
    delay(2000);
}
