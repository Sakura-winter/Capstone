"use client";

import React from "react";
import { cn } from "@/lib/utils";

export function FloatingPathsBackground({
  position = -1,
  children,
  className,
}: {
  position?: number;
  className?: string;
  children?: React.ReactNode;
}) {
  const paths = Array.from({ length: 18 }, (_, i) => ({
    id: i,
    d: `M-${380 - i * 10 * position} -${189 + i * 12}C-${
      380 - i * 10 * position
    } -${189 + i * 12} -${312 - i * 10 * position} ${216 - i * 12} ${
      152 - i * 10 * position
    } ${343 - i * 12}C${616 - i * 10 * position} ${470 - i * 12} ${
      684 - i * 10 * position
    } ${875 - i * 12} ${684 - i * 10 * position} ${875 - i * 12}`,
    color: i % 2 === 0 ? '#C15F3C' : '#0284c7',
    width: 0.9 + i * 0.08,
  }));

  return (
    <div className={cn("w-full h-full relative overflow-hidden", className)}>
      <style>{`
        @keyframes floatDash {
          0% { stroke-dashoffset: 0; opacity: 0.45; }
          50% { stroke-dashoffset: 600; opacity: 0.85; }
          100% { stroke-dashoffset: 1200; opacity: 0.45; }
        }
        .fp-path {
          stroke-dasharray: 200 400;
          animation: floatDash 20s linear infinite;
          will-change: stroke-dashoffset;
        }
      `}</style>
      <div className="absolute inset-0 pointer-events-none">
        <svg
          className="w-full h-full"
          viewBox="0 0 696 316"
          preserveAspectRatio="none"
          fill="none"
        >
          {paths.map((path) => (
            <path
              key={path.id}
              d={path.d}
              stroke={path.color}
              strokeWidth={path.width}
              className="fp-path"
              style={{
                animationDuration: `${16 + (path.id % 4) * 3}s`,
                animationDelay: `${(path.id % 6) * -3}s`,
                strokeOpacity: 0.35 + (path.id / 18) * 0.45,
              }}
            />
          ))}
        </svg>
      </div>
      {children}
    </div>
  );
}

export default FloatingPathsBackground;
