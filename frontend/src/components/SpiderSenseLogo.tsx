import React from "react";

interface SpiderSenseLogoProps {
  size?: number;
}

export const SpiderSenseLogo: React.FC<SpiderSenseLogoProps> = ({ size = 44 }) => {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className="shrink-0"
    >
      <defs>
        <linearGradient id="assGrad" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0ea5e9" />
          <stop offset="55%" stopColor="#0284c7" />
          <stop offset="100%" stopColor="#10b981" />
        </linearGradient>
      </defs>

      {/* Rounded Bento Shield Base */}
      <rect x="2" y="2" width="60" height="60" rx="18" fill="url(#assGrad)" />

      {/* Spider-Sense Radar Web Rings */}
      <circle cx="32" cy="32" r="21" stroke="white" strokeOpacity="0.22" strokeWidth="1.5" strokeDasharray="4 3" />
      <circle cx="32" cy="32" r="14" stroke="white" strokeOpacity="0.32" strokeWidth="1.5" />
      <line x1="32" y1="8" x2="32" y2="16" stroke="white" strokeOpacity="0.35" strokeWidth="1.5" strokeLinecap="round" />
      <line x1="32" y1="48" x2="32" y2="56" stroke="white" strokeOpacity="0.35" strokeWidth="1.5" strokeLinecap="round" />
      <line x1="8" y1="32" x2="15" y2="32" stroke="white" strokeOpacity="0.35" strokeWidth="1.5" strokeLinecap="round" />
      <line x1="49" y1="32" x2="56" y2="32" stroke="white" strokeOpacity="0.35" strokeWidth="1.5" strokeLinecap="round" />

      {/* Central Heartbeat Pulse Wave */}
      <path
        d="M14 33H22L26 21L31.5 43L36.5 26L40 33H50"
        stroke="white"
        strokeWidth="3.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />

      {/* Thermal Heat-Sense Core Dot */}
      <circle cx="48" cy="16" r="5" fill="#f59e0b" stroke="white" strokeWidth="2" />
    </svg>
  );
};
