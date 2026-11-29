import React from 'react';
import GlyphBackground from './ui/backgrounds-glyph';

/**
 * OceanWaterBackground.jsx — Fullscreen ambient liquid water / ocean ripple background
 * seamlessly blended with interactive WebGL Glyph Matrix particles.
 *
 * Features:
 * - Interactive WebGL Matrix Glyphs reacting smoothly to cursor movement and clicks
 * - Fluid undulating wave currents using layered procedural SVGs
 * - Sunlit underwater caustics (gentle light refraction meshes)
 * - Drifting luminous ocean particles (micro bubbles / bioluminescent flecks)
 * - Zero interference with text, buttons, or card readability (pointer-events-none, z-[0])
 * - Light mode: crystalline coastal turquoise & soft azure ripples (#38bdf8 / #2dd4bf)
 * - Dark mode: deep bioluminescent abyssal oceanic currents (#0284c7 / #0d9488)
 */

export default function OceanWaterBackground() {
  return (
    <div 
      className="fixed inset-0 pointer-events-none overflow-hidden select-none"
      style={{ zIndex: 0 }}
      aria-hidden="true"
    >
      {/* ── Layer 0: Interactive WebGL Glyph Matrix Canvas (Vivid, responsive water ripples) ── */}
      <div className="absolute inset-0 opacity-45 dark:opacity-60 mix-blend-multiply dark:mix-blend-screen pointer-events-none">
        <GlyphBackground
          glowColor="#0284c7"
          shapeColor="#06b6d4"
          fontSize={12}
          interactive={true}
          className="w-full h-full"
        />
      </div>

      {/* ── Base Ambient Ocean Tone Gradient ── */}
      <div 
        className="absolute inset-0 transition-opacity duration-1000"
        style={{
          background: `
            radial-gradient(130% 90% at 50% 0%, 
              rgba(56, 189, 248, 0.08) 0%, 
              rgba(45, 212, 191, 0.05) 45%, 
              transparent 75%
            ),
            radial-gradient(110% 80% at 80% 60%, 
              rgba(14, 165, 233, 0.06) 0%, 
              rgba(20, 184, 166, 0.04) 50%, 
              transparent 80%
            ),
            radial-gradient(120% 90% at 10% 85%, 
              rgba(56, 189, 248, 0.06) 0%, 
              transparent 65%
            )
          `
        }}
      />

      {/* ── Wave Layer 1: Broad Deep Oceanic Swell (Slow drift) ── */}
      <div className="absolute inset-0 ocean-swell-1 opacity-70">
        <svg 
          viewBox="0 0 1440 900" 
          preserveAspectRatio="none" 
          className="w-[200%] h-full transform -translate-x-1/4"
        >
          <defs>
            <linearGradient id="oceanGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#38bdf8" stopOpacity="0.12" />
              <stop offset="50%" stopColor="#2dd4bf" stopOpacity="0.08" />
              <stop offset="100%" stopColor="#0284c7" stopOpacity="0.04" />
            </linearGradient>
          </defs>
          <path 
            fill="url(#oceanGrad1)"
            d="M0,192L48,213.3C96,235,192,277,288,272C384,267,480,213,576,202.7C672,192,768,224,864,240C960,256,1056,256,1152,229.3C1248,203,1344,149,1392,122.7L1440,96L1440,900L1392,900C1344,900,1248,900,1152,900C1056,900,960,900,864,900C768,900,672,900,576,900C480,900,384,900,288,900C192,900,96,900,48,900L0,900Z"
          />
        </svg>
      </div>

      {/* ── Wave Layer 2: Surface Counter-Current Swell ── */}
      <div className="absolute inset-0 ocean-swell-2 opacity-60">
        <svg 
          viewBox="0 0 1440 900" 
          preserveAspectRatio="none" 
          className="w-[220%] h-full transform -translate-x-1/3"
        >
          <defs>
            <linearGradient id="oceanGrad2" x1="100%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.10" />
              <stop offset="60%" stopColor="#38bdf8" stopOpacity="0.06" />
              <stop offset="100%" stopColor="#14b8a6" stopOpacity="0.02" />
            </linearGradient>
          </defs>
          <path 
            fill="url(#oceanGrad2)"
            d="M0,64L60,96C120,128,240,192,360,218.7C480,245,600,235,720,208C840,181,960,139,1080,144C1200,149,1320,203,1380,229.3L1440,256L1440,900L1380,900C1320,900,1200,900,1080,900C960,900,840,900,720,900C600,900,480,900,360,900C240,900,120,900,60,900L0,900Z"
          />
        </svg>
      </div>

      {/* ── Underwater Light Caustics (Sunlit water shimmer effect) ── */}
      <div 
        className="absolute inset-0 ocean-caustics opacity-40 mix-blend-screen"
        style={{
          backgroundImage: `
            radial-gradient(ellipse 200px 140px at 20% 30%, rgba(56, 189, 248, 0.22) 0%, transparent 70%),
            radial-gradient(ellipse 240px 180px at 75% 20%, rgba(45, 212, 191, 0.18) 0%, transparent 70%),
            radial-gradient(ellipse 220px 160px at 50% 65%, rgba(14, 165, 233, 0.16) 0%, transparent 70%),
            radial-gradient(ellipse 260px 190px at 85% 80%, rgba(56, 189, 248, 0.18) 0%, transparent 70%),
            radial-gradient(ellipse 200px 150px at 15% 85%, rgba(20, 184, 166, 0.15) 0%, transparent 70%)
          `
        }}
      />

      {/* ── Shimmering Micro Water Flecks (Bubbles / Light Reflections) ── */}
      <div className="absolute inset-0 pointer-events-none">
        {[
          { left: '12%', top: '25%', size: 4, dur: '12s', delay: '0s' },
          { left: '28%', top: '65%', size: 5, dur: '15s', delay: '2s' },
          { left: '45%', top: '15%', size: 3, dur: '10s', delay: '1s' },
          { left: '62%', top: '45%', size: 6, dur: '18s', delay: '3s' },
          { left: '78%', top: '80%', size: 4, dur: '14s', delay: '0.5s' },
          { left: '88%', top: '30%', size: 5, dur: '16s', delay: '4s' },
          { left: '35%', top: '85%', size: 3, dur: '11s', delay: '1.5s' },
          { left: '70%', top: '10%', size: 4, dur: '13s', delay: '2.5s' },
        ].map((bubble, i) => (
          <div
            key={i}
            className="absolute rounded-full ocean-bubble"
            style={{
              left: bubble.left,
              top: bubble.top,
              width: `${bubble.size}px`,
              height: `${bubble.size}px`,
              backgroundColor: 'rgba(56, 189, 248, 0.45)',
              boxShadow: '0 0 10px rgba(45, 212, 191, 0.6)',
              animationDuration: bubble.dur,
              animationDelay: bubble.delay,
            }}
          />
        ))}
      </div>
    </div>
  );
}
