import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Battery,
  Bluetooth,
  CheckCircle2,
  Cpu,
  Download,
  Droplets,
  Heart,
  LayoutDashboard,
  Menu,
  Moon,
  Radio,
  Settings,
  ShieldAlert,
  Sun,
  Thermometer,
  User,
  Volume2,
  VolumeX,
  Wifi,
  WifiOff,
  X
} from "lucide-react";
import {
  AlertRecord,
  Athlete,
  DeviceInfo,
  SystemStatus,
  TelemetryRecord,
  api,
  loginUser
} from "./services/api";
import { TelemetryChart } from "./components/TelemetryChart";
import { CircularGauge } from "./components/CircularGauge";
import { SpiderSenseLogo } from "./components/SpiderSenseLogo";

type PageKey =
  | "overview"
  | "live"
  | "profile"
  | "analytics"
  | "alerts"
  | "devices"
  | "settings";

function riskMeta(level: string, lang: "th" | "en", isLight: boolean) {
  switch (level) {
    case "NORMAL":
      return {
        badge: isLight
          ? "bg-emerald-50 text-emerald-700 border-emerald-300"
          : "bg-emerald-500/20 text-emerald-400 border-emerald-500/40",
        accent: "border-l-emerald-500",
        label: lang === "th" ? "ปกติ (NORMAL)" : "NORMAL",
        guidance:
          lang === "th"
            ? "สภาพความร้อนและชีพจรอยู่ในเกณฑ์ปลอดภัย ออกกำลังกายได้ตามปกติและจิบน้ำสม่ำเสมอ"
            : "Heat and heart rate are within safe thresholds. Continue activity and hydrate regularly."
      };
    case "WARNING":
      return {
        badge: isLight
          ? "bg-amber-50 text-amber-800 border-amber-300"
          : "bg-orange-500/20 text-orange-400 border-orange-500/40",
        accent: "border-l-amber-500",
        label: lang === "th" ? "เฝ้าระวัง (WARNING)" : "WARNING",
        guidance:
          lang === "th"
            ? "1. ลดความหนักลง  2. พักในที่ร่ม  3. จิบน้ำและเกลือแร่ทันที"
            : "1. Reduce intensity  2. Rest in shade  3. Hydrate with water & electrolytes."
      };
    case "HIGH_RISK":
      return {
        badge: isLight
          ? "bg-red-50 text-red-700 border-red-300"
          : "bg-red-500/20 text-red-400 border-red-500/40",
        accent: "border-l-red-600",
        label: lang === "th" ? "เสี่ยงสูง (HIGH RISK)" : "HIGH RISK",
        guidance:
          lang === "th"
            ? "1. หยุดกิจกรรมทันที!  2. เข้าที่ร่มและระบายความร้อนด้วยน้ำ/ผ้าเย็น  3. หากมีอาการสับสนหรือหน้ามืด โทร 1669 ทันที"
            : "1. STOP activity immediately!  2. Move to shade & cool down  3. Call emergency services if dizzy or confused."
      };
    default:
      return {
        badge: isLight
          ? "bg-slate-100 text-slate-700 border-slate-300"
          : "bg-slate-700/40 text-slate-300 border-slate-600",
        accent: "border-l-slate-400",
        label: level,
        guidance: lang === "th" ? "กำลังรอสัญญาณเซ็นเซอร์ที่สมบูรณ์" : "Waiting for valid sensor signal."
      };
  }
}

