import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import rough from "roughjs";

// ---------- identity ----------
export const C = {
  bg: "#0b0b12",
  ink: "#f4f2ee",
  fire: "#ff7a2f",   // phoenix orange
  gold: "#ffc24a",
  violet: "#9b6bff", // set lights
  dim: "#6d6a78",
};
export const FONT = "Creato";

const gen = rough.generator();
export type Drawable = ReturnType<typeof gen.rectangle>;
const opts = (seed: number, o: any = {}) => ({ seed, roughness: 1.4, bowing: 1.2, strokeWidth: 5, disableMultiStroke: false, ...o });
export const R = {
  rect: (x: number, y: number, w: number, h: number, seed = 1, o = {}) => gen.rectangle(x, y, w, h, opts(seed, o)),
  ellipse: (x: number, y: number, w: number, h: number, seed = 1, o = {}) => gen.ellipse(x, y, w, h, opts(seed, o)),
  line: (x1: number, y1: number, x2: number, y2: number, seed = 1, o = {}) => gen.line(x1, y1, x2, y2, opts(seed, o)),
  poly: (pts: [number, number][], seed = 1, o = {}) => gen.linearPath(pts, opts(seed, o)),
  path: (d: string, seed = 1, o = {}) => gen.path(d, opts(seed, o)),
  curve: (pts: [number, number][], seed = 1, o = {}) => gen.curve(pts, opts(seed, o)),
};

