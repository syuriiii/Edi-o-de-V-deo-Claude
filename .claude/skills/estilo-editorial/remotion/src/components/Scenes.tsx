import React from "react";
import { useCurrentFrame, interpolate, spring, AbsoluteFill, staticFile } from "remotion";
import { W, H, FPS, fonts, color, corte } from "../tokens";
import { sec, easeOut, enter, measure } from "../util";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
// in/out envelope for a scene window [from, to] (seconds)
const useEnv = (from: number, to: number, fin = 6, fout = 6) => {
  const f = useCurrentFrame();
  const vis = f >= sec(from) && f < sec(to);
  const a = interpolate(f, [sec(from), sec(from) + fin], [0, 1], clamp);
  const b = interpolate(f, [sec(to) - fout, sec(to)], [1, 0], clamp);
  return { f, vis, env: corte.seco ? 1 : Math.min(a, b), local: f - sec(from) };
};

// ---------- HUD furniture shared by the motion scenes (the "UNFOLD 2010TX" technical frame) ----------
const Hud: React.FC<{ ink: string }> = ({ ink }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    <g fill={ink} style={{ font: `700 22px "${fonts.small}"`, letterSpacing: 4 }}>
      <text transform={`translate(70 520) rotate(-90)`}>UNFOLD 2010TX</text>
      <text transform={`translate(1030 1500) rotate(-90)`}>UNFOLD 2010TX</text>
      <text x={1012} y={350} style={{ font: `600 20px "${fonts.small}"` }}>11</text>
      <text x={40} y={1010} style={{ font: `600 20px "${fonts.small}"` }}>21</text>
      <text x={1012} y={1820} style={{ font: `600 20px "${fonts.small}"` }}>12</text>
    </g>
    <path d="M1020 380 l8 22 h-16z M48 1030 l8 22 h-16z" fill={ink} />
    {/* crosshair-globe at top */}
    <g stroke={ink} strokeWidth={2} fill="none" transform="translate(540 120)">
      <ellipse rx={30} ry={18} /><ellipse rx={12} ry={18} /><line x1={-44} x2={44} y1={0} y2={0} />
    </g>
    {/* fine print footer */}
    <g fill={ink} opacity={0.8}>
      {Array.from({ length: 22 }).map((_, i) => <rect key={i} x={330 + i * 19} y={1700} width={12 + ((i * 7) % 5)} height={6} rx={1} />)}
      {Array.from({ length: 16 }).map((_, i) => <rect key={`b${i}`} x={380 + i * 21} y={1716} width={14} height={4} rx={1} opacity={0.6} />)}
    </g>
  </svg>
);
const Grid: React.FC<{ line: string; step?: number }> = ({ line, step = 90 }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    {Array.from({ length: Math.ceil(W / step) + 1 }).map((_, i) => <line key={`v${i}`} x1={i * step} x2={i * step} y1={0} y2={H} stroke={line} strokeWidth={i % 3 === 0 ? 2 : 1} />)}
    {Array.from({ length: Math.ceil(H / step) + 1 }).map((_, i) => <line key={`h${i}`} y1={i * step} y2={i * step} x1={0} x2={W} stroke={line} strokeWidth={i % 3 === 0 ? 2 : 1} />)}
  </svg>
);

export const DarkHudScene: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { vis, env } = useEnv(from, to, 8, 4);
  if (!vis) return null;
  return (
    <AbsoluteFill style={{ background: "#050505", opacity: env }}>
      <Grid line="rgba(255,255,255,0.045)" step={135} />
      <Hud ink="rgba(255,255,255,0.22)" />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.75) 100%)" }} />
    </AbsoluteFill>
  );
};

