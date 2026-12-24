import { interpolate, Easing } from "remotion";
import { FPS, motion } from "./tokens";
export const sec = (s: number) => Math.round(s * FPS);
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
// 0..1 progress of an entrance that starts `lead` frames before time `at` (seconds)
export const enter = (frame: number, at: number, dur: number) =>
  interpolate(frame, [sec(at) - motion.lead, sec(at) - motion.lead + dur], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: easeOut,
  });
export const exitP = (frame: number, out?: number, dur = motion.out) =>
  out == null ? 0 : interpolate(frame, [sec(out) - dur, sec(out)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
// deterministic pseudo-random (scramble reveal must be identical on every render)
export const rand = (i: number, seed = 1) => { const x = Math.sin(i * 12.9898 + seed * 78.233) * 43758.5453; return x - Math.floor(x); };

// ---- text metrics via canvas (fonts must be loaded first: see FontGate) ----
let ctx: CanvasRenderingContext2D | null = null;
const c2d = () => (ctx ??= document.createElement("canvas").getContext("2d")!);
export const measure = (text: string, font: string, trackingPx = 0) => {
  const c = c2d(); c.font = font;
  const m = c.measureText(text);
  return { width: m.width + trackingPx * text.length, asc: m.actualBoundingBoxAscent, desc: m.actualBoundingBoxDescent, inkL: m.actualBoundingBoxLeft, inkR: m.actualBoundingBoxRight + trackingPx * (text.length - 1) };
};
// x position of each char (prefix advance + tracking) — used for ascender dodging
export const charXs = (text: string, font: string, trackingPx: number) => {
  const c = c2d(); c.font = font; const xs: number[] = [];
  for (let i = 0; i <= text.length; i++) xs.push(c.measureText(text.slice(0, i)).width + trackingPx * i);
  return xs;
};
