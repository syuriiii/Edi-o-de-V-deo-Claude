import React, { useMemo } from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { W, H, FPS, fonts, type, stack, motion, color } from "../tokens";
import { enter, exitP, sec, measure, charXs, rand } from "../util";

// ------------------------------------------------------------------
// HeroStack — the signature "editorial serif stack":
//   small sans line (top-left)  /  BIG italic serif hero  /  small sans line (bottom-right)
// Rules encoded here (see STYLE.md §3):
//   • small text has a CONSTANT size; hero is sized to ~66% frame width (capped)
//   • top small baseline sits on the hero x-height line (touching lowercase tops)
//   • bottom small cap-top tucks just under the hero baseline
//   • top line DODGES hero ascenders (d, f, t, l, h, b, k): words jump over the stems
//   • small words fade/blur in 2f before spoken; hero blurs in; light sweep after landing
// ------------------------------------------------------------------

export type Word = { w: string; at: number };
export type Row =
  | { kind: "small"; words: Word[]; align?: "left" | "right" | "center"; scramble?: boolean }
  | { kind: "hero"; words: Word[]; sweep?: boolean }
  | { kind: "heavy"; words: Word[] };

type Props = { rows: Row[]; out?: number; theme?: "dark" | "light"; centerY?: number; debug?: boolean; topMin?: number; bottomMax?: number };

const heroFont = (s: number) => `italic ${type.heroWeight} ${s}px "${fonts.hero}"`;
const smallFont = () => `${type.smallWeight} ${type.smallSize}px "${fonts.small}"`;
const heavyFont = (s: number) => `900 ${s}px "${fonts.heavy}"`;

// where each ascender stem sits inside its glyph advance (fraction of advance), Playfair italic
// obstacles the top line must not collide with: ascender stems, f hook, t spike, i/j dots, accents
const STEMS: Record<string, [number, number]> = {
  b: [0.05, 0.55], d: [0.55, 1.05], f: [0.25, 1.0], h: [0.05, 0.55], k: [0.05, 0.55], l: [0.15, 0.75], t: [0.3, 0.62],
  i: [0.45, 0.85], j: [0.45, 0.85], "í": [0.3, 0.9], "é": [0.3, 0.9], "á": [0.3, 0.9], "ó": [0.3, 0.9], "ú": [0.3, 0.9],
  "â": [0.25, 0.9], "ê": [0.25, 0.9], "ô": [0.25, 0.9], "ã": [0.25, 0.9], "õ": [0.25, 0.9], "à": [0.3, 0.9],
};
const SOFT = new Set(["b", "d", "h", "k", "l"]); // stems the small text may touch/overlap (reference does)
const SLANT = Math.tan((13 * Math.PI) / 180); // Playfair Display italic angle ≈ 13°

type Placed = { text: string; x: number; at: number; chars?: number[] };
type LaidRow = { row: Row; baseline: number; size: number; font: string; words: Placed[]; inkL: number; inkR: number; asc: number; desc: number; tracking: number };