// white technical paper; enters with a white bloom (the reference blooms from the previous shot)
export const WhiteGridScene: React.FC<{ from: number; to: number; arcs?: boolean }> = ({ from, to, arcs }) => {
  const { vis, env, local } = useEnv(from, to, 7, 3);
  if (!vis) return null;
  const rot = local * 0.08;
  return (
    <AbsoluteFill style={{ background: color.light.bg, opacity: env }}>
      <Grid line="rgba(0,0,0,0.055)" />
      {arcs && (
        <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          <g fill="none" stroke="rgba(0,0,0,0.28)" strokeWidth={2.5} transform={`rotate(${rot} 540 960)`}>
            <circle cx={1450} cy={-200} r={1250} />
            <circle cx={-300} cy={1300} r={1150} />
            <circle cx={540} cy={3050} r={1450} />
          </g>
        </svg>
      )}
      <Hud ink="rgba(0,0,0,0.35)" />
    </AbsoluteFill>
  );
};

export const Flash: React.FC<{ at: number; dur?: number }> = ({ at, dur = 10 }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [sec(at) - dur / 2, sec(at), sec(at) + dur / 2], [0, 1, 0], clamp);
  if (o <= 0) return null;
  return <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 50%, #fff 30%, rgba(255,255,255,0.85) 70%)", opacity: o, mixBlendMode: "screen" }} />;
};

// ---------- S2: social post card with "prohibited" mark (Ela está trabalhando contra você) ----------
export const PhotoCardScene: React.FC<{ from: number; to: number; ringAt: number; banAt: number }> = ({ from, to, ringAt, banAt }) => {
  const { f, vis, env, local } = useEnv(from, to, 1, 5);
  if (!vis) return null;
  const p = spring({ frame: local, fps: FPS, config: { damping: 16, stiffness: 90 } });
  const blur = interpolate(local, [0, 12], [18, 0], clamp);
  const rot = interpolate(p, [0, 1], [-24, -8]);
  const sc = interpolate(p, [0, 1], [1.5, 1]);
  const settle = interpolate(f, [sec(ringAt), sec(ringAt) + 14], [0, 1], { ...clamp, easing: easeOut });
  const cardRot = rot + settle * 8;   // straightens when the ring appears
  const cardSc = sc * (1 - 0.18 * settle);
  const ring = interpolate(f, [sec(ringAt), sec(ringAt) + 18], [0, 1], { ...clamp, easing: easeOut });
  const ban = interpolate(f, [sec(banAt), sec(banAt) + 10], [0, 1], { ...clamp, easing: easeOut });
  const cx = 540, cy = 1100, R = 300;
  const dots = 64;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: env }}>
      <defs>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="46" /></filter>
        <linearGradient id="portrait" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#d9d9d9" /><stop offset="1" stopColor="#8d8d8d" /></linearGradient>
        <pattern id="pix" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="22" height="22" fill="none" stroke="rgba(0,0,0,0.12)" /></pattern>
      </defs>
      {/* dotted orbit ring */}
      <g opacity={ring} style={{ filter: "drop-shadow(0 0 10px rgba(255,255,255,0.9))" }}>
        {Array.from({ length: dots }).map((_, i) => {
          if (i / dots > ring) return null;
          const a = (i / dots) * Math.PI * 2 - Math.PI / 2 + local * 0.01;
          return <circle key={i} cx={cx + Math.cos(a) * R} cy={cy + Math.sin(a) * R} r={4.5} fill="#fff" />;
        })}
      </g>
      <g transform={`translate(${cx} ${cy}) rotate(${cardRot}) scale(${cardSc})`} style={{ filter: `blur(${blur}px)` }}>
        <rect x={-210} y={-270} width={420} height={540} rx={14} fill="#fff" filter="url(#glow)" opacity={0.9} />
        <rect x={-190} y={-250} width={380} height={500} rx={14} fill="#fff" />
        <circle cx={-155} cy={-222} r={14} fill="#ddd" stroke="#bbb" />
        <text x={-130} y={-215} fill="#222" style={{ font: `700 18px "${fonts.small}"` }}>FOTO PROFISSIONAL</text>
        <rect x={-172} y={-195} width={344} height={300} fill="url(#portrait)" />
        {/* real portrait from the stock bank (/v1/resources), greyscale + pixelated like the reference */}
        <image href={staticFile("card_portrait.jpg")} x={-172} y={-195} width={344} height={300} preserveAspectRatio="xMidYMid slice" />
        <rect x={-172} y={-195} width={344} height={300} fill="url(#pix)" />
        <g fill="none" stroke="#333" strokeWidth={3}><circle cx={-160} cy={135} r={9} /><path d="M-135 128 h16 v14 h-16z" /><path d="M150 125 v22 l-8 -6 l-8 6 v-22z" /></g>
        <text x={-170} y={180} fill="#333" style={{ font: `600 16px "${fonts.small}"` }}>2.332 likes</text>
        <text x={-170} y={205} fill="#777" style={{ font: `500 14px "${fonts.small}"` }}>Your Title Here  #hashtag</text>
        {/* red prohibited sign drawn on */}
        <g opacity={ban > 0 ? 1 : 0} transform="translate(0 -45)" style={{ filter: "drop-shadow(0 0 14px rgba(255,40,40,0.85))" }}>
          <circle r={110} fill="none" stroke={color.red} strokeWidth={22} strokeDasharray={691} strokeDashoffset={691 * (1 - ban)} strokeLinecap="round" transform="rotate(-90)" />
          <line x1={-78} y1={-78} x2={-78 + 156 * Math.min(1, Math.max(0, ban * 2 - 1))} y2={-78 + 156 * Math.min(1, Math.max(0, ban * 2 - 1))} stroke={color.red} strokeWidth={22} strokeLinecap="round" />
        </g>
      </g>
    </svg>
  );
};

