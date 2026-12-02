export interface Athlete {
  athlete_id: string;
  name: string;
  age?: number | null;
  sex: string;
  sport_type: string;
  resting_hr: number;
  personal_baseline_hr?: number | null;
  heat_sensitive: boolean;
  on_beta_blocker: boolean;
  device_id?: string | null;
  is_demo: boolean;
  created_at: string;
}

export interface DeviceInfo {
  device_id: string;
  firmware_version: string;
  connection_status: string;
  battery_level: number;
  sensor_health: string;
  last_seen: string;
  is_demo: boolean;
}

export interface TelemetryRecord {
  id?: number;
  athlete_id: string;
  device_id?: string | null;
  timestamp: string;
  heart_rate?: number | null;
  spo2?: number | null;
  temperature?: number | null;
  humidity?: number | null;
  heat_index?: number | null;
  risk_level: string;
  sensor_status: string;
  battery_level: number;
  is_demo: boolean;
  advice?: string;
}

export interface AlertRecord {
  id: number;
  athlete_id: string;
  timestamp: string;
  risk_level: string;
  alert_type: string;
  sensor_status: string;
  recommended_action: string;
  acknowledged: boolean;
  is_demo: boolean;
}

export interface SystemStatus {
  status: string;
  total_athletes: number;
  active_devices: number;
  normal_athletes: number;
  warning_athletes: number;
  high_risk_alerts: number;
  demo_mode_records: number;
  real_mode_records: number;
}

const API_BASE = "/api";

export async function loginUser(username: string, password: string) {
  const form = new URLSearchParams();
  form.append("username", username);
  form.append("password", password);
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form
  });
  if (!res.ok) throw new Error("Invalid credentials");
  return res.json() as Promise<{ access_token: string; username: string; role: string }>;
}

async function authFetch<T>(path: string, token: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    }
  });
  if (!res.ok) {
    throw new Error(`API error ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getSystemStatus: (token: string) => authFetch<SystemStatus>("/system/status", token),
  getAthletes: (token: string) => authFetch<Athlete[]>("/athletes", token),
  createAthlete: (token: string, body: Partial<Athlete>) =>
    authFetch<Athlete>("/athletes", token, { method: "POST", body: JSON.stringify(body) }),
  getDevices: (token: string) => authFetch<DeviceInfo[]>("/devices", token),
  getSensorData: (token: string, athleteId: string) =>
    authFetch<TelemetryRecord[]>(`/sensor-data/${athleteId}?limit=50`, token),
  getAnalytics: (token: string, athleteId: string, range: string) =>
    authFetch<TelemetryRecord[]>(`/analytics/${athleteId}?range_window=${range}`, token),
  getAlerts: (token: string) => authFetch<AlertRecord[]>("/alerts?limit=50", token),
  acknowledgeAlert: (token: string, alertId: number) =>
    authFetch<AlertRecord>(`/alerts/${alertId}/acknowledge`, token, { method: "PATCH" }),
  forwardBleTelemetry: (token: string, body: Record<string, unknown>) =>
    authFetch<TelemetryRecord>("/ble-bridge", token, { method: "POST", body: JSON.stringify(body) }),
  exportCsvUrl: (athleteId: string) => `${API_BASE}/export/${athleteId}`
};
