/**
 * TEST 04: OLED + RGB LED + Active Buzzer + Battery ADC Test
 */
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define PIN_R 25
#define PIN_G 26
#define PIN_B 27
#define PIN_BUZ 18
#define PIN_BAT 34

Adafruit_SSD1306 display(128, 64, &Wire, -1);

void setup() {
    Serial.begin(115200);
    Wire.begin(21, 22);
    pinMode(PIN_R, OUTPUT);
    pinMode(PIN_G, OUTPUT);
    pinMode(PIN_B, OUTPUT);
    pinMode(PIN_BUZ, OUTPUT);
    analogReadResolution(12);

    if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
        Serial.println("[ERROR] OLED 0x3C not found!");
        while (1) delay(1000);
    }
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("SPIDER SENSE");
    display.println("HW TEST: OLED OK");
    display.display();
}

void loop() {
    int raw = analogRead(PIN_BAT);
    float vbat = (raw / 4095.0f) * 3.3f * 2.0f;
    Serial.printf("ADC=%d, Vbat=%.2f V\n", raw, vbat);

    digitalWrite(PIN_R, HIGH); delay(300); digitalWrite(PIN_R, LOW);
    digitalWrite(PIN_G, HIGH); delay(300); digitalWrite(PIN_G, LOW);
    digitalWrite(PIN_B, HIGH); delay(300); digitalWrite(PIN_B, LOW);

    digitalWrite(PIN_BUZ, HIGH); delay(100); digitalWrite(PIN_BUZ, LOW);
    delay(1500);
}