// eased 0..1 progress between frames [a, a+d]
export const useP = (a: number, d = 18, ease = Easing.bezier(0.45, 0, 0.2, 1)) => {
  const f = useCurrentFrame();
  return interpolate(f, [a, a + d], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
};

// hand-drawn stroke that draws itself on
export const Ink: React.FC<{ d: Drawable | Drawable[]; at: number; dur?: number; color?: string; width?: number; fill?: string }> = ({ d, at, dur = 18, color = C.ink, width = 5, fill }) => {
  const p = useP(at, dur);
  const list = Array.isArray(d) ? d : [d];
  const paths = list.flatMap((x) => gen.toPaths(x));
  return (
    <g>
      {fill && p > 0.6 && paths.map((q, i) => <path key={"f" + i} d={q.d} fill={fill} opacity={interpolate(p, [0.6, 1], [0, 1])} stroke="none" />)}
      {paths.map((q, i) => (
        <path key={i} d={q.d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} opacity={p > 0 ? 1 : 0} />
      ))}
    </g>
  );
};

// text that pops in out of blur
export const Txt: React.FC<{ x: number; y: number; at: number; size?: number; color?: string; weight?: "R" | "M" | "X"; anchor?: "middle" | "start" | "end"; children: React.ReactNode }> = ({ x, y, at, size = 54, color = C.ink, weight = "M", anchor = "middle", children }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - at, fps, config: { damping: 14, stiffness: 160 } });
  const o = interpolate(f, [at, at + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fam = weight === "X" ? "CreatoX" : weight === "R" ? "CreatoR" : "CreatoM";
  return (
    <text x={x} y={y} textAnchor={anchor} fontFamily={fam} fontSize={size} fill={color} letterSpacing={-1}
      style={{ opacity: o, filter: `blur(${(1 - o) * 6}px)` }} transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * s}) translate(${-x} ${-y})`}>
      {children}
    </text>
  );
};

// pop-in group (scale from its own center)
export const Pop: React.FC<{ x: number; y: number; at: number; children: React.ReactNode }> = ({ x, y, at, children }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 170 } });
  return <g transform={`translate(${x} ${y}) scale(${Math.max(0, s)}) translate(${-x} ${-y})`} opacity={f >= at ? 1 : 0}>{children}</g>;
};

// marker strike / check / circle helpers
export const Cross: React.FC<{ cx: number; cy: number; r: number; at: number; seed?: number }> = ({ cx, cy, r, at, seed = 7 }) => (
  <g>
    <Ink d={R.line(cx - r, cy - r, cx + r, cy + r, seed, { strokeWidth: 9 })} at={at} dur={7} color={C.fire} width={10} />
    <Ink d={R.line(cx + r, cy - r, cx - r, cy + r, seed + 1, { strokeWidth: 9 })} at={at + 5} dur={7} color={C.fire} width={10} />
  </g>
);
export const Check: React.FC<{ x: number; y: number; s?: number; at: number; color?: string }> = ({ x, y, s = 1, at, color = C.gold }) => (
  <Ink d={R.poly([[x - 22 * s, y], [x - 6 * s, y + 18 * s], [x + 26 * s, y - 22 * s]], 9, { strokeWidth: 8 })} at={at} dur={9} color={color} width={9} />
);
export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; at: number; color?: string; seed?: number }> = ({ x1, y1, x2, y2, at, color = C.ink, seed = 3 }) => {
  const a = Math.atan2(y2 - y1, x2 - x1), h = 26;
  const p1: [number, number] = [x2 - h * Math.cos(a - 0.5), y2 - h * Math.sin(a - 0.5)];
  const p2: [number, number] = [x2 - h * Math.cos(a + 0.5), y2 - h * Math.sin(a + 0.5)];
  return (
    <g>
      <Ink d={R.line(x1, y1, x2, y2, seed)} at={at} dur={12} color={color} />
      <Ink d={R.poly([p1, [x2, y2], p2], seed + 1)} at={at + 10} dur={6} color={color} />
    </g>
  );
};

// ---------- icons (drawn with rough strokes) ----------
export const Stick: React.FC<{ x: number; y: number; s?: number; at: number; color?: string; seed?: number; arms?: "up" | "down" | "side" }> = ({ x, y, s = 1, at, color = C.ink, seed = 11, arms = "down" }) => {
  const k = (v: number) => v * s;
  const armY = arms === "up" ? -40 : arms === "side" ? 0 : 30;
  return (
    <g>
      <Ink d={R.ellipse(x, y - k(110), k(52), k(52), seed)} at={at} dur={10} color={color} />
      <Ink d={R.line(x, y - k(84), x, y - k(10), seed + 1)} at={at + 6} dur={8} color={color} />
      <Ink d={R.poly([[x - k(38), y - k(40) + k(armY)], [x, y - k(62)], [x + k(38), y - k(40) + k(armY)]], seed + 2)} at={at + 10} dur={8} color={color} />
      <Ink d={R.poly([[x - k(28), y + k(50)], [x, y - k(10)], [x + k(28), y + k(50)]], seed + 3)} at={at + 13} dur={8} color={color} />
    </g>
  );
};
export const Coin: React.FC<{ x: number; y: number; r?: number; at: number; label?: string; seed?: number }> = ({ x, y, r = 40, at, label = "$", seed = 21 }) => (
  <Pop x={x} y={y} at={at}>
    <Ink d={R.ellipse(x, y, r * 2, r * 2, seed, { fill: C.gold, fillStyle: "solid" })} at={at} dur={8} color={C.gold} fill={C.gold} />
    <text x={x} y={y + r * 0.36} textAnchor="middle" fontFamily="CreatoX" fontSize={r * 1.05} fill={C.bg}>{label}</text>
  </Pop>
);

// ---------- scene frame ----------
export const Scene: React.FC<{ children: React.ReactNode; title?: string }> = ({ children }) => {
  const f = useCurrentFrame(); const { durationInFrames } = useVideoConfig();
  const out = interpolate(f, [durationInFrames - 8, durationInFrames - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zin = interpolate(f, [0, 10], [0, 1], { extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const drift = interpolate(f, [0, durationInFrames], [1.0, 1.035]);
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <style>{`
        @font-face{font-family:CreatoR;src:url(${staticFile("CreatoDisplay-Regular.otf")})}
        @font-face{font-family:CreatoM;src:url(${staticFile("CreatoDisplay-Medium.otf")})}
        @font-face{font-family:CreatoX;src:url(${staticFile("CreatoDisplay-ExtraBold.otf")})}`}</style>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 40%, #1d1a2e 0%, ${C.bg} 70%)` }} />
      <svg width="100%" height="100%" style={{ position: "absolute", opacity: 0.08 }}>
        <filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" /></filter>
        <rect width="100%" height="100%" filter="url(#n)" />
      </svg>
      <AbsoluteFill style={{ opacity: out * zin, scale: String(drift * (0.96 + 0.04 * zin)) }}>
        <svg viewBox="0 0 1080 960" width="100%" height="100%">{children}</svg>
      </AbsoluteFill>
      {/* soft bottom fade into the speaker frame */}
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, transparent 88%, ${C.bg} 100%)` }} />
    </AbsoluteFill>
  );
};
