/**
 * TEST 01: I2C Bus Scanner (GPIO 21 = SDA, GPIO 22 = SCL)
 * Expected Devices: 0x3C (OLED), 0x57 (MAX30102), 0x76 (BME280)
 */
#include <Arduino.h>
#include <Wire.h>

void setup() {
    Serial.begin(115200);
    delay(1000);
    Wire.begin(21, 22);
    Serial.println("\n=== SPIDER SENSE: I2C SCANNER ===");
}

void loop() {
    byte count = 0;
    Serial.println("Scanning I2C bus (0x01 - 0x7E)...");
    for (byte addr = 1; addr < 127; addr++) {
        Wire.beginTransmission(addr);
        byte err = Wire.endTransmission();
        if (err == 0) {
            Serial.printf("  [FOUND] 0x%02X", addr);
            if (addr == 0x3C) Serial.print(" (SSD1306 OLED)");
            else if (addr == 0x57) Serial.print(" (MAX30102 PPG)");
            else if (addr == 0x76 || addr == 0x77) Serial.print(" (BME280 ENV)");
            Serial.println();
            count++;
        }
    }
    Serial.printf("Total I2C devices found: %d\n\n", count);
    delay(3000);
}