// ---------- S5: orange board + torn notepad with handwritten checklist ----------
export const NoteCardScene: React.FC<{ from: number; to: number; items: { w: string; at: number }[]; finale: { text: string; at: number } }> = ({ from, to, items, finale }) => {
  const { f, vis, env, local } = useEnv(from, to, 1, 5);
  if (!vis) return null;
  const pop = spring({ frame: local, fps: FPS, config: { damping: 14, stiffness: 120 } });
  const fin = interpolate(f, [sec(finale.at) - 4, sec(finale.at) + 10], [0, 1], { ...clamp, easing: easeOut });
  const fly = interpolate(f, [sec(finale.at) - 2, sec(finale.at) + 12], [0, 1], { ...clamp, easing: (t) => t * t });
  const zoom = 1 + 0.32 * fin;
  const list = `italic 500 40px "${fonts.list}"`;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: env }}>
      <g transform={`translate(540 1000) scale(${pop * zoom}) translate(0 ${-40 * fin})`}>
        <rect x={-210} y={-240} width={420} height={480} rx={4} fill={color.accentOrange} />
        <rect x={-210} y={-240} width={420} height={480} rx={4} fill="url(#noise)" opacity={0.08} />
        {/* notepad (flies off left at the finale) */}
        <g transform={`translate(${-900 * fly} ${-80 * fly}) rotate(${-4 - 30 * fly})`}>
          <path d="M-150 -190 L140 -195 L150 120 Q120 150 60 165 L-140 170 Z" fill="#f8f8f6" />
          {Array.from({ length: 14 }).map((_, i) => <line key={i} x1={-140} x2={142} y1={-150 + i * 22} y2={-150 + i * 22} stroke="#c9d6e8" strokeWidth={1.5} />)}
          <path d="M60 165 Q120 150 150 120 Q110 120 95 135 Q75 150 60 165Z" fill="#e1e1dc" />
          <circle cx={-120} cy={-170} r={14} fill="#3c8f6b" /><circle cx={-124} cy={-174} r={5} fill="#7fd1a8" />
          {items.map((it, i) => {
            // handwriting: reveal characters progressively from the spoken moment
            const n = Math.floor(interpolate(f, [sec(it.at) - 2, sec(it.at) + 10], [0, it.w.length + 2], clamp));
            const s = ("- " + it.w).slice(0, n);
            return <text key={i} x={-110} y={-110 + i * 44} fill="#1d1d1d" style={{ font: list, letterSpacing: -2 }} transform={`rotate(-2 -110 ${-110 + i * 44})`}>{s.replace("- ", "-")}</text>;
          })}
        </g>
        <g opacity={fin} style={{ filter: `blur(${(1 - fin) * 8}px)` }}>
          <text x={-170} y={10} fill="#2a1d14" style={{ font: `400 76px "${fonts.hand}"` }}>{finale.text.split(" ")[0]}</text>
          <text x={-162} y={74} fill="#3b2a1e" style={{ font: `400 58px "${fonts.stamp}"`, letterSpacing: 0 }}>{finale.text.split(" ").slice(1).join(" ")}</text>
        </g>
      </g>
    </svg>
  );
};

