import React from "react";
import { AbsoluteFill, OffthreadVideo, Img, staticFile, useCurrentFrame, interpolate, Sequence } from "remotion";
import { W, H, corte } from "../tokens";
import { sec } from "../util";

// B-roll treatments measured on the reference (classify_shots.py + frames):
//  split  : clip fills the TOP part (0 → seam), speaker below; caption pill sits on the seam. hard cut in/out.
//  window : clip inside a rounded window with heavy inner vignette over the dark HUD scene; slow push-in.
//  full   : full-bleed cover (not used by this reference, available for other styles)
export type BRollClip = { src: string; from: number; to: number; treatment: "split" | "window" | "full"; push?: number; focus?: { x: number; y: number } };  // focus from scripts/focus_point.py
export const SPLIT_SEAM = 0.46;

const Clip: React.FC<{ c: BRollClip }> = ({ c }) => {
  const f = useCurrentFrame();                         // local to the Sequence
  const len = sec(c.to) - sec(c.from);
  const s = interpolate(f, [0, len], [1.0, 1 + (c.push ?? 0.06)]);
  const fx = (c.focus?.x ?? 0.5) * 100, fy = (c.focus?.y ?? 0.5) * 100;
  // reframe on the subject (objectPosition) and push in TOWARD it (transformOrigin)
  const isImg = /\.(jpe?g|png|webp)$/i.test(c.src);
  // photos get a Ken Burns: slower, slightly deeper push + a small drift so they never look frozen
  const ps = isImg ? interpolate(f, [0, len], [1.04, 1.04 + (c.push ?? 0.1)]) : s;
  const drift = isImg ? interpolate(f, [0, len], [-1.5, 1.5]) : 0;
  const st: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: `${fx}% ${fy}%`, transform: `translateX(${drift}%) scale(${ps})`, transformOrigin: `${fx}% ${fy}%` };
  const video = isImg ? <Img src={staticFile(c.src)} style={st} /> : <OffthreadVideo src={staticFile(c.src)} muted style={st} />;
  if (c.treatment === "split")
    return <div style={{ position: "absolute", left: 0, top: 0, width: W, height: SPLIT_SEAM * H, overflow: "hidden" }}>{video}</div>;
  if (c.treatment === "window") {
    const fin = corte.seco ? 1 : interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", left: 140, top: 520, width: 800, height: 960, borderRadius: 64, overflow: "hidden", opacity: fin }}>
        {video}
        <div style={{ position: "absolute", inset: 0, borderRadius: 64, boxShadow: "inset 0 0 140px 50px rgba(0,0,0,0.92)" }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(0,0,0,0.5) 100%)" }} />
      </div>
    );
  }
  return <AbsoluteFill>{video}</AbsoluteFill>;
};

export const BRoll: React.FC<{ clips: BRollClip[] }> = ({ clips }) => (
  <>
    {clips.map((c, i) => (
      <Sequence key={i} from={sec(c.from)} durationInFrames={sec(c.to) - sec(c.from)} layout="none">
        <Clip c={c} />
      </Sequence>
    ))}
  </>
);
