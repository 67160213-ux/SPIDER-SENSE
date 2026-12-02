import React from "react";

interface CircularGaugeProps {
  value: number;
  max: number;
  label: string;
  sublabel: string;
  unit: string;
  color: string;
  trackColor?: string;
  size?: number;
}

export const CircularGauge: React.FC<CircularGaugeProps> = ({
  value,
  max,
  label,
  sublabel,
  unit,
  color,
  trackColor = "#e2e8f0",
  size = 132
}) => {
  const stroke = 11;
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(1, value / (max || 1)));
  const offset = circ * (1 - pct);

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={trackColor} strokeWidth={stroke} />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={color}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={circ}
            strokeDashoffset={offset}
            className="transition-all duration-500"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="font-mono tabular-nums text-2xl font-extrabold" style={{ color }}>
            {Number.isFinite(value) ? value.toFixed(0) : "--"}
          </span>
          <span className="text-[11px] font-medium text-slate-400">{unit}</span>
        </div>
      </div>
      <div className="mt-2 text-xs font-bold">{label}</div>
      <div className="text-[11px] text-slate-400">{sublabel}</div>
    </div>
  );
};
