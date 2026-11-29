"use client";

import React from "react";
import { motion } from "motion/react";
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
  const paths = Array.from({ length: 36 }, (_, i) => ({
    id: i,
    d: `M-${380 - i * 5 * position} -${189 + i * 6}C-${
      380 - i * 5 * position
    } -${189 + i * 6} -${312 - i * 5 * position} ${216 - i * 6} ${
      152 - i * 5 * position
    } ${343 - i * 6}C${616 - i * 5 * position} ${470 - i * 6} ${
      684 - i * 5 * position
    } ${875 - i * 6} ${684 - i * 5 * position} ${875 - i * 6}`,
    color: i % 2 === 0 ? '#C15F3C' : '#0284c7',
    width: 0.8 + i * 0.05,
  }));

  return (
    <div className={cn("w-full h-full relative overflow-hidden", className)}>
      <style>{`
        @keyframes floatDash {
          0% { stroke-dashoffset: 0; opacity: 0.4; }
          50% { stroke-dashoffset: 600; opacity: 0.85; }
          100% { stroke-dashoffset: 1200; opacity: 0.4; }
        }
        .fp-path {
          stroke-dasharray: 200 400;
          animation: floatDash 18s linear infinite;
          will-change: stroke-dashoffset, opacity;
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
                animationDuration: `${14 + (path.id % 6) * 2.5}s`,
                animationDelay: `${(path.id % 8) * -2}s`,
                strokeOpacity: 0.35 + (path.id / 36) * 0.45,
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
