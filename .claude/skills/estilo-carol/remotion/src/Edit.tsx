import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Freeze, staticFile, useCurrentFrame, interpolate, Easing } from "remotion";
import { FPS, END, SEGS, ZOOM, CAPS, HLS, FULLS, CARDS, Side } from "./plan";
import { FACES } from "./faces";

const W = 1080, H = 1920;
const RED = "#E31414";
const FONT = "Creato Display";
// tamanhos medidos na referência (720p → 1080p): legenda ~40 px, destaque lateral ~52 px, tela cheia ~138 px
const T = { cap: 40, hl: 54, full: 138, label: 48, tag: 40, trackCap: "-0.02em", trackHl: "-0.04em" };

const segAt = (t: number) => SEGS.find((s) => t >= s.o0 && t < s.o1) ?? SEGS[SEGS.length - 1];
// rosto no tempo t: detecção mais próxima dentro do mesmo take, senão a mediana do take
const faceAt = (t: number): [number, number, number, number] => {
  const s = segAt(t);
  const fs = FACES.filter((f) => f[0] >= s.o0 && f[0] < s.o1);
  if (!fs.length) return s.face;
  if (t <= fs[0][0]) return [fs[0][1], fs[0][2], fs[0][3], fs[0][4]];
  const l = fs[fs.length - 1];
  if (t >= l[0]) return [l[1], l[2], l[3], l[4]];
  const i = fs.findIndex((f) => f[0] > t); const a = fs[i - 1], b = fs[i]; const k = (t - a[0]) / (b[0] - a[0]);
  return [1, 2, 3, 4].map((j) => a[j] + (b[j] - a[j]) * k) as [number, number, number, number];
};
const zoomSpan = (t: number) => ZOOM.find((z) => t >= z.t0 && t < z.t1);
const zoomAt = (t: number) => {
  const z = ZOOM.find((z) => t >= z.t0 && t < z.t1);
  if (!z) return 1;
  const k = (t - z.t0) / Math.max(0.001, z.t1 - z.t0);
  return z.from + (z.to - z.from) * Easing.inOut(Easing.quad)(k);
};
// pequena entrada de 3 quadros (pop) — a referência é quase seca; isso só tira a dureza
const pop = (t: number, t0: number) => {
  const f = (t - t0) * FPS;
  return { opacity: interpolate(f, [0, 2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
           scale: interpolate(f, [0, 3, 5], [0.9, 1.03, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) };
};

// posição do texto ao lado do rosto, na altura dos olhos, depois do zoom
const origin = (t: number) => { const z = zoomSpan(t); const [fx, fy, fw, fh] = faceAt(z ? Math.max(z.t0, segAt(t).o0) + 0.05 : t); return [fx + fw / 2, fy + fh / 2]; };
const anchor = (t: number, side: Side, tref?: number) => {
  const [fx, fy, fw, fh] = faceAt(tref ?? t); const z = zoomAt(t);
  const [cx, cy] = origin(t);
  const eyeY = cy + (fy + fh * 0.42 - cy) * z;
  const left = cx + (fx - cx) * z, right = cx + (fx + fw - cx) * z;
  return side === "L" ? { x: left - 26, y: eyeY } : { x: right + 26, y: eyeY };
};

const Talking: React.FC<{ t: number }> = ({ t }) => {
  const z = zoomAt(t); const [ox, oy] = origin(t);
  const v = <OffthreadVideo src={staticFile("decupado.mp4")} muted style={{ width: W, height: H }} />;
  return (
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${ox}px ${oy}px` }}>
      {t >= END - 0.05 ? <Freeze frame={Math.floor((END - 0.05) * FPS)}>{v}</Freeze> : v}
    </AbsoluteFill>
  );
};

// mede o texto de verdade (canvas) para quebrar linhas e nunca sair da tela
let _ctx: CanvasRenderingContext2D | null = null;
const measure = (txt: string, size: number, track: number) => {
  if (!_ctx) _ctx = document.createElement("canvas").getContext("2d");
  _ctx!.font = `500 ${size}px "${FONT}"`;
  return _ctx!.measureText(txt).width + track * size * txt.length;
};
const wrap = (txt: string, size: number, track: number, maxW: number) => {
  const out: string[] = []; let cur = "";
  for (const w of txt.split(" ")) {
    const c = cur ? cur + " " + w : w;
    if (cur && measure(c, size, track) > maxW) { out.push(cur); cur = w; } else cur = c;
  }
  if (cur) out.push(cur);
  return out;
};
const M = 44; // margem lateral
// caixa do texto ao lado do rosto: encostada no rosto, sem passar da margem
const box = (side: Side, x: number, natural: number) => {
  const avail = side === "L" ? x - M : W - M - x;
  const w = Math.min(natural, Math.max(avail, 300));
  const left = side === "L" ? Math.max(M, x - w) : Math.min(x, W - M - w);
  return { left, w };
};

const CapLayer: React.FC<{ t: number }> = ({ t }) => {
  const c = CAPS.find((c) => t >= c.t0 && t < c.t1);
  if (!c) return null;
  const side = c.side ?? "L"; const a = anchor(t, side); const p = pop(t, c.t0);
  const nat = measure(c.text, T.cap, -0.02) + 4; const b = box(side, a.x, nat);
  return (
    <div style={{ position: "absolute", left: b.left, width: b.w, top: a.y - T.cap * 0.62, fontFamily: FONT, fontWeight: 500,
      fontSize: T.cap, letterSpacing: T.trackCap, color: "#fff", lineHeight: 1.05, opacity: p.opacity, textAlign: "left",
      textShadow: "0 2px 10px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)" }}>{c.text}</div>
  );
};

const HlLayer: React.FC<{ t: number }> = ({ t }) => (
  <>
    {HLS.filter((h) => t >= h.t0 && t < h.t1).map((h, k) => {
      const side = h.side ?? "L"; const a = anchor(t, side);
      const stair = h.mode === "stair" ? 56 : 0;
      const avail = (side === "L" ? a.x - M : W - M - a.x) - stair * (h.lines.length - 1);
      const rows: { text: string; t: number; i: number }[] = [];
      h.lines.forEach((l, i) => wrap(l.text, T.hl, -0.04, Math.max(avail, 300)).forEach((r) => rows.push({ text: r, t: l.t, i })));
      const nat = Math.max(...rows.map((r) => measure(r.text, T.hl, -0.04) + stair * r.i)) + 4;
      const b = box(side, a.x, nat);
      const lh = T.hl * 0.98;
      return (
        <div key={k} style={{ position: "absolute", left: b.left, width: b.w + 2, top: a.y - T.hl * 0.62 - (rows.length - 1) * lh / 2,
          fontFamily: FONT, fontWeight: 500, fontSize: T.hl, letterSpacing: T.trackHl, color: RED, lineHeight: 0.98, textAlign: "left",
          textShadow: "0 2px 12px rgba(0,0,0,.28)" }}>
          {rows.map((r, j) => {
            const p = pop(t, r.t);
            return <div key={j} style={{ opacity: t >= r.t ? p.opacity : 0, transform: `translateX(${stair * r.i}px) scale(${p.scale})`,
              transformOrigin: "left center", whiteSpace: "nowrap" }}>{r.text}</div>;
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
        fontSize: T.full, letterSpacing: T.trackHl, color: RED, lineHeight: 0.88,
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
    <div style={{ fontFamily: FONT, fontWeight: 500, fontSize: size, letterSpacing: T.trackHl, color: RED, lineHeight: 1, whiteSpace: "nowrap" }}>{txt}</div>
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
      <Talking t={t} />
      {!overlay && <><CapLayer t={t} /><HlLayer t={t} /></>}
      <FullLayer t={t} />
      <CardLayer t={t} />
    </AbsoluteFill>
  );
};
