import React from "react";
import { useCurrentFrame, interpolate, AbsoluteFill, random, Easing } from "remotion";
import { W, H, FPS, corte } from "../tokens";
import { sec } from "../util";

// ------------------------------------------------------------------
// Animated B-roll (vector) — used when stock footage is unavailable, or
// when the idea is abstract enough that a drawn metaphor reads better.
// Monochrome, same paper/ink as the style's motion scenes.
// ------------------------------------------------------------------
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.33, 0, 0.2, 1);

const useWin = (from: number, to: number, fin = 7, fout = 5) => {
  const f = useCurrentFrame();
  const vis = f >= sec(from) && f < sec(to);
  const env = corte.seco ? 1 : Math.min(
    interpolate(f, [sec(from), sec(from) + fin], [0, 1], clamp),
    interpolate(f, [sec(to) - fout, sec(to)], [1, 0], clamp),
  );
  return { f, vis, env, t: (f - sec(from)) / FPS, dur: to - from };
};

const GridBg: React.FC = () => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    {Array.from({ length: 9 }).map((_, i) => <line key={`v${i}`} x1={i * 135} x2={i * 135} y1={0} y2={H} stroke="rgba(255,255,255,0.045)" />)}
    {Array.from({ length: 15 }).map((_, i) => <line key={`h${i}`} y1={i * 135} y2={i * 135} x1={0} x2={W} stroke="rgba(255,255,255,0.045)" />)}
  </svg>
);

// trail up the front ridge (bottom-left -> peak)
const PEAK = { x: 600, y: 1080 };
const TRAIL = "M150 1840 C 330 1760, 260 1650, 420 1590 S 640 1500, 520 1420 S 420 1300, 560 1230 S 640 1140, 600 1080";

// "climb": a light climbs the trail and plants a flag. "summit": climbs, reaches an EMPTY peak (a question ring pulses)
export const MountainScene: React.FC<{ from: number; to: number; variant?: "climb" | "summit" }> = ({ from, to, variant = "climb" }) => {
  const { vis, env, t, dur } = useWin(from, to);
  if (!vis) return null;
  const draw = interpolate(t, [0, 0.9], [0, 1], { ...clamp, easing: ease });
  const climbEnd = variant === "climb" ? dur * 0.8 : dur * 0.55;
  const prog = interpolate(t, [0.25, climbEnd], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const arrive = interpolate(t, [climbEnd, climbEnd + 0.35], [0, 1], clamp);
  const push = 1 + 0.07 * (t / dur);
  const L = 1500; // approx trail length for dash animation
  return (
    <AbsoluteFill style={{ background: "#050505", opacity: env }}>
      <GridBg />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, transform: `scale(${push})`, transformOrigin: `${PEAK.x}px ${PEAK.y}px` }}>
        <defs>
          <linearGradient id="mt-back" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2a2a2a" /><stop offset="1" stopColor="#0b0b0b" /></linearGradient>
          <linearGradient id="mt-front" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a3a3a" /><stop offset="1" stopColor="#070707" /></linearGradient>
          <filter id="mt-glow"><feGaussianBlur stdDeviation="10" /></filter>
        </defs>
        {/* back ridge */}
        <path d="M-40 1920 L 140 1420 L 260 1500 L 380 1300 L 470 1360 L 600 1080 L 760 1330 L 860 1250 L 1120 1600 L 1120 1920 Z"
          fill="url(#mt-back)" opacity={0.55 * draw} transform="translate(-30 -70) scale(1.04)" />
        {/* front ridge */}
        <path d="M-40 1920 L 120 1660 L 260 1700 L 420 1450 L 600 1080 L 700 1270 L 790 1220 L 1120 1720 L 1120 1920 Z"
          fill="url(#mt-front)" opacity={draw} />
        <path d="M120 1660 L 260 1700 L 420 1450 L 600 1080 L 700 1270 L 790 1220 L 1120 1720" fill="none"
          stroke="rgba(255,255,255,0.55)" strokeWidth={3} strokeDasharray={2200} strokeDashoffset={2200 * (1 - draw)} />
        {/* snow cap */}
        <path d="M600 1080 L 548 1180 L 575 1170 L 600 1200 L 628 1165 L 652 1180 Z" fill="rgba(255,255,255,0.8)" opacity={draw} />
        {/* dashed trail (full, faint) + lit portion */}
        <path d={TRAIL} fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={3} strokeDasharray="10 14" opacity={draw} />
        <path d={TRAIL} fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - prog)} />
        <path d={TRAIL} fill="none" stroke="#fff" strokeWidth={14} strokeDasharray={L} strokeDashoffset={L * (1 - prog)} filter="url(#mt-glow)" opacity={0.6} />
        {/* climber light at the trail head */}
        <Climber prog={prog} />
        {variant === "climb" ? (
          <g transform={`translate(${PEAK.x} ${PEAK.y})`} opacity={arrive}>
            <line x1={0} y1={0} x2={0} y2={-120 * arrive} stroke="#fff" strokeWidth={5} />
            <path d={`M0 ${-120 * arrive} l ${70 * arrive} 22 l ${-70 * arrive} 22 Z`} fill="#fff" />
            <circle r={60 + 160 * arrive} fill="none" stroke="#fff" strokeWidth={3} opacity={1 - arrive} />
          </g>
        ) : (
          <g transform={`translate(${PEAK.x} ${PEAK.y - 10})`} opacity={arrive}>
            {[0, 1, 2].map((k) => {
              const ph = ((t - climbEnd) * 0.9 + k / 3) % 1;
              return <circle key={k} r={30 + ph * 170} fill="none" stroke="#fff" strokeWidth={2.5} opacity={(1 - ph) * 0.7} />;
            })}
            <circle r={9} fill="#fff" />
          </g>
        )}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.8) 100%)" }} />
    </AbsoluteFill>
  );
};

