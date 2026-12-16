import React from "react";
import { OffthreadVideo, staticFile, useCurrentFrame, interpolate, Easing } from "remotion";
import { W, H, FPS } from "../tokens";
import { SPLIT_SEAM } from "./BRoll";

// ------------------------------------------------------------------
// Speaker — talking-head layer with face-locked framing and zoom grammar
//  • face track (scripts/face_track.py) keeps the face at a fixed screen point
//  • base zoom + "punch" events (zoom in on hero words, zoom out on breathers)
//  • layout "split" moves the speaker into the bottom part under a split B-roll
// One continuous <OffthreadVideo> carries the speech audio for the whole edit.
// ------------------------------------------------------------------
export type FacePt = { t: number; x: number; y: number; w: number };
export type Zoom = { from: number; to: number; scale: number; snap?: boolean }; // snap = cut-zoom (2f) vs eased (10f)

type Props = {
  src: string; face: FacePt[]; zooms: Zoom[]; base?: number;
  splits?: { from: number; to: number }[];   // time ranges where the speaker sits under a split B-roll
  faceY?: number;                            // where the face should sit (fraction of frame height) in full layout
};

const faceAt = (face: FacePt[], t: number) => {
  if (t <= face[0].t) return face[0];
  for (let i = 1; i < face.length; i++) if (face[i].t >= t) {
    const a = face[i - 1], b = face[i], k = (t - a.t) / (b.t - a.t);
    return { t, x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, w: a.w + (b.w - a.w) * k };
  }
  return face[face.length - 1];
};

// camera for time t (shared by the renderer and by text placement, so text knows where the face is)
export const speakerXform = (t: number, face: FacePt[], zooms: Zoom[], base = 1.18, splits: { from: number; to: number }[] = [], faceY = 0.34) => {
  const f = t * FPS;
  // zoom: base + slow push (2% per 10 s) + active event, eased in/out
  let s = base * (1 + 0.002 * t);
  for (const z of zooms) {
    const a = z.from * FPS, b = z.to * FPS, d = z.snap ? 2 : 10;
    const k = interpolate(f, [a - d, a, b - 6, b], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.33, 0, 0.2, 1) });
    if (k > 0) s = s + (z.scale - base) * k;
  }
  const split = splits.some((r) => t >= r.from && t < r.to);
  const fc = faceAt(face, t);
  const cy = split ? SPLIT_SEAM * H : 0, ch = split ? H - SPLIT_SEAM * H : H;
  const targetX = W * 0.5, targetY = split ? ch * 0.42 : H * faceY;
  let tx = targetX - s * fc.x * W, ty = targetY - s * fc.y * H;
  tx = Math.min(0, Math.max(W - s * W, tx));             // never reveal an edge
  ty = Math.min(0, Math.max(ch - s * H, ty));
  return { s, tx, ty, cy, ch, fc };
};

// on-screen chin line (px). Haar face box ~ brows..mouth; chin sits ~0.62 box below its centre.
export const chinAt = (t: number, face: FacePt[], zooms: Zoom[], base = 1.18) => {
  const { s, ty, cy, fc } = speakerXform(t, face, zooms, base);
  return cy + ty + s * (fc.y * H + 0.62 * fc.w * W);
};
// lowest chin over a window — text placed under it never touches the face while the camera moves
export const chinMax = (from: number, to: number, face: FacePt[], zooms: Zoom[], base = 1.18) => {
  let m = 0;
  for (let t = from; t <= to; t += 1 / FPS) m = Math.max(m, chinAt(t, face, zooms, base));
  return m;
};

export const Speaker: React.FC<Props> = ({ src, face, zooms, base = 1.18, splits = [], faceY = 0.34 }) => {
  const f = useCurrentFrame(); const t = f / FPS;
  const { s, tx, ty, cy, ch } = speakerXform(t, face, zooms, base, splits, faceY);
  return (
    <div style={{ position: "absolute", left: 0, top: cy, width: W, height: ch, overflow: "hidden" }}>
      <OffthreadVideo src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${s})` }} />
      {/* low-key finishing: darken edges + lower third so white text keeps contrast (reference look) */}
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 75% 60% at 50% 35%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)" }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.38) 62%, rgba(0,0,0,0.25) 100%)" }} />
    </div>
  );
};
