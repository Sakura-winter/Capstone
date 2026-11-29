/**
 * HandDrawn.jsx — Hiredge Hand-Drawn SVG Decoration System
 *
 * A collection of organic, sketch-style SVG decorations that add warmth,
 * personality, and a human touch to the Hiredge UI without overwhelming it.
 * All elements use stroke-linecap="round", stroke-linejoin="round", and
 * animated pathLength (CSS draw-in) for an authentic hand-crafted feel.
 */
import React from 'react';

/* ─────────────────────────── CSS draw-in keyframes (injected once) ──── */
const STYLES = `
@keyframes hd-draw {
  from { stroke-dashoffset: 1; }
  to   { stroke-dashoffset: 0; }
}
@keyframes hd-wobble {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  25%       { transform: translateY(-2px) rotate(0.5deg); }
  75%       { transform: translateY(1px) rotate(-0.4deg); }
}
@keyframes hd-appear {
  from { opacity: 0; transform: scale(0.85); }
  to   { opacity: 1; transform: scale(1); }
}
.hd-path {
  vector-effect: non-scaling-stroke;
  stroke-linecap: round;
  stroke-linejoin: round;
  fill: none;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  pathLength: 1;
  animation: hd-draw 1.1s cubic-bezier(0.4,0,0.2,1) forwards;
}
.hd-path-slow {
  vector-effect: non-scaling-stroke;
  stroke-linecap: round;
  stroke-linejoin: round;
  fill: none;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  pathLength: 1;
  animation: hd-draw 1.8s cubic-bezier(0.4,0,0.2,1) forwards;
}
.hd-wobble { animation: hd-wobble 4s ease-in-out infinite; }
.hd-appear { animation: hd-appear 0.6s cubic-bezier(0.34,1.56,0.64,1) forwards; }
`;

let styleInjected = false;
function ensureStyles() {
  if (styleInjected || typeof document === 'undefined') return;
  const tag = document.createElement('style');
  tag.textContent = STYLES;
  document.head.appendChild(tag);
  styleInjected = true;
}

