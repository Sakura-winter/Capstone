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
      <div className="absolute inset-0 pointer-events-none">
        <svg
          className="w-full h-full"
          viewBox="0 0 696 316"
          preserveAspectRatio="none"
          fill="none"
        >
          {paths.map((path) => (
            <motion.path
              key={path.id}
              d={path.d}
              stroke={path.color}
              strokeWidth={path.width}
              strokeOpacity={0.25 + (path.id / 36) * 0.45}
              initial={{ pathLength: 0.2, opacity: 0.5 }}
              animate={{
                pathLength: [0.2, 1, 0.4],
                opacity: [0.35, 0.85, 0.35],
                pathOffset: [0, 1, 0],
              }}
              transition={{
                duration: 15 + (path.id % 5) * 3,
                repeat: Number.POSITIVE_INFINITY,
                ease: "linear",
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
