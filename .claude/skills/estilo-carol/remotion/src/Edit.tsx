import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, interpolate, Easing } from "remotion";
import { FPS, SEGS, ZOOM, CAPS, HLS, IGS, SPLITS, TRANS, Side, Z } from "./plan";
import { FACES } from "./faces";

const W = 1080, H = 1920;
const HL_COLOR = "#FFFFFF"; // destaques brancos (pedido da cliente, v2)
const FONT = "Creato Display";
const T = { cap: 40, hl: 56, full: 138, label: 48, tag: 40, trackCap: -0.02, trackHl: -0.04 };
// margem de segurança: nenhum texto passa daqui, nunca
const MX = 64, MTOP = 170, MBOT = 330;

// ---------------------------------------------------------------- tempo → take, zoom, rosto
const segAt = (t: number) => SEGS.find((s) => t >= s.o0 && t < s.o1) ?? SEGS[SEGS.length - 1];
type Box = { x0: number; y0: number; x1: number; y1: number };
const faceAt = (t: number): Box => {
  const s = segAt(t);
  const fs = FACES.filter((f) => f[0] >= s.o0 && f[0] < s.o1);
  let b: number[];
  if (!fs.length) b = s.face;
  else if (t <= fs[0][0]) b = fs[0].slice(1);
  else if (t >= fs[fs.length - 1][0]) b = fs[fs.length - 1].slice(1);
  else { const i = fs.findIndex((f) => f[0] > t); const p = fs[i - 1], q = fs[i]; const k = (t - p[0]) / (q[0] - p[0]); b = [1, 2, 3, 4].map((j) => p[j] + (q[j] - p[j]) * k); }
  return { x0: b[0], y0: b[1], x1: b[0] + b[2], y1: b[1] + b[3] };
};
const zoomSpan = (t: number): Z | undefined => ZOOM.find((z) => t >= z.t0 && t < z.t1);
const zoomAt = (t: number) => {
  const z = zoomSpan(t); if (!z) return 1;
  const k = (t - z.t0) / Math.max(0.001, z.t1 - z.t0);
  return z.from + (z.to - z.from) * Easing.inOut(Easing.sin)(k);
};
// origem do zoom: centro do rosto no começo do intervalo (fixa no intervalo → sem tremida)
const originAt = (t: number) => {
  const z = zoomSpan(t); const f = faceAt(z ? Math.max(z.t0, segAt(t).o0) + 0.05 : segAt(t).o0 + 0.05);
  return { ox: (f.x0 + f.x1) / 2, oy: (f.y0 + f.y1) / 2 };
};
const toScreen = (b: Box, t: number): Box => {
  const z = zoomAt(t); const { ox, oy } = originAt(t);
  return { x0: ox + (b.x0 - ox) * z, y0: oy + (b.y0 - oy) * z, x1: ox + (b.x1 - ox) * z, y1: oy + (b.y1 - oy) * z };
};
const pop = (t: number, t0: number) => {
  const f = (t - t0) * FPS;
  return { opacity: interpolate(f, [0, 2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
           scale: interpolate(f, [0, 3, 5], [0.9, 1.03, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) };
};

// ---------------------------------------------------------------- medida de texto
let _ctx: CanvasRenderingContext2D | null = null;
const measure = (txt: string, size: number, track: number) => {
  if (!_ctx) _ctx = document.createElement("canvas").getContext("2d");
  _ctx!.font = `500 ${size}px "${FONT}"`;
  return _ctx!.measureText(txt).width + track * size * Math.max(0, txt.length - 1);
};

// ---------------------------------------------------------------- composição FIXA
// Cada texto ganha UMA posição (no espaço da imagem) escolhida no início e que vale até ele sair.
// Ele fica dentro da camada do zoom: se a imagem aproxima, o texto aproxima junto.
// Regras: ao lado do rosto na altura dos olhos, sem cobrir o rosto (em nenhum momento do item),
// e dentro da margem em TODOS os quadros do item. Se o lado pedido não cabe: outro lado → acima → abaixo → fonte menor.
type Placed = { left: number; top: number; size: number; lh: number; side: Side; stair: number };
const cache = new Map<string, Placed>();
const place = (key: string, t0: number, t1: number, lines: string[], target: number, track: number, lhK: number, pref: Side, stairPx: number): Placed => {
  const hit = cache.get(key); if (hit) return hit;
  const ts: number[] = []; for (let t = t0; t < t1; t += 1 / 15) ts.push(t); ts.push(Math.max(t0, t1 - 1 / FPS));
  const fs = ts.map(faceAt);
  const fu: Box = { x0: Math.min(...fs.map((f) => f.x0)), y0: Math.min(...fs.map((f) => f.y0)), x1: Math.max(...fs.map((f) => f.x1)), y1: Math.max(...fs.map((f) => f.y1)) };
  const f0 = fs[0]; const fw = f0.x1 - f0.x0; const gap = Math.max(22, fw * 0.16);
  const eye = f0.y0 + (f0.y1 - f0.y0) * 0.42;
  const z0 = zoomAt(t0);
  const ok = (b: Box) => ts.every((t) => {
    const s = toScreen(b, t); const fsn = toScreen(faceAt(t), t);
    const inside = s.x0 >= MX && s.x1 <= W - MX && s.y0 >= MTOP && s.y1 <= H - MBOT;
    const pad = 10; const overlap = !(s.x1 < fsn.x0 - pad || s.x0 > fsn.x1 + pad || s.y1 < fsn.y0 - pad || s.y0 > fsn.y1 + pad);
    return inside && !overlap;
  });
  // ordem: ao lado do rosto (até -15% de fonte) → acima/abaixo do rosto → menor ainda
  const tries: [number, boolean][] = [[0, false], [1, false], [2, false], [0, true], [1, true], [2, true], [3, true], [4, true], [5, true]];
  for (const [shrink, vert] of tries) {
    const size = (target / z0) * Math.pow(0.925, shrink); const lh = size * lhK;
    const w = Math.max(...lines.map((l, i) => measure(l, size, track) + stairPx * (size / target) * i)) + 4;
    const h = lh * lines.length;
    const yMid = eye - h / 2;
    const other: Side = pref === "L" ? "R" : "L";
    const cand: [Side, number, number][] = [];
    if (!vert) {
      for (const sd of [pref, other]) {
        const x = sd === "L" ? fu.x0 - gap - w : fu.x1 + gap;
        cand.push([sd, x, yMid], [sd, x, yMid - h * 0.6], [sd, x, yMid + h * 0.6]);
      }
    } else {
      const cx = (f0.x0 + f0.x1) / 2 - w / 2;
      cand.push([pref, cx, fu.y0 - gap - h], [pref, cx, fu.y1 + gap * 2]);
    }
    for (const [sd, x, y] of cand) {
      const b = { x0: x, y0: y, x1: x + w, y1: y + h };
      if (ok(b)) { const p = { left: x, top: y, size, lh, side: sd, stair: stairPx * (size / target) }; cache.set(key, p); return p; }
    }
  }
  // último recurso: dentro da margem no começo do item, ao lado preferido
  const size = (target / z0) * 0.7; const lh = size * lhK;
  const w = Math.max(...lines.map((l) => measure(l, size, track))) + 4;
  const p = { left: pref === "L" ? MX : W - MX - w, top: eye - lh * lines.length / 2, size, lh, side: pref, stair: 0 };
  cache.set(key, p); return p;
};

// ---------------------------------------------------------------- camadas
const Talking: React.FC<{ t: number; children?: React.ReactNode }> = ({ t, children }) => {
  const z = zoomAt(t); const { ox, oy } = originAt(t);
  const v = <OffthreadVideo src={staticFile("decupado.mp4")} muted style={{ width: W, height: H }} />;
  return (
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${ox}px ${oy}px` }}>
      {v}
      {children}
    </AbsoluteFill>
  );
};

const CapLayer: React.FC<{ t: number }> = ({ t }) => {
  const i = CAPS.findIndex((c) => t >= c.t0 && t < c.t1);
  if (i < 0) return null;
  const c = CAPS[i];
  const p = place(`c${i}`, c.t0, c.t1, [c.text], T.cap, T.trackCap, 1.05, c.side ?? "L", 0);
  const a = pop(t, c.t0);
  return (
    <div style={{ position: "absolute", left: p.left, top: p.top, fontFamily: FONT, fontWeight: 500, fontSize: p.size,
      letterSpacing: `${T.trackCap}em`, color: "#fff", lineHeight: 1.05, opacity: a.opacity, whiteSpace: "nowrap",
      textShadow: "0 2px 10px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)" }}>{c.text}</div>
  );
};

const HlLayer: React.FC<{ t: number }> = ({ t }) => (
  <>
    {HLS.map((h, i) => {
      if (!(t >= h.t0 && t < h.t1)) return null;
      const p = place(`h${i}`, h.t0, h.t1, h.lines.map((l) => l.text), T.hl, T.trackHl, 0.98, h.side ?? "L", h.mode === "stair" ? 56 : 0);
      return (
        <div key={i} style={{ position: "absolute", left: p.left, top: p.top, fontFamily: FONT, fontWeight: 500, fontSize: p.size,
          letterSpacing: `${T.trackHl}em`, color: HL_COLOR, lineHeight: `${p.lh}px`,
          textShadow: "0 2px 14px rgba(0,0,0,.5), 0 0 3px rgba(0,0,0,.35)" }}>
          {h.lines.map((l, j) => {
            const a = pop(t, l.t);
            return <div key={j} style={{ opacity: t >= l.t ? a.opacity : 0, transform: `translateX(${p.stair * j}px) scale(${a.scale})`,
              transformOrigin: "left center", whiteSpace: "nowrap" }}>{l.text}</div>;
          })}
        </div>
      );
    })}
  </>
);


// ---------------------------------------------------------------- destaque estilo Ingrid (Creato ExtraBold + Garamond Bold Italic)
const IG_SHADOW = "0 2px 1.8px rgba(0,0,0,.38), 2px 6px 5px rgba(0,0,0,.34), 4px 13px 12px rgba(0,0,0,.32), 6px 22px 24px rgba(0,0,0,.26)";
const IGF = {
  C: { fam: '"Creato Display"', weight: 800, style: "normal", size: 87, min: 470, lh: 0.80, mt: 0 },
  G: { fam: '"Apple Garamond"', weight: 700, style: "italic", size: 117, min: 450, lh: 0.80, mt: -10 },
};
const measureF = (txt: string, f: typeof IGF.C, size: number) => {
  if (!_ctx) _ctx = document.createElement("canvas").getContext("2d");
  _ctx!.font = `${f.style} ${f.weight} ${size}px ${f.fam}`;
  return _ctx!.measureText(txt).width * (1 - 0.01);
};
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const IgLayer: React.FC<{ t: number }> = ({ t }) => {
  const i = IGS.findIndex((g) => t >= g.t0 && t < g.t1);
  if (i < 0) return null;
  const g = IGS[i];
  const z0 = zoomAt(g.t0); const { ox, oy } = originAt(g.t0);
  // centro do bloco: x = meio da tela, y ≈ 1250 (abaixo dela) no começo do destaque
  const cx = ox + (540 - ox) / z0, cy = oy + (1250 - oy) / z0;
  const out = interpolate(t, [g.t1 - 0.1, g.t1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: cx - 600, width: 1200, top: cy, transform: "translateY(-50%)", opacity: out,
      display: "flex", flexDirection: "column", alignItems: "center" }}>
      {g.lines.map((l, j) => {
        const f = IGF[l.f];
        let size = f.size; const w = measureF(l.text, f, size);
        if (w < f.min) size = Math.min(f.size * 1.5, size * f.min / w);
        if (measureF(l.text, f, size) > 980) size = size * 980 / measureF(l.text, f, size);
        size = size / z0;
        const base: React.CSSProperties = { fontFamily: f.fam, fontWeight: f.weight, fontStyle: f.style as any, fontSize: size,
          lineHeight: `${size * f.lh}px`, letterSpacing: "-0.01em", color: "#fff", whiteSpace: "nowrap", textShadow: IG_SHADOW,
          marginTop: j ? f.mt / z0 : 0, position: "relative", zIndex: j };
        if (t < l.t) return <div key={j} style={{ ...base, opacity: 0 }}>{l.text}</div>;
        if (l.f === "C") {
          // letras surgem uma a uma em ordem aleatória (atraso 0–0,30 s, fade 0,10 s)
          return (
            <div key={j} style={base}>
              {[...l.text].map((ch, k) => {
                const d = rnd(i * 100 + j * 31 + k) * 0.3;
                const o = interpolate(t - l.t, [d, d + 0.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
                return <span key={k} style={{ opacity: o }}>{ch}</span>;
              })}
            </div>
          );
        }
        // Garamond: vem do desfoque, de baixo para cima
        const k = Easing.out(Easing.cubic)(Math.min(1, (t - l.t) / 0.42));
        const o = Math.min(1, (t - l.t) / 0.25);
        return <div key={j} style={{ ...base, opacity: o, filter: `blur(${9 * (1 - k)}px)`,
          transform: `translateY(${55 * (1 - k) / z0}px) scale(${1.1 - 0.1 * k})` }}>{l.text}</div>;
      })}
    </div>
  );
};

// ---------------------------------------------------------------- tela dividida: foto(s) em cima, quem fala embaixo
const SplitLayer: React.FC<{ t: number; s: (typeof SPLITS)[number] }> = ({ t, s }) => {
  const HH = H / 2;
  const f = faceAt(s.t0 + 0.1); const fcy = (f.y0 + f.y1) / 2;
  const k = (t - s.t0) / (s.t1 - s.t0);
  const vz = 1.22 + 0.04 * Easing.inOut(Easing.sin)(k);
  const top = Math.min(0, Math.max(-(H - HH), -(fcy - HH * 0.42)));
  const label = [...s.labels].reverse().find((l) => t >= l.t);
  const n = s.imgs.length; const cw = W / n;
  const tagStyle: React.CSSProperties = { position: "absolute", left: 34, bottom: 30, fontFamily: FONT, fontWeight: 500, fontSize: 40,
    letterSpacing: "-0.04em", color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,.55), 0 0 3px rgba(0,0,0,.4)" };
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* metade de baixo: a pessoa falando (enquadrada no rosto) */}
      <div style={{ position: "absolute", left: 0, top: HH, width: W, height: HH, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 0, top, width: W, height: H, transform: `scale(${vz})`,
          transformOrigin: `${(f.x0 + f.x1) / 2}px ${fcy}px` }}>
          <OffthreadVideo src={staticFile("decupado.mp4")} muted style={{ width: W, height: H }} />
        </div>
      </div>
      {/* metade de cima: fotos da Virgínia, entram com "flash" de câmera */}
      {s.imgs.map((im, j) => {
        if (t < im.t) return null;
        const e = (t - im.t) * FPS;
        const sc = interpolate(e, [0, 4], [1.08, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const flash = im.t < 0.05 ? 0 : interpolate(e, [0, 1, 4], [0.85, 0.6, 0], { extrapolateRight: "clamp" });
        return (
          <div key={j} style={{ position: "absolute", left: j * cw + (j ? 3 : 0), top: 0, width: cw - (n > 1 ? 3 : 0), height: HH - 3, overflow: "hidden" }}>
            <Img src={staticFile(im.src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%",
              transform: `scale(${sc * (1.02 + 0.05 * k)})` }} />
            <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
            {im.tag && <div style={tagStyle}>{im.tag}</div>}
          </div>
        );
      })}
      {/* rótulo branco na emenda */}
      {label && (() => {
        const a = pop(t, label.t);
        return (
          <div style={{ position: "absolute", left: 0, width: W, top: HH - 34, textAlign: "center", fontFamily: FONT, fontWeight: 500,
            fontSize: 60, letterSpacing: "-0.04em", color: "#fff", lineHeight: "68px", opacity: a.opacity, transform: `scale(${a.scale})`,
            textShadow: "0 2px 16px rgba(0,0,0,.65), 0 0 3px rgba(0,0,0,.45)" }}>{label.text}</div>
        );
      })()}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- transição na troca de take (rápida: escala + desfoque)
const transAt = (t: number) => {
  const tc = TRANS.find((x) => t >= x && t < x + 0.25);
  if (tc === undefined) return { transform: "none", filter: "none" };
  const e = Easing.out(Easing.cubic)(Math.min(1, (t - tc) / 0.22));
  return { transform: `scale(${1.12 - 0.12 * e})`, filter: `blur(${10 * (1 - e)}px)` };
};

export const Edit: React.FC = () => {
  const frame = useCurrentFrame(); const t = frame / FPS;
  const sp = SPLITS.find((s) => t >= s.t0 && t < s.t1);
  const ig = IGS.some((g) => t >= g.t0 && t < g.t1);
  const tr = transAt(t);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: tr.transform, filter: tr.filter }}>
        {sp ? <SplitLayer t={t} s={sp} /> :
          <Talking t={t}><>{!ig && <CapLayer t={t} />}<HlLayer t={t} /><IgLayer t={t} /></></Talking>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
