import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Freeze, staticFile, useCurrentFrame, interpolate, Easing } from "remotion";
import { FPS, END, DUR, SEGS, ZOOM, CAPS, HLS, FULLS, CARDS, Side, Z } from "./plan";
import { FACES } from "./faces";

const W = 1080, H = 1920;
const RED = "#E31414";
const HL_COLOR = "#FFFFFF"; // destaques brancos (pedido da cliente, v2); vermelho só nas telas brancas/cards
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
      {t >= END - 0.05 ? <Freeze frame={Math.floor((END - 0.05) * FPS)}>{v}</Freeze> : v}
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

const FullLayer: React.FC<{ t: number }> = ({ t }) => {
  const f = FULLS.find((f) => t >= f.t0 && t < f.t1);
  if (!f) return null;
  const k = (t - f.t0) / (f.t1 - f.t0);
  return (
    <AbsoluteFill style={{ background: "#fff", alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `scale(${1 + 0.06 * k})`, textAlign: "center", fontFamily: FONT, fontWeight: 500,
        fontSize: T.full, letterSpacing: `${T.trackHl}em`, color: RED, lineHeight: 0.88,
        textShadow: "0 0 40px rgba(227,20,20,.14), 0 10px 30px rgba(0,0,0,.05)" }}>
        {f.lines.map((l, i) => {
          const p = pop(t, l.t);
          return <div key={i} style={{ opacity: t >= l.t ? p.opacity : 0, transform: `scale(${p.scale})` }}>{l.text}</div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

const CardLayer: React.FC<{ t: number }> = ({ t }) => {
  const c = CARDS.find((c) => t >= c.t0 && t < c.t1);
  if (!c) return null;
  const label = [...c.labels].reverse().find((l) => t >= l.t);
  const k = (t - c.t0) / (c.t1 - c.t0);
  const shadow = "0 18px 40px rgba(0,0,0,.18)";
  const lab = (txt: string, size = T.label) => (
    <div style={{ fontFamily: FONT, fontWeight: 500, fontSize: size, letterSpacing: `${T.trackHl}em`, color: RED, lineHeight: 1, whiteSpace: "nowrap" }}>{txt}</div>
  );
  const enter = (t0: number) => { const p = pop(t, t0); return { opacity: t >= t0 ? p.opacity : 0, transform: `scale(${p.scale})` }; };
  if (c.layout === "single") {
    const w = 700, h = Math.round(700 * 664 / 489);
    return (
      <AbsoluteFill style={{ background: "#fff" }}>
        <div style={{ position: "absolute", left: (W - w) / 2, top: (H - h) / 2 - 20 }}>
          <div style={{ marginBottom: 22 }}>{label && lab(label.text)}</div>
          <div style={{ ...enter(c.shutter[0]), width: w, height: h, overflow: "hidden", boxShadow: shadow }}>
            <Img src={staticFile(c.img!)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.02 + 0.08 * k})` }} />
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  // tela dividida: ANTES (loiro) | AGORA — cards lado a lado, rótulo vermelho em cima, tags embaixo
  const gap = 26 + 30 * Easing.out(Easing.cubic)(Math.min(1, Math.max(0, (t - (c.labels[2]?.t ?? c.t1)) / 0.4)));
  const cw = Math.round((W - 2 * 64 - gap) / 2), ch = Math.round(cw * 664 / 495);
  const top = (H - ch) / 2 - 10, x0 = (W - (2 * cw + gap)) / 2;
  const side = (img: string, tag: string, x: number, t0: number) => (
    <div style={{ position: "absolute", left: x, top, ...enter(t0) }}>
      <div style={{ width: cw, height: ch, overflow: "hidden", boxShadow: shadow }}>
        <Img src={staticFile(img)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.02 + 0.07 * k})` }} />
      </div>
      {c.tags && <div style={{ marginTop: 20 }}>{lab(tag, T.tag)}</div>}
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#fff" }}>
      <div style={{ position: "absolute", left: x0, top: top - 70 }}>{label && lab(label.text)}</div>
      {side("antes.jpg", "ANTES", x0, c.shutter[0])}
      {side("agora.jpg", "AGORA", x0 + cw + gap, c.shutter[1] ?? c.shutter[0])}
    </AbsoluteFill>
  );
};

export const Edit: React.FC = () => {
  const frame = useCurrentFrame(); const t = frame / FPS;
  const overlay = FULLS.some((f) => t >= f.t0 && t < f.t1) || CARDS.some((c) => t >= c.t0 && t < c.t1);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Talking t={t}>{!overlay && <><CapLayer t={t} /><HlLayer t={t} /></>}</Talking>
      <FullLayer t={t} />
      <CardLayer t={t} />
    </AbsoluteFill>
  );
};