/* ════════════════════════════════════════════════════════════════════════
   1. SQUIGGLY UNDERLINE  — place directly below hero headings
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnUnderline({
  color = '#C15F3C',
  opacity = 0.55,
  delay = '0.3s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      viewBox="0 0 220 14"
      className={`w-full max-w-[280px] overflow-visible ${className}`}
      aria-hidden="true"
    >
      <path
        className="hd-path"
        d="M 3,9 C 30,4 55,13 85,8 C 115,3 140,12 170,7 C 190,4 205,10 217,8"
        stroke={color}
        strokeWidth="3"
        style={{ animationDelay: delay, opacity }}
      />
      {/* tiny tail flick */}
      <path
        className="hd-path"
        d="M 2,9 Q 1,7 3,5"
        stroke={color}
        strokeWidth="2"
        style={{ animationDelay: `calc(${delay} + 0.9s)`, opacity: opacity * 0.7 }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   2. HAND-DRAWN ARROW  — points toward CTA or key element
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnArrow({
  color = '#C15F3C',
  opacity = 0.4,
  direction = 'right',   // 'right' | 'down' | 'downright'
  delay = '0.5s',
  className = '',
}) {
  ensureStyles();
  const paths = {
    right: {
      body: 'M 4,12 C 20,10 55,5 90,12 C 110,16 125,10 140,8',
      head: 'M 128,3 L 140,8 L 131,16',
      vb: '0 0 150 24',
    },
    down: {
      body: 'M 10,4 C 8,20 12,55 7,90',
      head: 'M 2,78 L 7,90 L 15,80',
      vb: '0 0 24 100',
    },
    downright: {
      body: 'M 4,4 C 20,10 60,40 100,80',
      head: 'M 88,78 L 100,80 L 94,68',
      vb: '0 0 110 90',
    },
  };
  const p = paths[direction] || paths.right;
  return (
    <svg viewBox={p.vb} className={`overflow-visible ${className}`} aria-hidden="true">
      <path
        className="hd-path-slow"
        d={p.body}
        stroke={color}
        strokeWidth="2.5"
        style={{ animationDelay: delay, opacity }}
      />
      <path
        className="hd-path"
        d={p.head}
        stroke={color}
        strokeWidth="2.5"
        style={{ animationDelay: `calc(${delay} + 1.4s)`, opacity }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   3. HAND-DRAWN CHECKMARK  — replace flat icons in feature pillars
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnCheck({
  color = '#C15F3C',
  size = 20,
  delay = '0s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 20 20"
      className={`shrink-0 overflow-visible ${className}`}
      aria-hidden="true"
    >
      {/* rough circle */}
      <path
        className="hd-path"
        d="M 10,2 C 14,2 18,5.5 18,10 C 18,14.5 14.5,18 10,18 C 5.5,18 2,14.5 2,10 C 2,5.5 5.5,2 10,2 Z"
        stroke={color}
        strokeWidth="1.8"
        style={{ animationDelay: delay, opacity: 0.5 }}
      />
      {/* wobbly tick */}
      <path
        className="hd-path"
        d="M 6,10.5 L 8.5,13 L 14,7"
        stroke={color}
        strokeWidth="2"
        style={{ animationDelay: `calc(${delay} + 0.6s)` }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   4. SCATTERED DOTS / ASTERISK FIELD  — decorative background texture
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnDots({
  color = '#C15F3C',
  opacity = 0.18,
  className = '',
}) {
  ensureStyles();
  // 12 hand-placed dots in an organic spread
  const dots = [
    { cx: 15, cy: 20, r: 2.2 }, { cx: 55, cy: 8, r: 1.5 }, { cx: 100, cy: 25, r: 3 },
    { cx: 140, cy: 10, r: 1.8 }, { cx: 185, cy: 22, r: 2.5 }, { cx: 220, cy: 5, r: 1.6 },
    { cx: 35, cy: 45, r: 1.5 }, { cx: 80, cy: 50, r: 2.8 }, { cx: 125, cy: 42, r: 1.4 },
    { cx: 165, cy: 48, r: 2 }, { cx: 205, cy: 38, r: 1.5 }, { cx: 245, cy: 50, r: 2.2 },
  ];
  return (
    <svg viewBox="0 0 260 60" className={`overflow-visible ${className}`} aria-hidden="true">
      {dots.map((d, i) => (
        <circle
          key={i}
          cx={d.cx} cy={d.cy} r={d.r}
          fill={color}
          opacity={opacity}
          style={{
            animation: `hd-appear 0.4s ${(i * 0.08).toFixed(2)}s both`,
          }}
        />
      ))}
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   5. STARBURST / SPARKLE  — accent badge or section marker
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnStar({
  color = '#C15F3C',
  size = 28,
  opacity = 0.65,
  delay = '0.2s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      width={size} height={size}
      viewBox="0 0 32 32"
      className={`overflow-visible hd-wobble ${className}`}
      aria-hidden="true"
    >
      {/* 6-point sketchy star */}
      <path
        className="hd-path-slow"
        d="M 16,3 L 18,13 L 29,10 L 21,18 L 29,24 L 18,20 L 16,30 L 14,20 L 3,24 L 11,18 L 3,10 L 14,13 Z"
        stroke={color}
        strokeWidth="1.8"
        fill={color}
        fillOpacity="0.08"
        style={{ animationDelay: delay, opacity }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   6. SPEECH BUBBLE  — decorative beside card titles
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnBubble({
  color = '#C15F3C',
  size = 36,
  opacity = 0.35,
  delay = '0.4s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      width={size} height={size}
      viewBox="0 0 44 44"
      className={`overflow-visible ${className}`}
      aria-hidden="true"
    >
      <path
        className="hd-path-slow"
        d="M 4,4 C 4,2 8,2 10,2 L 34,2 C 38,2 40,5 40,8 L 40,26 C 40,30 37,32 34,32 L 18,32 L 10,40 L 12,32 L 10,32 C 6,32 4,29 4,26 Z"
        stroke={color}
        strokeWidth="2"
        style={{ animationDelay: delay, opacity }}
      />
      {/* three dots inside */}
      {[14, 22, 30].map((cx, i) => (
        <circle key={i} cx={cx} cy={18} r="2.2" fill={color} opacity={opacity * 0.8}
          style={{ animation: `hd-appear 0.3s ${(parseFloat(delay) + 1.4 + i * 0.1).toFixed(2)}s both` }}
        />
      ))}
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   7. LIGHTBULB SKETCH  — beside "concept" headings
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnLightbulb({
  color = '#C15F3C',
  size = 36,
  opacity = 0.45,
  delay = '0.3s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      width={size} height={size}
      viewBox="0 0 36 44"
      className={`overflow-visible ${className}`}
      aria-hidden="true"
    >
      {/* bulb outline */}
      <path
        className="hd-path-slow"
        d="M 18,3 C 9,3 4,9 4,16 C 4,22 7,26 12,29 L 12,36 L 24,36 L 24,29 C 29,26 32,22 32,16 C 32,9 27,3 18,3 Z"
        stroke={color}
        strokeWidth="2"
        style={{ animationDelay: delay, opacity }}
      />
      {/* base lines */}
      <path
        className="hd-path"
        d="M 13,36 L 23,36 M 13,39 L 23,39"
        stroke={color}
        strokeWidth="2"
        style={{ animationDelay: `calc(${delay} + 1.2s)`, opacity: opacity * 0.7 }}
      />
      {/* filament */}
      <path
        className="hd-path"
        d="M 18,10 C 16,12 20,15 18,18"
        stroke={color}
        strokeWidth="1.5"
        style={{ animationDelay: `calc(${delay} + 1.5s)`, opacity: opacity * 0.9 }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   8. BRACKET / SECTION DIVIDER  — decorative horizontal divider
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnDivider({
  color = '#C15F3C',
  opacity = 0.25,
  delay = '0.1s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg viewBox="0 0 320 20" className={`w-full overflow-visible ${className}`} aria-hidden="true">
      {/* left bracket */}
      <path
        className="hd-path"
        d="M 10,10 L 20,5 M 10,10 L 20,15"
        stroke={color} strokeWidth="2"
        style={{ animationDelay: delay, opacity }}
      />
      {/* wavy center line */}
      <path
        className="hd-path-slow"
        d="M 24,10 Q 60,5 100,10 Q 140,15 180,10 Q 220,5 260,10 Q 285,13 296,10"
        stroke={color} strokeWidth="1.5"
        style={{ animationDelay: `calc(${delay} + 0.3s)`, opacity }}
      />
      {/* right bracket */}
      <path
        className="hd-path"
        d="M 300,10 L 310,5 M 300,10 L 310,15"
        stroke={color} strokeWidth="2"
        style={{ animationDelay: `calc(${delay} + 1.5s)`, opacity }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   9. CIRCLE HIGHLIGHT  — rough ellipse around a word / number
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnCircle({
  color = '#C15F3C',
  opacity = 0.4,
  delay = '0.4s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg viewBox="0 0 120 36" className={`w-full overflow-visible absolute inset-0 pointer-events-none ${className}`} aria-hidden="true">
      <path
        className="hd-path-slow"
        d="M 6,18 C 6,8 20,2 60,2 C 100,2 114,8 114,18 C 114,28 100,34 60,34 C 20,34 6,28 6,18 Z"
        stroke={color} strokeWidth="2.5"
        style={{ animationDelay: delay, opacity }}
      />
    </svg>
  );
}

/* ════════════════════════════════════════════════════════════════════════
   10. CORNER DOODLE  — decorative corner ornament for cards
   ════════════════════════════════════════════════════════════════════════ */
export function HandDrawnCorner({
  color = '#C15F3C',
  opacity = 0.2,
  size = 60,
  flip = false,
  delay = '0s',
  className = '',
}) {
  ensureStyles();
  return (
    <svg
      width={size} height={size}
      viewBox="0 0 60 60"
      className={`overflow-visible pointer-events-none ${className}`}
      style={{ transform: flip ? 'scaleX(-1)' : undefined }}
      aria-hidden="true"
    >
      {/* L-bracket corner */}
      <path
        className="hd-path-slow"
        d="M 4,56 L 4,10 C 4,6 7,4 10,4 L 56,4"
        stroke={color} strokeWidth="2.2"
        style={{ animationDelay: delay, opacity }}
      />
      {/* little curls */}
      <path
        className="hd-path"
        d="M 4,56 C 6,52 10,50 12,52"
        stroke={color} strokeWidth="1.5"
        style={{ animationDelay: `calc(${delay} + 1.2s)`, opacity: opacity * 0.7 }}
      />
      <path
        className="hd-path"
        d="M 56,4 C 52,6 50,10 52,12"
        stroke={color} strokeWidth="1.5"
        style={{ animationDelay: `calc(${delay} + 1.4s)`, opacity: opacity * 0.7 }}
      />
    </svg>
  );
}