function layout(rows: Row[], centerY: number, topMin = 0, bottomMax = H): LaidRow[] {
  const sm = measure("H", smallFont());
  const smallCap = sm.asc;
  const space = measure(" ", smallFont()).width;
  const trS = type.smallTracking * type.smallSize;

  // 1) hero size: fit 66% width, capped; all heroes in one stack share the smallest size
  const heroRows = rows.filter((r) => r.kind === "hero");
  let S = type.heroMaxSize;
  for (const r of heroRows) {
    const t = r.words.map((w) => w.w).join(" ");
    const m = measure(t, heroFont(100), type.heroTracking * 100);
    const frac = Math.min(type.heroWidthMax, Math.max(type.heroWidthMin, type.heroWidthBase + type.heroWidthPerChar * t.length));
    S = Math.min(S, (frac * W) / ((m.inkL + m.inkR) / 100));
  }
  S = Math.max(type.heroMinSize, S);
  const xh = measure("x", heroFont(S)).asc;

  // 2) vertical rhythm (baselines relative to first row)
  const laid: LaidRow[] = rows.map((row) => {
    const text = row.words.map((w) => w.w).join(" ");
    if (row.kind === "hero") {
      const tr = type.heroTracking * S; const m = measure(text, heroFont(S), tr);
      return { row, baseline: 0, size: S, font: heroFont(S), words: [], inkL: 0, inkR: 0, asc: Math.max(m.asc, xh), desc: m.desc, tracking: tr };
    }
    if (row.kind === "heavy") {
      const m100 = measure(text, heavyFont(100), type.heavyTracking * 100);
      const hs = Math.min(400, (0.84 * W) / ((m100.inkL + m100.inkR + 17 * (row.words.length - 1)) / 100));
      const tr = type.heavyTracking * hs; const m = measure(text, heavyFont(hs), tr);
      return { row, baseline: 0, size: hs, font: heavyFont(hs), words: [], inkL: 0, inkR: 0, asc: m.asc, desc: m.desc, tracking: tr };
    }
    const m = measure(text, smallFont(), trS);
    return { row, baseline: 0, size: type.smallSize, font: smallFont(), words: [], inkL: 0, inkR: 0, asc: Math.max(m.asc, smallCap), desc: m.desc, tracking: trS };
  });
  for (let i = 1; i < laid.length; i++) {
    const a = laid[i - 1], b = laid[i];
    let d = 0;
    if (a.row.kind === "small" && b.row.kind === "hero") d = xh + stack.gapTop * S + (i >= 2 && laid[i - 2].row.kind === "hero" ? 0.12 * S : 0);
    else if (a.row.kind === "hero" && b.row.kind === "small") d = smallCap + stack.gapBottom * S;
    else if (a.row.kind === "small" && b.row.kind === "small") d = type.smallSize * stack.smallLineHeight;
    else if (a.row.kind === "hero" && b.row.kind === "hero") d = S * 0.8;
    else if (b.row.kind === "heavy") d = b.asc + type.smallSize * 0.18;
    else d = a.desc + b.asc + 10;
    b.baseline = a.baseline + d;
  }
  const top = laid[0].baseline - laid[0].asc, bot = laid[laid.length - 1].baseline + laid[laid.length - 1].desc;
  let off = centerY * H - (top + bot) / 2;
  if (top + off < topMin) off = topMin - top;            // keep clear of the face
  if (bot + off > bottomMax) off = bottomMax - bot;      // but never into the platform UI (wins)
  laid.forEach((l) => (l.baseline += off));

  // 3) horizontal: big rows centered on ink; small rows anchored to the adjacent hero
  for (const l of laid) {
    if (l.row.kind === "small") continue;
    const text = l.row.words.map((w) => w.w).join(" ");
    const m = measure(text, l.font, l.tracking);
    const x0 = W / 2 - (m.inkR - m.inkL) / 2; // text origin so the INK is optically centered
    const xs = charXs(text, l.font, l.tracking);
    // heavy caps at -0.07em tracking swallow the word space ("POR QUÊ" read as "PORQUÊ"): open it up
    const gap = l.row.kind === "heavy" ? 0.17 * l.size : 0;
    const shift = (gap * (l.row.words.length - 1)) / 2;
    let ci = 0;
    l.words = l.row.words.map((w, wi) => { const p = { text: w.w, x: x0 - shift + wi * gap + xs[ci], at: w.at, chars: xs }; ci += w.w.length + 1; return p; });
    l.inkL = x0 - shift - m.inkL; l.inkR = x0 + shift + m.inkR;
    (l as any).x0 = x0; (l as any).xs = xs; (l as any).text = text;
  }
  laid.forEach((l, i) => {
    if (l.row.kind !== "small") return;
    // anchor: next big row if any big row is below, else previous big row
    // anchor: a small row hangs from the hero ABOVE it (right-aligned) if there is one and it is
    // the row right before; otherwise it sits on the next hero below (left-aligned, dodging).
    let ai = -1;
    if (i > 0 && laid[i - 1].row.kind !== "small") ai = i - 1;
    else ai = laid.findIndex((o, j) => j > i && o.row.kind !== "small");
    if (ai === -1) for (let j = i - 1; j >= 0; j--) if (laid[j].row.kind !== "small") { ai = j; break; }
    const above = ai > i;
    const A = laid[ai];
    const align = l.row.align ?? (A.row.kind === "heavy" ? "center" : above ? "left" : "right");
    const widths = l.row.words.map((w) => measure(w.w, l.font, l.tracking).width);
    const total = widths.reduce((s, w) => s + w, 0) + space * (widths.length - 1);
    let x = align === "left" ? A.inkL + stack.topIndent * A.size : align === "right" ? A.inkR - stack.bottomIndent * A.size - total : W / 2 - total / 2;
    // ascender dodge: only for a line sitting directly on top of a hero
    const stems: [number, number, boolean][] = []; // [x0, x1, soft]
    if (above && ai === i + 1 && A.row.kind === "hero") {
      const t: string = (A as any).text, xs: number[] = (A as any).xs, x0: number = (A as any).x0;
      const shift = SLANT * (xh + smallCap * 0.5);
      for (let c = 0; c < t.length; c++) {
        const f = STEMS[t[c]] ?? (/[A-ZÀ-Ý]/.test(t[c]) ? [0, 1] as [number, number] : null);
        if (!f) continue;
        const adv = xs[c + 1] - xs[c] - A.tracking;
        stems.push([x0 + xs[c] + f[0] * adv + shift, x0 + xs[c] + f[1] * adv + shift, SOFT.has(t[c])]);
      }
    }
    const pad = stack.dodgePad * type.smallSize;
    const limit = A.inkR + 0.1 * A.size;
    // try: avoid all obstacles -> avoid hard only -> no dodge. A pass fails if the line
    // starts past 40% of the hero or a word runs past the hero's right edge.
    const place = (useSoft: boolean | null, startOnly = false) => {
      let xx = x; const out: Placed[] = [];
      for (let k = 0; k < l.row.words.length; k++) {
        let moved = useSoft !== null && (!startOnly || k === 0);
        while (moved) {
          moved = false;
          for (const [s0, s1, soft] of stems) {
            if (soft && !useSoft) continue;
            const reach = startOnly ? Math.min(widths[k], type.smallSize * 0.6) : widths[k]; // startOnly: just clear the first letters
            if (xx < s1 + pad && xx + reach > s0 - pad) { xx = s1 + pad; moved = true; }
          }
        }
        out.push({ text: l.row.words[k].w, x: xx, at: l.row.words[k].at, chars: charXs(l.row.words[k].w, l.font, l.tracking) });
        xx += widths[k] + space;
      }
      const ok = out[0].x <= A.inkL + 0.4 * (A.inkR - A.inkL) && xx - space <= limit;
      return { out, ok, end: xx };
    };
    let res = place(true);
    if (!stems.length || !res.ok) {
      const r2 = place(false);
      if (r2.ok) res = r2; else { const r3 = place(false, true); res = r3.ok ? r3 : place(null); }
    }
    l.words = res.out;
    x = res.end;
    l.inkL = l.words[0].x; l.inkR = x - space;
  });
  return laid;
}

