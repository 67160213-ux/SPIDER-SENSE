/**
 * TEST 02: MAX30102 PPG & Skin Contact Test
 */
#include <Arduino.h>
#include <Wire.h>
#include "MAX30105.h"

MAX30105 particleSensor;

void setup() {
    Serial.begin(115200);
    Wire.begin(21, 22);
    if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
        Serial.println("[ERROR] MAX30102 not found. Check wiring & 3.3V pull-ups!");
        while (1) delay(1000);
    }
    particleSensor.setup(0x1F, 4, 2, 100, 411, 4096);
    Serial.println("[OK] MAX30102 initialized. Place on upper arm or finger.");
}

void loop() {
    uint32_t ir = particleSensor.getIR();
    uint32_t red = particleSensor.getRed();
    Serial.printf("IR=%lu, RED=%lu, Contact=%s\n",
                  (unsigned long)ir,
                  (unsigned long)red,
                  (ir >= 35000) ? "YES" : "NO");
    delay(100);
}
