#include "communication_manager.h"
#include "config.h"
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <LittleFS.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

static BLEServer* pBleServer = nullptr;
static BLECharacteristic* pTxChar = nullptr;
static bool* gBleConnectedPtr = nullptr;

class BleServerCallbacks : public BLEServerCallbacks {
    void onConnect(BLEServer* pServer) override {
        if (gBleConnectedPtr) *gBleConnectedPtr = true;
    }
    void onDisconnect(BLEServer* pServer) override {
        if (gBleConnectedPtr) *gBleConnectedPtr = false;
        pServer->startAdvertising();
    }
};

void CommunicationManager::init() {
    _lastSendMs = 0;
    _lastWifiRetryMs = 0;
    _bleClientConnected = false;
    gBleConnectedPtr = &_bleClientConnected;

    initBle();
    initWifi();
}

void CommunicationManager::initBle() {
    BLEDevice::init(BLE_DEVICE_NAME);
    pBleServer = BLEDevice::createServer();
    pBleServer->setCallbacks(new BleServerCallbacks());

    BLEService* pService = pBleServer->createService(BLE_SERVICE_UUID);
    pTxChar = pService->createCharacteristic(
        BLE_CHAR_TX_UUID,
        BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY
    );
    pTxChar->addDescriptor(new BLE2902());
    pService->start();

    BLEAdvertising* pAdv = BLEDevice::getAdvertising();
    pAdv->addServiceUUID(BLE_SERVICE_UUID);
    pAdv->setScanResponse(true);
    BLEDevice::startAdvertising();
    Serial.println("[BLE] Advertising started.");
}

void CommunicationManager::initWifi() {
    if (strcmp(WIFI_SSID, "YOUR_WIFI_SSID") == 0) {
        Serial.println("[WIFI] Placeholder SSID detected; skipping Wi-Fi connect.");
        return;
    }
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    Serial.printf("[WIFI] Connecting to %s...\n", WIFI_SSID);
}

bool CommunicationManager::isWifiConnected() const {
    return WiFi.status() == WL_CONNECTED;
}

bool CommunicationManager::isBleConnected() const {
    return _bleClientConnected;
}

String CommunicationManager::buildJsonPayload(const SystemTelemetry& t) const {
    JsonDocument doc;
    doc["timestamp"] = t.timestampMs;
    doc["device_id"] = DEVICE_ID;
    doc["athlete_id"] = t.athleteId;
    doc["heart_rate"] = t.ppg.signalValid ? t.ppg.heartRateBpm : -1;
    doc["spo2"] = t.ppg.signalValid ? t.ppg.spo2Pct : -1;
    doc["temperature"] = t.env.valid ? t.env.temperatureC : -99;
    doc["humidity"] = t.env.valid ? t.env.humidityPct : -1;
    doc["heat_index"] = t.risk.heatIndexC;
    doc["risk_level"] = t.risk.levelLabel;
    doc["sensor_status"] = t.sensorStatus;
    doc["battery_level"] = t.battery.percentage;
    doc["motion_g"] = t.imu.connected ? t.imu.dynAccelG : 0.0f;
    doc["steps"] = t.imu.connected ? t.imu.stepCount : 0;
    doc["fall_detected"] = t.imu.connected ? t.imu.fallDetected : false;
    doc["sos_pressed"] = t.sosPressed;
    doc["hydration_due"] = t.hydrationDue;

    String out;
    serializeJson(doc, out);
    return out;
}

void CommunicationManager::sendOverBle(const String& payload) {
    if (_bleClientConnected && pTxChar != nullptr) {
        pTxChar->setValue(payload.c_str());
        pTxChar->notify();
    }
}

bool CommunicationManager::sendOverWifi(const String& payload) {
    if (!isWifiConnected()) return false;
    HTTPClient http;
    http.setTimeout(1500);
    bool ok = false;
    if (http.begin(DASHBOARD_API_URL)) {
        http.addHeader("Content-Type", "application/json");
        http.addHeader("X-Device-Id", DEVICE_ID);
        http.addHeader("X-Device-Key", DEVICE_API_KEY);
        int code = http.POST(payload);
        ok = (code >= 200 && code < 300);
        if (!ok) {
            Serial.printf("[WIFI] HTTP POST failed (%d): %s\n", code, http.errorToString(code).c_str());
        }
        http.end();
    }
    return ok;
}

void CommunicationManager::enqueueOffline(const String& payload) {
    if (!LittleFS.begin(true)) return;
    File check = LittleFS.open(OFFLINE_QUEUE_PATH, FILE_READ);
    if (check) {
        size_t sz = check.size();
        check.close();
        if (sz > OFFLINE_QUEUE_MAX_BYTES) return; // Protect flash
    }
    File f = LittleFS.open(OFFLINE_QUEUE_PATH, FILE_APPEND);
    if (f) {
        f.println(payload);
        f.close();
    }
}

void CommunicationManager::syncOfflineQueue() {
    if (!isWifiConnected() || !LittleFS.exists(OFFLINE_QUEUE_PATH)) return;
    File f = LittleFS.open(OFFLINE_QUEUE_PATH, FILE_READ);
    if (!f) return;

    String remaining = "";
    uint8_t sentCount = 0;
    while (f.available()) {
        String line = f.readStringUntil('\n');
        line.trim();
        if (line.length() == 0) continue;
        if (sentCount < 5 && sendOverWifi(line)) {
            sentCount++;
        } else {
            remaining += line + "\n";
        }
    }
    f.close();

    if (remaining.length() == 0) {
        LittleFS.remove(OFFLINE_QUEUE_PATH);
    } else if (sentCount > 0) {
        File w = LittleFS.open(OFFLINE_QUEUE_PATH, FILE_WRITE);
        if (w) {
            w.print(remaining);
            w.close();
        }
    }
}

void CommunicationManager::update(const SystemTelemetry& telemetry) {
    uint32_t now = millis();

    // Non-blocking Wi-Fi reconnect
    if (!isWifiConnected() && strcmp(WIFI_SSID, "YOUR_WIFI_SSID") != 0) {
        if (now - _lastWifiRetryMs >= WIFI_RECONNECT_MS) {
            _lastWifiRetryMs = now;
            WiFi.reconnect();
        }
    }

    if (now - _lastSendMs < TELEMETRY_INTERVAL_MS) return;
    _lastSendMs = now;

    // Drain any buffered offline telemetry when Wi-Fi is back
    syncOfflineQueue();

    String json = buildJsonPayload(telemetry);
    sendOverBle(json);
    if (!sendOverWifi(json) && strcmp(WIFI_SSID, "YOUR_WIFI_SSID") != 0) {
        enqueueOffline(json);
    }
}