export const HeroStack: React.FC<Props> = ({ rows, out, theme = "dark", centerY = stack.centerY, debug, topMin, bottomMax }) => {
  const frame = useCurrentFrame();
  const laid = useMemo(() => layout(rows, centerY, topMin, bottomMax), [rows, centerY, topMin, bottomMax]);
  const first = Math.min(...rows.flatMap((r) => r.words.map((w) => w.at)));
  if (frame < sec(first) - motion.lead - 1 || (out != null && frame > sec(out))) return null;
  const C = color[theme];
  const ex = exitP(frame, out);
  const uid = `hs${sec(first)}`;

  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: 1 - ex, filter: ex > 0 ? `blur(${ex * 14}px)` : undefined }}>
      <defs>
        <linearGradient id={`${uid}-hero`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={C.heroFrom} />
          <stop offset="1" stopColor={C.heroTo} />
        </linearGradient>
      </defs>
      {laid.map((l, ri) => {
        if (l.row.kind === "small") {
          const sc = (l.row as any).scramble;
          return l.words.map((p, wi) => {
            if (sc) {
              return p.text.split("").map((ch, ci) => {
                const d = rand(ri * 100 + wi * 17 + ci, 3) * motion.scrambleSpan;
                const q = enter(frame, p.at + d / FPS, 3);
                return <text key={`${ri}-${wi}-${ci}`} x={p.x + p.chars![ci]} y={l.baseline} fill={C.text} opacity={q}
                  style={{ font: l.font }}>{ch}</text>;
              });
            }
            const q = enter(frame, p.at, motion.smallIn);
            return (
              <text key={`${ri}-${wi}`} x={p.x} y={l.baseline + (1 - q) * motion.smallRise} fill={C.text} opacity={q}
                style={{ font: l.font, letterSpacing: l.tracking, filter: `blur(${(1 - q) * motion.smallBlur}px)${theme === "dark" ? " drop-shadow(0 2px 8px rgba(0,0,0,0.55))" : ""}` }}>
                {p.text}
              </text>
            );
          });
        }
        // hero / heavy words
        return l.words.map((p, wi) => {
          const q = enter(frame, p.at, motion.heroIn);
          const op = interpolate(q, [0, 0.35], [0, 1], { extrapolateRight: "clamp" });
          const scale = interpolate(q, [0, 1], [motion.heroScaleFrom, 1]);
          const wW = measure(p.text, l.font, l.tracking).width;
          const cx = p.x + wW / 2, cy = l.baseline - l.asc / 2;
          const lightFill = theme === "light" ? interpolate(q, [0.2, 1], [150, 14], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
          const fill = theme === "light" ? `rgb(${lightFill},${lightFill},${lightFill})` : l.row.kind === "heavy" ? C.text : `url(#${uid}-hero)`;
          const glow = theme === "dark" ? ` drop-shadow(0 0 22px ${C.glow})` : "";
          // light sweep (cool chrome glint) after the word lands
          const sweep = l.row.kind === "hero" && (l.row as any).sweep !== false && theme === "dark";
          const sp = interpolate(frame, [sec(p.at) + motion.sweepDelay, sec(p.at) + motion.sweepDelay + motion.sweepDur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const gid = `${uid}-sw-${ri}-${wi}`;
          const span = wW * 0.5, gx = p.x - span + sp * (wW + 2 * span);
          return (
            <g key={`${ri}-${wi}`} transform={`translate(${cx} ${cy}) scale(${scale}) translate(${-cx} ${-cy})`} opacity={op}
              style={{ filter: `blur(${(1 - q) * motion.heroBlur}px)${glow}` }}>
              <text x={p.x} y={l.baseline} fill={fill} style={{ font: l.font, letterSpacing: l.tracking }}>{p.text}</text>
              {sweep && sp > 0 && sp < 1 && (
                <>
                  <defs>
                    <linearGradient id={gid} gradientUnits="userSpaceOnUse" x1={gx - span / 2} y1={0} x2={gx + span / 2} y2={-span * 0.25}>
                      <stop offset="0" stopColor="#9fd6ff" stopOpacity="0" />
                      <stop offset="0.42" stopColor="#9fd6ff" stopOpacity="0.85" />
                      <stop offset="0.5" stopColor="#ffffff" stopOpacity="1" />
                      <stop offset="0.58" stopColor="#7fb8d6" stopOpacity="0.85" />
                      <stop offset="1" stopColor="#7fb8d6" stopOpacity="0" />
                    </linearGradient>
                  </defs>
                  <text x={p.x} y={l.baseline} fill={`url(#${gid})`} style={{ font: l.font, letterSpacing: l.tracking }}>{p.text}</text>
                </>
              )}
            </g>
          );
        });
      })}
      {debug && laid.map((l, i) => (
        <g key={`d${i}`}>
          <line x1={0} x2={W} y1={l.baseline} y2={l.baseline} stroke="red" strokeWidth={1} />
          <rect x={l.inkL} y={l.baseline - l.asc} width={l.inkR - l.inkL} height={l.asc} fill="none" stroke="lime" />
        </g>
      ))}
    </svg>
  );
};