// point on the trail via a hidden path (measured once per frame — cheap at this size)
const Climber: React.FC<{ prog: number }> = ({ prog }) => {
  const ref = React.useRef<SVGPathElement>(null);
  const [pt, setPt] = React.useState({ x: 150, y: 1840 });
  React.useLayoutEffect(() => {
    if (!ref.current) return;
    const len = ref.current.getTotalLength();
    const p = ref.current.getPointAtLength(len * prog);
    setPt({ x: p.x, y: p.y });
  }, [prog]);
  return (
    <g>
      <path ref={ref} d={TRAIL} fill="none" stroke="none" />
      <circle cx={pt.x} cy={pt.y} r={30} fill="#fff" opacity={0.25} filter="url(#mt-glow)" />
      <circle cx={pt.x} cy={pt.y} r={11} fill="#fff" />
    </g>
  );
};

// light from above: slow rays + rising dust + growing bloom (worship / "Senhor Jesus")
export const LightScene: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { vis, env, t, dur } = useWin(from, to, 8, 4);
  if (!vis) return null;
  const grow = interpolate(t, [0, dur], [0.6, 1.15], clamp);
  const rot = t * 2.5;
  return (
    <AbsoluteFill style={{ background: "#040404", opacity: env, overflow: "hidden" }}>
      <GridBg />
      <AbsoluteFill style={{
        background: `repeating-conic-gradient(from ${rot}deg at 50% -8%, rgba(255,255,255,0.10) 0deg 3deg, rgba(255,255,255,0) 3deg 11deg)`,
        maskImage: "radial-gradient(ellipse at 50% 0%, #000 0%, rgba(0,0,0,0.6) 45%, transparent 80%)",
        WebkitMaskImage: "radial-gradient(ellipse at 50% 0%, #000 0%, rgba(0,0,0,0.6) 45%, transparent 80%)",
      }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse ${60 * grow}% ${38 * grow}% at 50% 0%, rgba(255,255,255,0.55), rgba(255,255,255,0.08) 55%, transparent 75%)` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 70 }).map((_, i) => {
          const x = random(`dx${i}`) * W;
          const sp = 40 + random(`ds${i}`) * 90;
          const y = H - ((random(`dy${i}`) * H + t * sp) % H);
          const r = 1.5 + random(`dr${i}`) * 3.5;
          const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * 2 + i));
          return <circle key={i} cx={x + Math.sin(t + i) * 12} cy={y} r={r} fill="#fff" opacity={tw * (1 - y / H) * 0.9} />;
        })}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.75) 100%)" }} />
    </AbsoluteFill>
  );
};