// ---------- S8: rounded photo window (stands in for the B-roll) ----------
export const PhotoFrameScene: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { vis, env, local } = useEnv(from, to, 8, 4);
  if (!vis) return null;
  const s = interpolate(local, [0, 120], [1.06, 1.0], clamp);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <div style={{ position: "absolute", left: 150, top: 560, width: 780, height: 900, borderRadius: 60, overflow: "hidden", transform: `scale(${s})`,
        boxShadow: "0 0 120px 40px rgba(0,0,0,0.9) inset", background: "radial-gradient(circle at 62% 30%, #fff8ea 0 10%, #f3b866 11% 22%, #a8682a 40%, #3a2412 75%, #140b05 100%)" }}>
        <div style={{ position: "absolute", left: 470, top: 140, width: 240, height: 240, borderRadius: "50%", background: "radial-gradient(circle, #fff 0 55%, rgba(255,255,255,0.0) 72%)", opacity: 0.9 }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.55) 100%)" }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- S11: CTA glass button with spark ----------
export const CTAButton: React.FC<{ from: number; to: number; text: string; y?: number }> = ({ from, to, text, y = 0.555 }) => {
  const { f, vis, env, local } = useEnv(from, to, 1, 5);
  if (!vis) return null;
  const p = spring({ frame: local, fps: FPS, config: { damping: 12, stiffness: 160 } });
  const glow = interpolate(local, [0, 6, 22], [0, 1, 0], clamp);
  const font = `700 40px "${fonts.small}"`;
  const bw = measure(text, font).width + 70, bh = 92, cy = y * H;
  const spark = 0.6 + 0.4 * Math.sin(f / 4);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: env }}>
      <defs><filter id="bglow"><feGaussianBlur stdDeviation="24" /></filter></defs>
      <g transform={`translate(540 ${cy}) scale(${0.7 + 0.3 * p})`} opacity={Math.min(1, p * 1.5)}>
        <rect x={-bw / 2 - 30} y={-bh / 2 - 30} width={bw + 60} height={bh + 60} rx={40} fill="#fff" opacity={glow * 0.8} filter="url(#bglow)" />
        <rect x={-bw / 2} y={-bh / 2} width={bw} height={bh} rx={18} fill="rgba(28,28,28,0.92)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
        <text x={0} y={14} textAnchor="middle" fill="#fff" style={{ font }}>{text}</text>
      </g>
      <g transform={`translate(540 ${y > 0.65 ? cy + 140 : cy - 250})`} opacity={p}>
        <circle r={34} fill="#fff" opacity={0.15 * spark} filter="url(#bglow)" />
        <circle r={13} fill="#fff" opacity={0.95} />
      </g>
    </svg>
  );
};

export const FadeToBlack: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [sec(from), sec(to)], [0, 1], clamp);
  return o > 0 ? <AbsoluteFill style={{ background: "#000", opacity: o }} /> : null;
};

// plain black (no HUD) — the quietest card; good before/after a busy scene
export const BlackScene: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { vis, env } = useEnv(from, to, 6, 4);
  if (!vis) return null;
  return <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #121212 0%, #000 75%)", opacity: env }} />;
};

// the speaker stays, but blurred + darkened behind the text: keeps presence without the face competing
export const BlurSpeakerScene: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { vis, env } = useEnv(from, to, 8, 6);
  if (!vis) return null;
  return <AbsoluteFill style={{ backdropFilter: `blur(${26 * env}px) brightness(${1 - 0.55 * env})`, WebkitBackdropFilter: `blur(${26 * env}px) brightness(${1 - 0.55 * env})` }} />;
};
