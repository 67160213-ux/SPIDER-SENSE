import React from "react";

interface DataPoint {
  label: string;
  value: number | null | undefined;
}

interface TelemetryChartProps {
  title: string;
  unit: string;
  color: string;
  data: DataPoint[];
  thresholdValue?: number;
  thresholdLabel?: string;
  theme?: "light" | "dark";
}

export const TelemetryChart: React.FC<TelemetryChartProps> = ({
  title,
  unit,
  color,
  data,
  thresholdValue,
  thresholdLabel,
  theme = "light"
}) => {
  const isLight = theme === "light";
  const valid = data.filter((d): d is { label: string; value: number } => typeof d.value === "number");
  const w = 540;
  const h = 165;
  const padL = 42;
  const padR = 16;
  const padT = 18;
  const padB = 26;

  const cardCls = isLight
    ? "rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
    : "rounded-2xl border border-slate-800 bg-navy-900 p-5";
  const titleCls = isLight ? "text-sm font-semibold text-slate-800" : "text-sm font-semibold text-slate-200";
  const gridStroke = isLight ? "#e2e8f0" : "#1e293b";
  const axisFill = isLight ? "#64748b" : "#94a3b8";

  if (valid.length < 2) {
    return (
      <div className={cardCls}>
        <div className="mb-2 flex items-center justify-between">
          <span className={titleCls}>{title}</span>
          <span className="text-xs text-slate-400">{unit}</span>
        </div>
        <div className="flex h-36 items-center justify-center text-xs text-slate-400">
          รอข้อมูลอย่างน้อย 2 จุดเพื่อวาดกราฟ
        </div>
      </div>
    );
  }

  const values = valid.map((d) => d.value);
  const rawMin = Math.min(...values, ...(thresholdValue !== undefined ? [thresholdValue] : []));
  const rawMax = Math.max(...values, ...(thresholdValue !== undefined ? [thresholdValue] : []));
  const margin = (rawMax - rawMin) * 0.1 || 1;
  const minVal = rawMin - margin;
  const maxVal = rawMax + margin;
  const midVal = (minVal + maxVal) / 2;
  const span = maxVal - minVal || 1;

  const toX = (i: number) => padL + (i / (valid.length - 1)) * (w - padL - padR);
  const toY = (v: number) => h - padB - ((v - minVal) / span) * (h - padT - padB);

  const points = valid.map((d, i) => `${toX(i).toFixed(1)},${toY(d.value).toFixed(1)}`).join(" ");
  const latest = valid[valid.length - 1];
  const firstTime = new Date(valid[0].label).toLocaleTimeString([], { hour12: false });
  const lastTime = new Date(latest.label).toLocaleTimeString([], { hour12: false });

  return (
    <div className={cardCls}>
      <div className="mb-2 flex items-center justify-between">
        <span className={titleCls}>{title}</span>
        <span className="font-mono tabular-nums text-sm font-bold" style={{ color }}>
          {latest.value.toFixed(1)} {unit}
        </span>
      </div>
      <svg viewBox={`0 0 ${w} ${h}`} className="h-40 w-full overflow-visible">
        {[maxVal, midVal, minVal].map((gv, idx) => {
          const gy = toY(gv);
          return (
            <g key={idx}>
              <line x1={padL} y1={gy} x2={w - padR} y2={gy} stroke={gridStroke} strokeDasharray="3 3" />
              <text x={padL - 6} y={gy + 3} textAnchor="end" fill={axisFill} fontSize="10" fontFamily="monospace">
                {gv.toFixed(1)}
              </text>
            </g>
          );
        })}

        {thresholdValue !== undefined && (
          <g>
            <line
              x1={padL}
              y1={toY(thresholdValue)}
              x2={w - padR}
              y2={toY(thresholdValue)}
              stroke="#ea580c"
              strokeWidth="1.2"
              strokeDasharray="5 4"
            />
            <text x={w - padR} y={toY(thresholdValue) - 4} textAnchor="end" fill="#ea580c" fontSize="9" fontWeight="600">
              {thresholdLabel ?? `Ref: ${thresholdValue}`}
            </text>
          </g>
        )}

        <polyline fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" points={points} />

        {valid.map((d, i) => (
          <circle key={i} cx={toX(i)} cy={toY(d.value)} r={i === valid.length - 1 ? 4 : 2} fill={color} />
        ))}

        <text x={padL} y={h - 6} fill={axisFill} fontSize="9" fontFamily="monospace">
          {firstTime}
        </text>
        <text x={w - padR} y={h - 6} textAnchor="end" fill={axisFill} fontSize="9" fontFamily="monospace">
          {lastTime} ({valid.length} pts)
        </text>
      </svg>
    </div>
  );
};
