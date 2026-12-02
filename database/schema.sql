-- ATHLETE SPIDER SENSE Database Schema (SQLite / PostgreSQL Reference)
-- Data Retention Policy: Keep raw 1-2s telemetry for 90 days; archive aggregated hourly summaries.

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(64) UNIQUE NOT NULL,
    full_name VARCHAR(128) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'coach',
    password_hash VARCHAR(256) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS devices (
    device_id VARCHAR(32) PRIMARY KEY,
    api_key_hash VARCHAR(256) NOT NULL,
    firmware_version VARCHAR(32) NOT NULL DEFAULT '1.0.0',
    is_demo BOOLEAN NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS device_status (
    device_id VARCHAR(32) PRIMARY KEY REFERENCES devices(device_id) ON DELETE CASCADE,
    connection_status VARCHAR(32) NOT NULL DEFAULT 'OFFLINE',
    battery_level INTEGER NOT NULL DEFAULT 0,
    sensor_health VARCHAR(64) NOT NULL DEFAULT 'UNKNOWN',
    last_seen TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS athletes (
    athlete_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    age INTEGER,
    sex VARCHAR(16) NOT NULL DEFAULT 'unspecified',
    sport_type VARCHAR(64) NOT NULL DEFAULT 'Running',
    resting_hr REAL NOT NULL DEFAULT 65.0,
    personal_baseline_hr REAL,
    heat_sensitive BOOLEAN NOT NULL DEFAULT 0,
    device_id VARCHAR(32) REFERENCES devices(device_id) ON DELETE SET NULL,
    is_demo BOOLEAN NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS activity_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id VARCHAR(32) NOT NULL REFERENCES athletes(athlete_id) ON DELETE CASCADE,
    sport_type VARCHAR(64) NOT NULL,
    start_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    is_demo BOOLEAN NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id VARCHAR(32) NOT NULL REFERENCES athletes(athlete_id) ON DELETE CASCADE,
    device_id VARCHAR(32) REFERENCES devices(device_id) ON DELETE SET NULL,
    session_id INTEGER REFERENCES activity_sessions(session_id) ON DELETE SET NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    heart_rate REAL,
    spo2 REAL,
    temperature REAL,
    humidity REAL,
    heat_index REAL,
    risk_level VARCHAR(32) NOT NULL DEFAULT 'UNKNOWN',
    sensor_status VARCHAR(64) NOT NULL DEFAULT 'OK',
    battery_level INTEGER NOT NULL DEFAULT 100,
    is_demo BOOLEAN NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS ix_sensor_data_athlete_ts ON sensor_data(athlete_id, timestamp);
CREATE INDEX IF NOT EXISTS ix_sensor_data_ts ON sensor_data(timestamp);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id VARCHAR(32) NOT NULL REFERENCES athletes(athlete_id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    risk_level VARCHAR(32) NOT NULL,
    alert_type VARCHAR(64) NOT NULL,
    sensor_status VARCHAR(64) NOT NULL,
    recommended_action TEXT NOT NULL,
    acknowledged BOOLEAN NOT NULL DEFAULT 0,
    is_demo BOOLEAN NOT NULL DEFAULT 0
);
