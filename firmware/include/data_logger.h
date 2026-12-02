#ifndef DATA_LOGGER_H
#define DATA_LOGGER_H

#include "types.h"

class DataLogger {
public:
    bool init();
    void log(const SystemTelemetry& telemetry);
    void formatCsvRow(const SystemTelemetry& t, char* buf, size_t len) const;

private:
    bool _fsReady;
    uint32_t _lastLogMs;
    void ensureHeader();
};

#endif // DATA_LOGGER_H
