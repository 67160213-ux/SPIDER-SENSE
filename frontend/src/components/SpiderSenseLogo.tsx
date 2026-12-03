import React from "react";

interface SpiderSenseLogoProps {
  size?: number;
  wordmark?: boolean;
  className?: string;
}

/** Uses the approved Spider Sense artwork from /public. */
export const SpiderSenseLogo: React.FC<SpiderSenseLogoProps> = ({ size = 44, wordmark = false, className = "" }) => {
  if (wordmark) {
    return <img src="/spider-sense-logo-transparent.png" alt="Spider Sense" className={`h-auto w-full object-contain ${className}`} />;
  }

  return (
    <span
      className={`relative block shrink-0 overflow-hidden rounded-xl bg-transparent ${className}`}
      style={{ width: size, height: size }}
      aria-label="Spider Sense"
      role="img"
    >
      <img
        src="/spider-sense-logo-transparent.png"
        alt=""
        className="absolute max-w-none"
        style={{ width: `${size * 2.35}px`, left: `${-size * 0.675}px`, top: `${-size * 0.58}px` }}
      />
    </span>
  );
};
