#ifndef COMMUNICATION_MANAGER_H
#define COMMUNICATION_MANAGER_H

#include "types.h"

class CommunicationManager {
public:
    void init();
    void update(const SystemTelemetry& telemetry);
    bool isWifiConnected() const;
    bool isBleConnected() const;

private:
    uint32_t _lastSendMs;
    uint32_t _lastWifiRetryMs;
    bool _bleClientConnected;
    void initBle();
    void initWifi();
    String buildJsonPayload(const SystemTelemetry& t) const;
    void sendOverBle(const String& payload);
    bool sendOverWifi(const String& payload);
    void enqueueOffline(const String& payload);
    void syncOfflineQueue();
};

#endif // COMMUNICATION_MANAGER_H
