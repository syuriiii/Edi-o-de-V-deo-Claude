import React from "react";
import { useCurrentFrame, interpolate, spring } from "remotion";
import { W, H, FPS, fonts, type, motion } from "../tokens";
import { enter, exitP, sec, measure } from "../util";
import type { Word } from "./HeroStack";

// Plain line captions (between stacks): Radio Canada Big 600, centered, word-by-word.
// A chunk replaces the previous one (no scrolling karaoke).
export type Chunk = Word[];
const capFont = () => `${type.captionWeight} ${type.captionSize}px "${fonts.small}"`;

export const LineCaptions: React.FC<{ chunks: Chunk[]; out: number; y?: number; light?: boolean }> = ({ chunks, out, y = 0.47, light }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  let ci = -1;
  chunks.forEach((c, i) => { if (t >= c[0].at - motion.lead / FPS) ci = i; });
  if (ci < 0 || t > out) return null;
  const chunk = chunks[ci];
  const space = measure(" ", capFont()).width;
  const widths = chunk.map((w) => measure(w.w, capFont()).width);
  const total = widths.reduce((a, b) => a + b, 0) + space * (widths.length - 1);
  let x = W / 2 - total / 2;
  const ex = exitP(frame, out, 4);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: 1 - ex }}>
      {chunk.map((w, i) => {
        const q = enter(frame, w.at, motion.smallIn);
        const el = (
          <text key={i} x={x} y={y * H + (1 - q) * 8} fill={light ? "#141414" : "#fff"} opacity={q}
            style={{ font: capFont(), filter: `blur(${(1 - q) * 5}px)${light ? "" : " drop-shadow(0 2px 10px rgba(0,0,0,.6))"}` }}>{w.w}</text>
        );
        x += widths[i] + space;
        return el;
      })}
    </svg>
  );
};

// Glass pill caption (the split-screen captions "eu entendo", "de carreira,"...)
export const PillCaptions: React.FC<{ chunks: { text: string; at: number }[]; out: number; y?: number }> = ({ chunks, out, y = 0.5 }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  let ci = -1;
  chunks.forEach((c, i) => { if (t >= c.at - motion.lead / FPS) ci = i; });
  if (ci < 0 || t > out) return null;
  const f = `600 46px "${fonts.small}"`;
  const wNow = measure(chunks[ci].text, f).width + 64;
  const wPrev = ci > 0 ? measure(chunks[ci - 1].text, f).width + 64 : wNow * 0.6;
  const sp = spring({ frame: frame - (sec(chunks[ci].at) - motion.lead), fps: FPS, config: { damping: 18, stiffness: 220 } });
  const bw = interpolate(sp, [0, 1], [wPrev, wNow]);
  const q = enter(frame, chunks[ci].at, 5);
  const appear = enter(frame, chunks[0].at, 8);
  const ex = exitP(frame, out, 5);
  const bh = 82, cy = y * H;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: appear * (1 - ex) }}>
      <defs>
        <linearGradient id="pillg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2a2a2a" stopOpacity="0.92" />
          <stop offset="1" stopColor="#111" stopOpacity="0.92" />
        </linearGradient>
      </defs>
      <rect x={W / 2 - bw / 2} y={cy - bh / 2} width={bw} height={bh} rx={18} fill="url(#pillg)" stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
      <text x={W / 2} y={cy + 16} textAnchor="middle" fill="#fff" opacity={q} style={{ font: f, filter: `blur(${(1 - q) * 4}px)` }}>{chunks[ci].text}</text>
    </svg>
  );
};