export default function App() {
  const mainRef = useRef<HTMLElement | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("ass_token"));
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin1234");
  const [authError, setAuthError] = useState("");

  const [page, setPage] = useState<PageKey>("live");
  const [mobileMenuOpen, setMobileMenuOpen] = useState<boolean>(false);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [simpleView, setSimpleView] = useState<boolean>(false);
  const [lang, setLang] = useState<"th" | "en">("th");
  const [soundEnabled, setSoundEnabled] = useState<boolean>(true);
  const [bleStatus, setBleStatus] = useState<string>("Disconnected");
  const [wsConnected, setWsConnected] = useState(false);

  const isLight = theme === "light";
  const scrollToTop = () => mainRef.current?.scrollTo({ top: 0, behavior: "smooth" });

  const playAlarmTone = () => {
    if (!soundEnabled) return;
    try {
      const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      const ctx = new Ctx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "square";
      osc.frequency.value = 880;
      gain.gain.value = 0.08;
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.25);
    } catch {
      // Ignore autoplay restriction
    }
  };

  const [sysStatus, setSysStatus] = useState<SystemStatus | null>(null);
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [devices, setDevices] = useState<DeviceInfo[]>([]);
  const [alerts, setAlerts] = useState<AlertRecord[]>([]);
  const [selectedAthleteId, setSelectedAthleteId] = useState<string>("DEMO-ATH-01");
  const [telemetry, setTelemetry] = useState<TelemetryRecord[]>([]);
  const [analyticsRange, setAnalyticsRange] = useState<string>("24h");
  const [analyticsData, setAnalyticsData] = useState<TelemetryRecord[]>([]);

  // New Athlete Form
  const [newAthId, setNewAthId] = useState("");
  const [newAthName, setNewAthName] = useState("");
  const [newAthAge, setNewAthAge] = useState("48");
  const [newAthSex, setNewAthSex] = useState("male");
  const [newAthSport, setNewAthSport] = useState("Running");
  const [newAthRhr, setNewAthRhr] = useState("65");
  const [newAthHeatSens, setNewAthHeatSens] = useState(false);
  const [newAthBetaBlocker, setNewAthBetaBlocker] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError("");
    try {
      const res = await loginUser(username, password);
      localStorage.setItem("ass_token", res.access_token);
      setToken(res.access_token);
    } catch {
      setAuthError("Invalid username or password");
    }
  };

  const loadAll = async (tk: string) => {
    try {
      const [st, aths, devs, alts] = await Promise.all([
        api.getSystemStatus(tk),
        api.getAthletes(tk),
        api.getDevices(tk),
        api.getAlerts(tk)
      ]);
      setSysStatus(st);
      setAthletes(aths);
      setDevices(devs);
      setAlerts(alts);
      if (aths.length > 0 && !aths.some((a) => a.athlete_id === selectedAthleteId)) {
        setSelectedAthleteId(aths[0].athlete_id);
      }
    } catch {
      localStorage.removeItem("ass_token");
      setToken(null);
    }
  };

  useEffect(() => {
    if (!token) return;
    loadAll(token);
  }, [token]);

  useEffect(() => {
    if (!token || !selectedAthleteId) return;
    api.getSensorData(token, selectedAthleteId).then(setTelemetry).catch(() => {});
    api.getAnalytics(token, selectedAthleteId, analyticsRange).then(setAnalyticsData).catch(() => {});
  }, [token, selectedAthleteId, analyticsRange]);

  useEffect(() => {
    if (!token) return;
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${window.location.host}/ws/live?token=${encodeURIComponent(token)}`);
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    ws.onmessage = (evt) => {
      try {
        const msg = JSON.parse(evt.data);
        if (msg.type === "TELEMETRY_UPDATE" && msg.data) {
          const rec: TelemetryRecord = msg.data;
          if (rec.risk_level === "HIGH_RISK") playAlarmTone();
          if (rec.athlete_id === selectedAthleteId) {
            setTelemetry((prev) => [rec, ...prev].slice(0, 50));
            setAnalyticsData((prev) => [...prev, rec].slice(-100));
          }
          loadAll(token);
        } else if (msg.type === "ALERT_ACK") {
          loadAll(token);
        }
      } catch {
        // ignore malformed frames
      }
    };
    return () => ws.close();
  }, [token, selectedAthleteId]);

  const selectedAthlete = useMemo(
    () => athletes.find((a) => a.athlete_id === selectedAthleteId) ?? null,
    [athletes, selectedAthleteId]
  );

  const latestRecord = telemetry[0] ?? null;
  const liveSeries = useMemo(() => [...telemetry].reverse().slice(-30), [telemetry]);

  const handleExportCsv = async () => {
    if (!token || !selectedAthleteId) return;
    const res = await fetch(api.exportCsvUrl(selectedAthleteId), {
      headers: { Authorization: `Bearer ${token}` }
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${selectedAthleteId}_telemetry.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleCreateAthlete = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !newAthId || !newAthName) return;
    await api.createAthlete(token, {
      athlete_id: newAthId,
      name: newAthName,
      age: newAthAge ? parseInt(newAthAge, 10) : null,
      sex: newAthSex,
      sport_type: newAthSport,
      resting_hr: newAthRhr ? parseFloat(newAthRhr) : 65,
      heat_sensitive: newAthHeatSens,
      on_beta_blocker: newAthBetaBlocker,
      is_demo: false
    });
    setNewAthId("");
    setNewAthName("");
    loadAll(token);
  };

  const handleConnectWebBle = async () => {
    if (!token) return;
    const nav = navigator as unknown as {
      bluetooth?: {
        requestDevice: (opts: unknown) => Promise<{
          gatt?: { connect: () => Promise<{ getPrimaryService: (u: string) => Promise<{ getCharacteristic: (u: string) => Promise<{ startNotifications: () => Promise<void>; addEventListener: (e: string, cb: (ev: Event) => void) => void }> }> }> };
        }>;
      };
    };
    if (!nav.bluetooth) {
      setBleStatus("Web Bluetooth not supported (Use Chrome/Edge)");
      return;
    }
    try {
      setBleStatus("Scanning...");
      const svcUuid = "4fafc201-1fb5-459e-8fcc-c5c9c331914b";
      const charUuid = "beb5483e-36e1-4688-b7f5-ea07361b26a8";
      const device = await nav.bluetooth.requestDevice({ filters: [{ services: [svcUuid] }] });
      const server = await device.gatt!.connect();
      const service = await server.getPrimaryService(svcUuid);
      const char = await service.getCharacteristic(charUuid);
      await char.startNotifications();
      setBleStatus("BLE Connected (Bridging to Backend)");
      char.addEventListener("characteristicvaluechanged", (ev: Event) => {
        const val = (ev.target as unknown as { value: DataView }).value;
        const text = new TextDecoder().decode(val);
        try {
          const parsed = JSON.parse(text);
          api.forwardBleTelemetry(token, parsed).catch(() => {});
        } catch {
          // ignore
        }
      });
    } catch {
      setBleStatus("BLE Cancelled / Failed");
    }
  };

  const handleAckAlert = async (alertId: number) => {
    if (!token) return;
    await api.acknowledgeAlert(token, alertId);
    loadAll(token);
  };

  const getAgeCohort = (age?: number | null, heatSensitive?: boolean) => {
    if (heatSensitive || (age !== null && age !== undefined && age >= 60)) return "Senior / Heat-Sensitive (HI Warn 28°C)";
    if (age !== null && age !== undefined && (age >= 40 || age < 18)) return "Middle-Aged / Youth (HI Warn 30°C)";
    return "Standard Adult (HI Warn 32°C)";
  };

  const pageBg = isLight ? "bg-[#F4F6FA] text-slate-900" : "bg-navy-950 text-slate-100";
  const sidebarBg = isLight ? "border-r border-slate-200/80 bg-white" : "border-r border-slate-800 bg-navy-900";
  const cardBg = isLight ? "rounded-3xl bg-white shadow-[0_4px_20px_rgba(15,23,42,0.04)] border border-slate-100" : "rounded-3xl border border-slate-800 bg-navy-900";
  const subText = isLight ? "text-slate-500" : "text-slate-400";
  const headingText = isLight ? "text-slate-900" : "text-white";
  const inputCls = isLight
    ? "rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-sky-500 focus:outline-none"
    : "rounded-xl border border-slate-700 bg-navy-950 px-3 py-2 text-sm text-white focus:border-cyan-400 focus:outline-none";

  if (!token) {
    return (
      <div className={`relative flex min-h-screen items-center justify-center overflow-hidden p-4 ${pageBg}`}>
        {/* Subtle Soft-Bento Ambient Glows */}
        <div className="pointer-events-none absolute -top-24 -left-24 h-80 w-80 rounded-full bg-sky-400/15 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 -right-24 h-80 w-80 rounded-full bg-emerald-400/15 blur-3xl" />

        <div className={`relative z-10 w-full max-w-md p-8 ${cardBg}`}>
          {/* Top Mini Controls */}
          <div className="mb-5 flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setTheme(isLight ? "dark" : "light")}
              className={`flex items-center gap-1 rounded-xl border px-2.5 py-1 text-xs font-medium ${
                isLight ? "border-slate-200 bg-slate-50 text-slate-600" : "border-slate-700 bg-navy-950 text-slate-300"
              }`}
            >
              {isLight ? <Moon className="h-3.5 w-3.5" /> : <Sun className="h-3.5 w-3.5 text-amber-400" />}
              {isLight ? "Dark" : "Light"}
            </button>
            <button
              type="button"
              onClick={() => setLang(lang === "th" ? "en" : "th")}
              className={`rounded-xl border px-2.5 py-1 text-xs font-bold text-sky-600 ${
                isLight ? "border-slate-200 bg-slate-50" : "border-slate-700 bg-navy-950"
              }`}
            >
              {lang === "th" ? "EN" : "ไทย"}
            </button>
          </div>

          <form onSubmit={handleLogin}>
            <div className="mb-6">
              <SpiderSenseLogo wordmark className="mx-auto max-w-[280px]" />
              <p className="mt-2 text-center text-xs font-medium text-sky-600">
                  {lang === "th" ? "ระบบเฝ้าระวังความร้อนและชีพจร" : "Heat-Stress & Heart Rate Monitor"}
              </p>
            </div>

            {authError && <div className="mb-4 rounded-xl bg-red-500/15 p-3 text-xs font-medium text-red-600">{authError}</div>}
            <label className={`mb-1 block text-xs font-semibold ${subText}`}>{lang === "th" ? "ชื่อผู้ใช้ (Username)" : "Username"}</label>
            <input value={username} onChange={(e) => setUsername(e.target.value)} className={`mb-4 w-full ${inputCls}`} />
            <label className={`mb-1 block text-xs font-semibold ${subText}`}>{lang === "th" ? "รหัสผ่าน (Password)" : "Password"}</label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} className={`mb-6 w-full ${inputCls}`} />
            <button
              type="submit"
              className="w-full rounded-2xl bg-gradient-to-r from-sky-600 to-emerald-500 py-3 text-sm font-bold text-white shadow-md shadow-sky-500/20 hover:opacity-95 transition"
            >
              {lang === "th" ? "เข้าสู่ระบบ Dashboard" : "Sign In to Dashboard"}
            </button>
            <p className={`mt-4 text-center text-xs ${subText}`}>Prototype default: admin / admin1234</p>
          </form>
        </div>
      </div>
    );
  }

  const navItems: { key: PageKey; label: string; icon: React.ReactNode }[] = [
    { key: "overview", label: lang === "th" ? "ภาพรวม (Overview)" : "Overview", icon: <LayoutDashboard className="h-4 w-4" /> },
    { key: "live", label: lang === "th" ? "ติดตามสด (Live)" : "Live Monitoring", icon: <Radio className="h-4 w-4" /> },
    { key: "profile", label: lang === "th" ? "ข้อมูลผู้สวมใส่" : "Athlete Profile", icon: <User className="h-4 w-4" /> },
    { key: "analytics", label: lang === "th" ? "กราฟวิเคราะห์" : "Analytics", icon: <Activity className="h-4 w-4" /> },
    { key: "alerts", label: lang === "th" ? "ประวัติแจ้งเตือน" : "Alert History", icon: <ShieldAlert className="h-4 w-4" /> },
    { key: "devices", label: lang === "th" ? "จัดการอุปกรณ์" : "Devices", icon: <Cpu className="h-4 w-4" /> },
    { key: "settings", label: lang === "th" ? "ตั้งค่า / ลงทะเบียน" : "Settings", icon: <Settings className="h-4 w-4" /> }
  ];

  const currentRisk = latestRecord ? riskMeta(latestRecord.risk_level, lang, isLight) : null;

  return (
    <div className={`flex flex-col lg:flex-row h-screen overflow-hidden ${pageBg}`}>
      {/* Mobile & iPad Mini (<= 1023px) Top Bar */}
      <div className={`lg:hidden relative z-50 flex items-center justify-between px-4 py-3 border-b ${isLight ? "bg-white border-slate-200" : "bg-navy-900 border-slate-800"}`}>
        <button type="button" onClick={scrollToTop} className="flex items-center gap-2" aria-label="กลับไปด้านบนสุด">
          <SpiderSenseLogo size={32} />
          <span className={`text-sm font-bold ${headingText}`}>SPIDER SENSE</span>
        </button>
        <div className="flex items-center gap-2">
          <span className={`text-[11px] font-semibold ${wsConnected ? "text-emerald-600" : "text-amber-600"}`}>
            {wsConnected ? "● LIVE" : "○ SYNC"}
          </span>
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className={`rounded-xl p-2 ${isLight ? "bg-slate-100 text-slate-700" : "bg-slate-800 text-slate-200"}`}
            aria-label="Toggle Menu"
          >
            {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {/* Right-Aligned Dropdown Menu directly below ☰ */}
        {mobileMenuOpen && (
          <>
            <div className="fixed inset-0 z-40 bg-black/30" onClick={() => setMobileMenuOpen(false)} />
            <div
              className={`fixed top-14 right-4 z-50 w-64 max-h-[80vh] overflow-y-auto rounded-2xl border p-3 shadow-2xl ${
                isLight ? "bg-white border-slate-200" : "bg-navy-900 border-slate-700"
              }`}
            >
              <nav className="space-y-1">
                {navItems.map((item) => (
                  <button
                    key={item.key}
                    onClick={() => {
                      setPage(item.key);
                      setMobileMenuOpen(false);
                    }}
                    className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                      page === item.key
                        ? isLight
                          ? "bg-sky-50 text-sky-700 border border-sky-200"
                          : "bg-cyan-500/15 text-cyan-400 border border-cyan-500/30"
                        : isLight
                        ? "text-slate-600 hover:bg-slate-100"
                        : "text-slate-400 hover:bg-slate-800/60"
                    }`}
                  >
                    {item.icon}
                    {item.label}
                  </button>
                ))}
              </nav>
              <div className={`mt-3 border-t pt-3 ${isLight ? "border-slate-200" : "border-slate-800"}`}>
                <button
                  onClick={() => {
                    localStorage.removeItem("ass_token");
                    setToken(null);
                  }}
                  className={`w-full rounded-xl border py-2 text-xs font-medium ${
                    isLight ? "border-slate-300 text-slate-700 hover:bg-slate-100" : "border-slate-700 text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  {lang === "th" ? "ออกจากระบบ" : "Sign Out"}
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Desktop Sticky Locked Sidebar (>= 1024px) */}
      <aside className={`hidden lg:flex w-64 shrink-0 h-screen sticky top-0 p-4 flex-col justify-between overflow-y-auto ${sidebarBg}`}>
        <div>
          <button type="button" onClick={scrollToTop} className="mb-6 block px-2 text-left" aria-label="กลับไปด้านบนสุด">
            <SpiderSenseLogo wordmark className="max-w-[190px]" />
            <div className="mt-1 text-[11px] font-medium text-sky-600">Heat & Pulse Monitor</div>
          </button>

          <nav className="space-y-1">
            {navItems.map((item) => (
              <button
                key={item.key}
                onClick={() => setPage(item.key)}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  page === item.key
                    ? isLight
                      ? "bg-sky-50 text-sky-700 border border-sky-200"
                      : "bg-cyan-500/15 text-cyan-400 border border-cyan-500/30"
                    : isLight
                    ? "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    : "text-slate-400 hover:bg-slate-800/60 hover:text-slate-200"
                }`}
              >
                {item.icon}
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <div className={`space-y-3 border-t pt-4 ${isLight ? "border-slate-200" : "border-slate-800"}`}>
          <div className="flex items-center justify-between text-xs">
            <span className={subText}>WebSocket</span>
            <span className={`flex items-center gap-1 font-semibold ${wsConnected ? "text-emerald-600" : "text-amber-600"}`}>
              {wsConnected ? <Wifi className="h-3.5 w-3.5" /> : <WifiOff className="h-3.5 w-3.5" />}
              {wsConnected ? "LIVE" : "RECONNECTING"}
            </span>
          </div>
          <button
            onClick={() => {
              localStorage.removeItem("ass_token");
              setToken(null);
            }}
            className={`w-full rounded-xl border py-1.5 text-xs font-medium ${
              isLight ? "border-slate-300 text-slate-700 hover:bg-slate-100" : "border-slate-700 text-slate-300 hover:bg-slate-800"
            }`}
          >
            {lang === "th" ? "ออกจากระบบ" : "Sign Out"}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main ref={mainRef} className="flex-1 h-full p-4 pb-24 lg:p-6 lg:pb-6 overflow-y-auto">
        <header className={`mb-6 flex flex-wrap items-center justify-between gap-4 border-b pb-4 ${isLight ? "border-slate-200" : "border-slate-800"}`}>
          <div className="flex flex-wrap items-center gap-3">
            <select value={selectedAthleteId} onChange={(e) => setSelectedAthleteId(e.target.value)} className={inputCls}>
              {athletes.map((a) => (
                <option key={a.athlete_id} value={a.athlete_id}>
                  {a.name} ({a.athlete_id})
                </option>
              ))}
            </select>
            {selectedAthlete && (
              <span
                className={`rounded-full border px-3 py-1 text-xs font-bold ${
                  selectedAthlete.is_demo
                    ? isLight
                      ? "border-amber-300 bg-amber-50 text-amber-800"
                      : "border-orange-500/40 bg-orange-500/15 text-orange-300"
                    : isLight
                    ? "border-emerald-300 bg-emerald-50 text-emerald-700"
                    : "border-emerald-500/40 bg-emerald-500/15 text-emerald-300"
                }`}
              >
                {selectedAthlete.is_demo ? "DEMO DATA (Simulated)" : "REAL SENSOR DATA"}
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setSimpleView(!simpleView)}
              className={`rounded-xl border px-3 py-1.5 text-xs font-semibold ${
                simpleView
                  ? "border-sky-500 bg-sky-600 text-white"
                  : isLight
                  ? "border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
                  : "border-slate-700 bg-navy-900 text-slate-200"
              }`}
            >
              {simpleView ? (lang === "th" ? "โหมดผู้สูงอายุ/ใช้งานง่าย" : "Senior Simple View") : (lang === "th" ? "โหมดโค้ช (ละเอียด)" : "Coach View")}
            </button>
            <button
              onClick={() => setTheme(isLight ? "dark" : "light")}
              className={`flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-medium ${
                isLight ? "border-slate-300 bg-white text-slate-700 hover:bg-slate-100" : "border-slate-700 bg-navy-900 text-slate-200"
              }`}
            >
              {isLight ? <Moon className="h-3.5 w-3.5" /> : <Sun className="h-3.5 w-3.5 text-amber-400" />}
              {isLight ? "Dark" : "Light"}
            </button>
            <button
              onClick={() => setSoundEnabled(!soundEnabled)}
              className={`flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-medium ${
                isLight ? "border-slate-300 bg-white text-slate-700 hover:bg-slate-100" : "border-slate-700 bg-navy-900 text-slate-200"
              }`}
            >
              {soundEnabled ? <Volume2 className="h-3.5 w-3.5 text-sky-600" /> : <VolumeX className="h-3.5 w-3.5 text-slate-400" />}
              {soundEnabled ? (lang === "th" ? "เสียง: เปิด" : "Alarm: ON") : (lang === "th" ? "เสียง: ปิด" : "Alarm: OFF")}
            </button>
            <button
              onClick={() => setLang(lang === "th" ? "en" : "th")}
              className={`rounded-xl border px-3 py-1.5 text-xs font-bold text-sky-600 ${
                isLight ? "border-slate-300 bg-white hover:bg-slate-100" : "border-slate-700 bg-navy-900"
              }`}
            >
              {lang === "th" ? "EN" : "ไทย"}
            </button>
          </div>
        </header>

        {/* PAGE 1: OVERVIEW */}
        {page === "overview" && sysStatus && (
          <div className="space-y-6">
            <h2 className={`text-xl font-bold ${headingText}`}>{lang === "th" ? "ภาพรวมทีมและผู้ใช้งาน" : "Team Overview"}</h2>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <div className={`${cardBg} border-l-4 border-l-sky-500 p-5`}>
                <div className={`text-xs font-medium ${subText}`}>{lang === "th" ? "ผู้ใช้งานทั้งหมด" : "Total Users"}</div>
                <div className={`mt-2 font-mono tabular-nums text-3xl font-bold ${headingText}`}>{sysStatus.total_athletes}</div>
              </div>
              <div className={`${cardBg} border-l-4 border-l-cyan-500 p-5`}>
                <div className={`text-xs font-medium ${subText}`}>{lang === "th" ? "อุปกรณ์ออนไลน์" : "Active Devices"}</div>
                <div className="mt-2 font-mono tabular-nums text-3xl font-bold text-sky-600">{sysStatus.active_devices}</div>
              </div>
              <div className={`${cardBg} border-l-4 border-l-emerald-500 p-5`}>
                <div className="text-xs font-medium text-emerald-600">{lang === "th" ? "สถานะปกติ" : "Normal"}</div>
                <div className="mt-2 font-mono tabular-nums text-3xl font-bold text-emerald-600">{sysStatus.normal_athletes}</div>
              </div>
              <div className={`${cardBg} border-l-4 border-l-amber-500 p-5`}>
                <div className="text-xs font-medium text-amber-600">{lang === "th" ? "เฝ้าระวัง" : "Warning"}</div>
                <div className="mt-2 font-mono tabular-nums text-3xl font-bold text-amber-600">{sysStatus.warning_athletes}</div>
              </div>
              <div className={`${cardBg} border-l-4 border-l-red-600 p-5`}>
                <div className="text-xs font-medium text-red-600">{lang === "th" ? "เสี่ยงสูง (High Risk)" : "High Risk"}</div>
                <div className="mt-2 font-mono tabular-nums text-3xl font-bold text-red-600">{sysStatus.high_risk_alerts}</div>
              </div>
            </div>
          </div>
        )}

        {/* PAGE 2: LIVE MONITORING */}
        {page === "live" && (
          <div className="space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className={`text-xl font-bold ${headingText}`}>
                {lang === "th" ? "ติดตามสัญญาณชีพและความร้อนแบบเรียลไทม์" : "Live HealthTech Monitoring"}
              </h2>
              {latestRecord && currentRisk && (
                <span className={`inline-flex items-center gap-2 rounded-xl border px-4 py-1.5 text-sm font-bold ${currentRisk.badge}`}>
                  <AlertTriangle className="h-4 w-4" />
                  {currentRisk.label}
                </span>
              )}
            </div>

            {/* Actionable HealthTech Guidance Banner */}
            {latestRecord && currentRisk && (
              <div className={`${cardBg} border-l-4 ${currentRisk.accent} p-4 flex flex-wrap items-center justify-between gap-3`}>
                <div>
                  <div className={`text-xs font-bold uppercase tracking-wide ${subText}`}>
                    {lang === "th" ? "คำแนะนำความปลอดภัย (Clinical Guidance)" : "Safety Action Guidance"}
                  </div>
                  <div className={`mt-1 text-sm font-semibold ${headingText}`}>{currentRisk.guidance}</div>
                </div>
                <div className={`text-xs ${subText}`}>
                  {lang === "th" ? "ไม่ใช่อุปกรณ์วินิจฉัย Heatstroke ทางการแพทย์" : "Early-warning monitor only (Not medical diagnosis)"}
                </div>
              </div>
            )}

            {!latestRecord ? (
              <div className={`${cardBg} p-8 text-center ${subText}`}>
                No telemetry received yet for {selectedAthleteId}.
              </div>
            ) : simpleView ? (
              /* SENIOR / SIMPLE ACCESSIBLE VIEW */
              <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
                <div className={`${cardBg} border-l-8 ${currentRisk?.accent} p-8 flex flex-col justify-between`}>
                  <div>
                    <div className={`text-sm font-semibold ${subText}`}>{lang === "th" ? "สถานะความปลอดภัยตอนนี้" : "Current Heat Status"}</div>
                    <div className={`mt-3 text-4xl font-extrabold ${headingText}`}>{currentRisk?.label}</div>
                    <p className={`mt-3 text-base leading-relaxed ${subText}`}>{currentRisk?.guidance}</p>
                  </div>
                  <div className="mt-6 grid grid-cols-2 gap-4 text-center">
                    <div className={`rounded-xl p-4 ${isLight ? "bg-slate-50" : "bg-navy-950"}`}>
                      <div className={`text-xs ${subText}`}>Heart Rate</div>
                      <div className="mt-1 font-mono tabular-nums text-3xl font-bold text-rose-600">{latestRecord.heart_rate ?? "--"} BPM</div>
                    </div>
                    <div className={`rounded-xl p-4 ${isLight ? "bg-slate-50" : "bg-navy-950"}`}>
                      <div className={`text-xs ${subText}`}>Heat Index</div>
                      <div className="mt-1 font-mono tabular-nums text-3xl font-bold text-amber-600">{latestRecord.heat_index ?? "--"} °C</div>
                    </div>
                  </div>
                </div>
                <TelemetryChart
                  title={lang === "th" ? "แนวโน้มชีพจร (BPM)" : "Heart Rate Trend (BPM)"}
                  unit="BPM"
                  color="#e11d48"
                  data={liveSeries.map((d) => ({ label: d.timestamp, value: d.heart_rate }))}
                  thresholdValue={140}
                  thresholdLabel="Caution Ref"
                  theme={theme}
                />
              </div>
            ) : (
              /* COACH / SOFT-BENTO HEALTH TRACKER VIEW (No Human Illustration) */
              <>
                {/* Top Bento Row: 3 Circular Progress Rings + Heat Index Linear Scale */}
                <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
                  <div className={`${cardBg} p-6 lg:col-span-7 flex flex-wrap items-center justify-around gap-6`}>
                    <CircularGauge
                      value={latestRecord.heart_rate ?? 0}
                      max={190}
                      label={lang === "th" ? "ชีพจร (Heart Rate)" : "Heart Rate"}
                      sublabel="BPM"
                      unit="BPM"
                      color="#f43f5e"
                      trackColor={isLight ? "#ffe4e6" : "#1e293b"}
                    />
                    <CircularGauge
                      value={latestRecord.spo2 ?? 0}
                      max={100}
                      label={lang === "th" ? "ออกซิเจน (SpO2)" : "Blood Oxygen"}
                      sublabel="Ref ≥ 95%"
                      unit="%"
                      color="#0ea5e9"
                      trackColor={isLight ? "#e0f2fe" : "#1e293b"}
                    />
                    <CircularGauge
                      value={latestRecord.battery_level}
                      max={100}
                      label={lang === "th" ? "แบตเตอรี่ Armband" : "Armband Battery"}
                      sublabel={latestRecord.sensor_status}
                      unit="%"
                      color="#10b981"
                      trackColor={isLight ? "#d1fae5" : "#1e293b"}
                    />
                  </div>

                  {/* Right Bento Card: Heat Index Thermal Scale + Temp/Humidity */}
                  <div className={`${cardBg} p-6 lg:col-span-5 flex flex-col justify-between`}>
                    <div className="flex items-start justify-between">
                      <div>
                        <div className={`text-xs font-semibold ${subText}`}>
                          {lang === "th" ? "ดัชนีความร้อนสะสม (Heat Index)" : "Thermal Heat Index"}
                        </div>
                        <div className="mt-1 font-mono tabular-nums text-4xl font-extrabold text-amber-500">
                          {latestRecord.heat_index ?? "--"} <span className="text-lg font-semibold">°C</span>
                        </div>
                      </div>
                      <div className="rounded-2xl bg-amber-500/15 p-3 text-amber-500">
                        <Thermometer className="h-6 w-6" />
                      </div>
                    </div>

                    {/* Linear Thermal Progress Bar */}
                    <div className="my-4">
                      <div className="mb-1.5 flex justify-between text-[11px] font-medium text-slate-400">
                        <span>25°C Normal</span>
                        <span>32°C Caution</span>
                        <span>40°C+ Danger</span>
                      </div>
                      <div className={`h-3 w-full overflow-hidden rounded-full ${isLight ? "bg-slate-100" : "bg-slate-800"}`}>
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-emerald-400 via-amber-400 to-rose-500 transition-all duration-500"
                          style={{
                            width: `${Math.max(8, Math.min(100, (((latestRecord.heat_index ?? 25) - 22) / 23) * 100))}%`
                          }}
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-3 text-sm">
                      <div className={`rounded-2xl p-3 ${isLight ? "bg-slate-50" : "bg-navy-950"}`}>
                        <div className={`text-[11px] ${subText}`}>{lang === "th" ? "อุณหภูมิอากาศ" : "Ambient Temp"}</div>
                        <div className={`mt-0.5 font-mono tabular-nums font-bold ${headingText}`}>{latestRecord.temperature ?? "--"} °C</div>
                      </div>
                      <div className={`rounded-2xl p-3 ${isLight ? "bg-slate-50" : "bg-navy-950"}`}>
                        <div className={`text-[11px] ${subText}`}>{lang === "th" ? "ความชื้นสัมพัทธ์" : "Humidity"}</div>
                        <div className={`mt-0.5 font-mono tabular-nums font-bold ${headingText}`}>{latestRecord.humidity ?? "--"} %</div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Bottom Bento Row: Real-Time Live Monitor Charts */}
                <div className="space-y-3">
                  <h3 className={`text-sm font-semibold ${subText}`}>
                    {lang === "th" ? "กราฟมอนิเตอร์แบบเรียลไทม์ (อ้างอิงค่าจริงล่าสุด 30 จุด)" : "Real-Time Monitor Charts (Latest 30 Readings)"}
                  </h3>
                  <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                    <TelemetryChart title="Heart Rate (Live)" unit="BPM" color="#f43f5e" data={liveSeries.map((d) => ({ label: d.timestamp, value: d.heart_rate }))} thresholdValue={150} thresholdLabel="High Strain Ref" theme={theme} />
                    <TelemetryChart title="Heat Index (Live)" unit="°C" color="#f59e0b" data={liveSeries.map((d) => ({ label: d.timestamp, value: d.heat_index }))} thresholdValue={32} thresholdLabel="Caution 32°C" theme={theme} />
                    <TelemetryChart title="Estimated SpO2 (Live)" unit="%" color="#0ea5e9" data={liveSeries.map((d) => ({ label: d.timestamp, value: d.spo2 }))} thresholdValue={95} thresholdLabel="Min Ref 95%" theme={theme} />
                    <TelemetryChart title="Relative Humidity (Live)" unit="%" color="#10b981" data={liveSeries.map((d) => ({ label: d.timestamp, value: d.humidity }))} theme={theme} />
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {/* PAGE 3: ATHLETE PROFILE */}
        {page === "profile" && selectedAthlete && (
          <div className={`${cardBg} p-6 max-w-2xl space-y-3`}>
            <h2 className={`text-xl font-bold mb-4 ${headingText}`}>{lang === "th" ? "ข้อมูลผู้สวมใส่ / นักกีฬา" : "User / Athlete Profile"}</h2>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div><span className={subText}>ID:</span> <span className={`font-mono font-semibold ${headingText}`}>{selectedAthlete.athlete_id}</span></div>
              <div><span className={subText}>Name:</span> <span className={`font-semibold ${headingText}`}>{selectedAthlete.name}</span></div>
              <div><span className={subText}>Age:</span> <span className={headingText}>{selectedAthlete.age ?? "N/A"}</span></div>
              <div><span className={subText}>Sex / Gender:</span> <span className={`capitalize ${headingText}`}>{selectedAthlete.sex}</span></div>
              <div><span className={subText}>Activity / Sport:</span> <span className="text-sky-600 font-medium">{selectedAthlete.sport_type}</span></div>
              <div><span className={subText}>Resting HR:</span> <span className={headingText}>{selectedAthlete.resting_hr} BPM</span></div>
              <div><span className={subText}>Personal Baseline:</span> <span className={headingText}>{selectedAthlete.personal_baseline_hr ?? "N/A"} BPM</span></div>
              <div><span className={subText}>Device ID:</span> <span className={`font-mono ${headingText}`}>{selectedAthlete.device_id ?? "Unassigned"}</span></div>
              <div className="col-span-2"><span className={subText}>Heat-Stress Cohort:</span> <span className="text-emerald-600 font-semibold">{getAgeCohort(selectedAthlete.age, selectedAthlete.heat_sensitive)}</span></div>
            </div>
          </div>
        )}

        {/* PAGE 4: ANALYTICS */}
        {page === "analytics" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className={`text-xl font-bold ${headingText}`}>{lang === "th" ? "กราฟวิเคราะห์ย้อนหลัง" : "Historical Analytics"}</h2>
              <div className="flex gap-2">
                {["1h", "6h", "24h", "7d", "30d"].map((r) => (
                  <button
                    key={r}
                    onClick={() => setAnalyticsRange(r)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold ${
                      analyticsRange === r
                        ? "bg-sky-600 text-white"
                        : isLight
                        ? "bg-white text-slate-700 border border-slate-300"
                        : "bg-navy-900 text-slate-300 border border-slate-700"
                    }`}
                  >
                    {r.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>
            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              <TelemetryChart title="Heart Rate Over Time" unit="BPM" color="#e11d48" data={analyticsData.map((d) => ({ label: d.timestamp, value: d.heart_rate }))} theme={theme} />
              <TelemetryChart title="SpO2 Over Time" unit="%" color="#0284c7" data={analyticsData.map((d) => ({ label: d.timestamp, value: d.spo2 }))} theme={theme} />
              <TelemetryChart title="Temperature Over Time" unit="°C" color="#ea580c" data={analyticsData.map((d) => ({ label: d.timestamp, value: d.temperature }))} theme={theme} />
              <TelemetryChart title="Humidity Over Time" unit="%" color="#0d9488" data={analyticsData.map((d) => ({ label: d.timestamp, value: d.humidity }))} theme={theme} />
            </div>
          </div>
        )}

        {/* PAGE 5: ALERT HISTORY */}
        {page === "alerts" && (
          <div className="space-y-4">
            <h2 className={`text-xl font-bold ${headingText}`}>{lang === "th" ? "ประวัติการแจ้งเตือนความเสี่ยง" : "Alert History"}</h2>
            <div className={`overflow-x-auto ${cardBg}`}>
              <table className="w-full text-left text-sm">
                <thead className={`border-b text-xs uppercase ${isLight ? "border-slate-200 text-slate-500 bg-slate-50" : "border-slate-800 text-slate-400"}`}>
                  <tr>
                    <th className="p-3">Timestamp</th>
                    <th className="p-3">User / Athlete</th>
                    <th className="p-3">Risk Level</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Sensor</th>
                    <th className="p-3">Recommended Action</th>
                    <th className="p-3">Status / Ack</th>
                  </tr>
                </thead>
                <tbody className={`divide-y ${isLight ? "divide-slate-100" : "divide-slate-800"}`}>
                  {alerts.map((a) => {
                    const rm = riskMeta(a.risk_level, lang, isLight);
                    return (
                      <tr key={a.id} className={isLight ? "hover:bg-slate-50" : "hover:bg-slate-800/40"}>
                        <td className={`p-3 font-mono text-xs ${subText}`}>{new Date(a.timestamp).toLocaleString()}</td>
                        <td className={`p-3 font-medium ${headingText}`}>{a.athlete_id} {a.is_demo && <span className="text-[10px] text-amber-600">(DEMO)</span>}</td>
                        <td className="p-3"><span className={`rounded-lg border px-2 py-0.5 text-xs font-semibold ${rm.badge}`}>{a.risk_level}</span></td>
                        <td className={`p-3 ${subText}`}>{a.alert_type}</td>
                        <td className={`p-3 ${subText}`}>{a.sensor_status}</td>
                        <td className={`p-3 ${subText}`}>{a.recommended_action}</td>
                        <td className="p-3">
                          {a.acknowledged ? (
                            <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-600"><CheckCircle2 className="h-3.5 w-3.5" /> {lang === "th" ? "รับทราบแล้ว" : "Ack"}</span>
                          ) : (
                            <button onClick={() => handleAckAlert(a.id)} className="rounded-lg bg-sky-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-sky-500">
                              {lang === "th" ? "รับทราบเหตุ" : "Acknowledge"}
                            </button>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* PAGE 6: DEVICE MANAGEMENT */}
        {page === "devices" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className={`text-xl font-bold ${headingText}`}>{lang === "th" ? "จัดการอุปกรณ์ & Web BLE Companion" : "Device Management & Web BLE"}</h2>
              <div className="flex items-center gap-3">
                <span className={`text-xs ${subText}`}>BLE: {bleStatus}</span>
                <button onClick={handleConnectWebBle} className="flex items-center gap-2 rounded-xl bg-sky-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-sky-500">
                  <Bluetooth className="h-4 w-4" /> {lang === "th" ? "เชื่อมต่อ Armband ผ่าน BLE" : "Connect BLE Armband"}
                </button>
              </div>
            </div>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {devices.map((d) => (
                <div key={d.device_id} className={`${cardBg} p-5 space-y-2`}>
                  <div className="flex items-center justify-between">
                    <span className={`font-mono font-bold ${headingText}`}>{d.device_id}</span>
                    <span className={`text-xs font-bold ${d.connection_status === "ONLINE" ? "text-emerald-600" : subText}`}>
                      {d.connection_status}
                    </span>
                  </div>
                  <div className={`text-xs ${subText}`}>Firmware: v{d.firmware_version} | Battery: {d.battery_level}%</div>
                  <div className={`text-xs ${subText}`}>Sensor Health: {d.sensor_health}</div>
                  <div className={`text-xs ${subText}`}>Last Seen: {new Date(d.last_seen).toLocaleString()}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* PAGE 7: SETTINGS */}
        {page === "settings" && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <form onSubmit={handleCreateAthlete} className={`${cardBg} p-6 space-y-3`}>
              <h3 className={`text-lg font-bold ${headingText}`}>{lang === "th" ? "ลงทะเบียนผู้ใช้งานใหม่ (ทุกเพศทุกวัย)" : "Register User / Athlete"}</h3>
              <input placeholder="ID (e.g. ATH-001)" value={newAthId} onChange={(e) => setNewAthId(e.target.value)} className={`w-full ${inputCls}`} />
              <input placeholder="Full Name" value={newAthName} onChange={(e) => setNewAthName(e.target.value)} className={`w-full ${inputCls}`} />
              <div className="grid grid-cols-3 gap-2">
                <input type="number" min={5} max={95} placeholder="Age" value={newAthAge} onChange={(e) => setNewAthAge(e.target.value)} className={inputCls} />
                <select value={newAthSex} onChange={(e) => setNewAthSex(e.target.value)} className={inputCls}>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                  <option value="unspecified">Unspecified</option>
                </select>
                <input type="number" min={35} max={120} placeholder="Resting HR" value={newAthRhr} onChange={(e) => setNewAthRhr(e.target.value)} className={inputCls} />
              </div>
              <input placeholder="Activity / Sport (e.g. Running, Walking, Badminton)" value={newAthSport} onChange={(e) => setNewAthSport(e.target.value)} className={`w-full ${inputCls}`} />
              <label className={`flex items-center gap-2 text-xs ${subText}`}>
                <input type="checkbox" checked={newAthHeatSens} onChange={(e) => setNewAthHeatSens(e.target.checked)} />
                {lang === "th" ? "โหมดไวต่อความร้อนพิเศษ (ไม่ชินอากาศ / มีโรคประจำตัว)" : "Extra Heat-Sensitive Mode"}
              </label>
              <label className={`flex items-center gap-2 text-xs ${subText}`}>
                <input type="checkbox" checked={newAthBetaBlocker} onChange={(e) => setNewAthBetaBlocker(e.target.checked)} />
                {lang === "th" ? "ทานยาลดความดัน/หัวใจ (Beta-Blocker)" : "On Beta-Blocker Medication"}
              </label>
              <button type="submit" className="rounded-xl bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-500">
                {lang === "th" ? "บันทึกผู้ใช้งาน" : "Add User / Athlete"}
              </button>
            </form>

            <div className={`${cardBg} p-6 space-y-4`}>
              <h3 className={`text-lg font-bold ${headingText}`}>{lang === "th" ? "ส่งออกข้อมูล (CSV Export)" : "Data Export"}</h3>
              <p className={`text-xs ${subText}`}>
                {lang === "th"
                  ? `ดาวน์โหลดข้อมูลย้อนหลังของ ${selectedAthleteId} เป็นไฟล์ CSV`
                  : `Download historical telemetry for ${selectedAthleteId} as CSV`}
              </p>
              <button onClick={handleExportCsv} className="flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-500">
                <Download className="h-4 w-4" /> Export CSV
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Mobile & iPad Mini Bottom Quick-Nav Bar */}
      <nav className={`lg:hidden fixed bottom-0 left-0 right-0 z-40 grid grid-cols-4 border-t px-2 py-1.5 ${isLight ? "bg-white/95 border-slate-200 backdrop-blur" : "bg-navy-900/95 border-slate-800 backdrop-blur"}`}>
        {(["overview", "live", "alerts", "settings"] as PageKey[]).map((k) => {
          const item = navItems.find((n) => n.key === k)!;
          const active = page === k;
          return (
            <button
              key={k}
              onClick={() => setPage(k)}
              className={`flex flex-col items-center justify-center gap-0.5 rounded-xl py-1.5 text-[10px] font-medium ${
                active ? "text-sky-600 font-bold" : subText
              }`}
            >
              {item.icon}
              <span className="truncate max-w-[72px]">{item.label.split(" ")[0]}</span>
            </button>
          );
        })}
      </nav>
    </div>
  );
}
