// Estilo ideia-literal: cada ideia falada vira uma cena que mostra aquilo ao pé da letra (caiu dinheiro na fala, cai dinheiro na tela).
// Tudo vem do roteiro JSON (ver styles/ideia-literal/STYLE.md). Tempos em segundos ABSOLUTOS do vídeo; tela 1080x1920.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import mapas from "./mapas-br.json";

const W = 1080, H = 1920;
const VM = "#B51B27", VE = "#610A07", BR = "#FFFFFF", CR = "#ECE6DA", CH = "#120F13", AM = "#F5B300";   // medidos na referência
const ff = (family: string, file: string, weight = "400", style = "normal") => loadFont({ family, url: staticFile(`fonts/${file}`), weight, style });
export const ideiaFonts = Promise.all([
  ff("Bloco", "BlocoAlto.ttf"), ff("Mont", "Montserrat-500.ttf", "500"), ff("Mont", "Montserrat-800.ttf", "800"), ff("Mont", "Montserrat-800i.ttf", "800", "italic"),
  ff("PlayI", "PlayfairDisplay-800i.ttf"), ff("Laco", "SendFlowers-400.ttf"), ff("Assina", "Kristi-400.ttf"),
]);

type Base = { x: number; y: number; t: number; sai?: number; rot?: number; tam?: number; cor?: "v" | "b" | "p"; frente?: boolean; brilho?: number };
export type Texto = Base & { p: string } & (
  | { tipo: "bloco"; estica?: number; entra?: "letra" | "cresce" | "acende"; contorno?: boolean; cantos?: boolean }   // letra gigante; x = centro, y = topo
  | { tipo: "arco"; raio: number; ini: number; baixo?: boolean; esp?: number }                                          // x,y = centro do círculo; ini = grau da 1ª letra (0 = direita, -90 = topo)
  | { tipo: "serifa" | "laco" | "assina" | "grossa" | "limpa" | "neon" }                                                // x,y = canto esquerdo e topo
  | { tipo: "tarja" });
export type Objeto =
  | { tipo: "dinheiro"; t: number; ate?: number; modo?: "voa" | "cai"; n?: number; frente?: boolean }
  | { tipo: "fotos"; t: number; imgs: string[]; x: number; y: number; quebra?: number }                                   // leque atrás da pessoa; quebra = segundo em que a luz estilhaça
  | { tipo: "luz"; pts: [number, number, number][] }                                                                     // [t, x, y]: fagulha amarela que conduz o olho
  | { tipo: "ponteiro"; t: number; ate: number; x: number; y: number; raio: number }
  | { tipo: "mapa"; t: number; uf: string; x: number; y: number; w: number }
  | { tipo: "selos"; x: number; y: number; itens: { p: string; s: string; t: number }[] }
  | { tipo: "polaroides"; t: number; imgs: string[] }
  | { tipo: "fio"; t: number; dur?: number; d: string };
type Cam = { t: number; z: number; x?: number; y?: number; dur?: number };
type Entra = "corte" | "negativo" | "recorte-negativo" | "flash" | "barras" | "rasgo" | "raio" | "chicote";
export type Cena = { de: number; ate: number; entra?: Entra; textos?: Texto[]; objetos?: Objeto[]; cam?: Cam[] } & (
  | { tipo: "fala"; src?: string; recorte?: string; ini?: number; estudio?: "vermelho" | "petroleo"; px?: number; py?: number; pz?: number; foco?: number; espelha?: boolean }
  | { tipo: "poster"; img: string; numero: string; tNumero: number; forte: string; tForte: number; bloco: string; tBloco: number; laco: string; tLaco: number; miudo?: string; lado?: string }
  | { tipo: "chao"; imgs: string[]; pessoa?: string; palavras: { p: string; t: number; col: number; lin: number; tam?: number }[] }
  | { tipo: "galeria"; imgs: [string, string, string]; bloco: string; tBloco: number; forte: string; tForte: number; serifa: string; tSerifa: number; gira: number }
  | { tipo: "tvs"; telas: string[]; recorte?: string; ini?: number; px?: number; py?: number; pz?: number }
  | { tipo: "papel"; imgs: string[]; tira: { p: string; t: number }[] }
  | { tipo: "janela"; src: string; ini?: number }
  | { tipo: "filme"; cima: { p: string; laco?: string; t: number }; meio?: { img?: string; t: number }; baixo: { p: string; laco?: string; t: number } }
  | { tipo: "objeto"; src?: string; img?: string; ini?: number }
  | { tipo: "tiras"; imgs: { src: string; foco?: string; zoom?: number }[] }
  | { tipo: "fim"; marca: string; simbolo?: string; linhas?: string[]; tMarca: number });
export type RoteiroIdeia = { dur: number; fps?: number; voz?: string; vozVol?: number; musica?: string; musicaVol?: number; musicaIni?: number; cenas: Cena[]; sfx?: { t: number; src: string; vol?: number }[] };

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const eo = Easing.bezier(0.16, 1, 0.3, 1);
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return x - Math.floor(x); };
const url = (s: string) => (/^https?:/.test(s) ? s : staticFile(s));
const Q = 24;                                                                       // durações abaixo em quadros de 24 fps, como na referência
const useT = () => { const f = useCurrentFrame(), { fps } = useVideoConfig(); return f / fps; };
const pr = (t: number, at: number, q: number, e: (n: number) => number = eo) => interpolate((t - at) * Q + 1.5, [0, q], [0, 1], { ...cl, easing: e });
const cor = (c?: "v" | "b" | "p") => (c === "v" ? VM : c === "p" ? "#0B0B0B" : BR);
let ctx: CanvasRenderingContext2D | null = null;
const larg = (s: string, font: string) => { ctx ??= document.createElement("canvas").getContext("2d")!; ctx.font = font; return ctx.measureText(s).width; };
const Video: React.FC<{ src: string; ini?: number; de: number; style?: React.CSSProperties; alfa?: boolean }> = ({ src, ini = 0, de, style, alfa }) => {
  const { fps } = useVideoConfig(); const from = Math.floor(de * fps);
  return <Sequence from={from} layout="none"><OffthreadVideo src={url(src)} startFrom={Math.round(ini * fps)} muted transparent={alfa} style={style} /></Sequence>;
};
const Midia: React.FC<{ src: string; de: number; ini?: number; style?: React.CSSProperties }> = (p) =>
  /\.(mp4|webm|mov)$/.test(p.src) ? <Video {...p} style={{ width: "100%", height: "100%", objectFit: "cover", ...p.style }} /> : <Img src={url(p.src)} style={{ width: "100%", height: "100%", objectFit: "cover", ...p.style }} />;

// ---------- texto ----------
const saida = (t: number, sai?: number) => (sai == null ? 1 : interpolate((t - sai) * Q, [-3, 0], [1, 0], cl));
const relevo = (c?: string) => (c === "v" ? "2.5px 2px 0 #fff, -1px -1px 0 rgba(255,255,255,.85), 0 14px 26px rgba(0,0,0,.55)" : c === "p" ? "none" : "0 8px 20px rgba(0,0,0,.6)");
export const T: React.FC<{ x: Texto }> = ({ x: k }) => {
  const t = useT(); if (t < k.t - 2 / Q || (k.sai != null && t > k.sai)) return null;
  const op = saida(t, k.sai), tam = k.tam ?? 60, ls = [...k.p];
  const acende = k.brilho != null && Math.abs(t - k.brilho) < 2.2 / Q ? "brightness(2.2) drop-shadow(0 0 26px #fff)" : undefined;
  const base: React.CSSProperties = { position: "absolute", left: k.x, top: k.y, whiteSpace: "pre", opacity: op, filter: acende };
  if (k.tipo === "bloco") {
    const m = k.entra ?? "letra", sy = k.estica ?? 1, l = larg(k.p, `${tam}px Bloco`);
    const g = m === "cresce" ? pr(t, k.t, 6, Easing.out(Easing.back(1.6))) : 1, ac = m === "acende" ? interpolate((t - k.t) * Q, [0, 3], [1, 0], cl) : 0;
    const miolo = (fantasma: boolean) => (
      <div style={{ transform: `scaleY(${sy})`, transformOrigin: "0 0", fontFamily: "Bloco", fontSize: tam, lineHeight: 1, letterSpacing: 0, display: "flex" }}>
        {ls.map((c, i) => {
          const p = m === "letra" ? pr(t, k.t + (i * 1.1) / Q, 5, Easing.linear) : 1, claro = (m === "cresce" ? 1 - pr(t, k.t, 7, Easing.linear) : 1 - p) * (k.cor === "p" ? 0 : 55);
          return <span key={i} style={fantasma ? { color: "transparent", WebkitTextStroke: "1.3px rgba(255,255,255,.75)", opacity: p } :
            { color: ac > 0 ? "#F00713" : claro ? `color-mix(in srgb, ${cor(k.cor ?? "v")}, #ffd7dd ${claro}%)` : cor(k.cor ?? "v"), opacity: p * (m === "cresce" ? 0.5 + 0.5 * Math.min(1, g) : 1), filter: p < 1 ? `blur(${(1 - p) * 5}px)` : undefined, transform: `translateX(${(1 - p) * -14}px)`, textShadow: ac > 0 ? "none" : relevo(k.cor ?? "v"), whiteSpace: "pre" }}>{c}</span>;
        })}
      </div>);
    const alt = tam * sy, ct = (a: number, b: number, r: number) => <div style={{ position: "absolute", left: a, top: b, width: 0, height: 0, borderTop: "17px solid #fff", borderRight: "17px solid transparent", transform: `rotate(${r}deg)` }} />;
    return <div style={{ ...base, left: k.x - l / 2, transform: `rotate(${k.rot ?? 0}deg) scale(${0.35 + 0.65 * g})`, filter: ac > 0 ? `blur(${ac * 16}px) brightness(1.4) drop-shadow(0 0 40px #f00)` : g < 0.98 ? `blur(${(1 - g) * 9}px)` : acende, transformOrigin: "50% 75%" }}>
      {k.frente && k.contorno ? miolo(true) : miolo(false)}
      {k.cantos && !k.contorno && <>{ct(-22, -30, 0)}{ct(l + 6, -30, 90)}{ct(l + 6, alt + 14, 180)}{ct(-22, alt + 14, 270)}</>}
    </div>;
  }
  if (k.tipo === "arco") {
    const font = `800 ${tam}px Mont`, esp = k.esp ?? 0; let a = k.ini; const s = k.baixo ? -1 : 1;
    return <div style={{ ...base, left: 0, top: 0 }}>{ls.map((c, i) => {
      const w = larg(c, font) + esp, meio = a + (s * (w / 2) / k.raio) * 57.2958; a += s * (w / k.raio) * 57.2958;
      const p = pr(t, k.t + (i * 1.3) / Q, 4, Easing.out(Easing.quad)), r = (meio * Math.PI) / 180;
      return <span key={i} style={{ position: "absolute", left: k.x + Math.cos(r) * k.raio, top: k.y + Math.sin(r) * k.raio, transform: `translate(-50%,-50%) rotate(${meio + (k.baixo ? -90 : 90)}deg) translateX(${(1 - p) * -16}px)`, font, lineHeight: 1, color: cor(k.cor), opacity: p, filter: p < 1 ? `blur(${(1 - p) * 7}px)` : undefined, textShadow: relevo(k.cor) }}>{c}</span>;
    })}</div>;
  }
  if (k.tipo === "tarja") {
    const p = pr(t, k.t, 6, Easing.out(Easing.back(2))), v = k.cor !== "b";
    return <div style={{ ...base, transform: `rotate(${k.rot ?? -8}deg) scale(${0.2 + 0.8 * p})`, transformOrigin: "0 50%", background: v ? "#C8202C" : "#F1EEEA", color: v ? BR : "#C8202C", font: `800 ${tam}px Mont`, letterSpacing: "-.05em", lineHeight: 1, padding: `${tam * 0.1}px ${tam * 0.22}px ${tam * 0.2}px`, boxShadow: "0 12px 24px rgba(0,0,0,.45)" }}>{k.p}</div>;
  }
  if (k.tipo === "neon") return <div style={{ ...base, font: `italic 800 ${tam}px Mont`, lineHeight: 1, color: "#EE2233", letterSpacing: ".01em", textShadow: "-2px -2px 0 #ffe3e3, 2px 3px 0 #7d0a14, 0 0 22px rgba(255,40,60,.85), 0 0 60px rgba(255,40,60,.5)", transform: `rotate(${k.rot ?? 0}deg)` }}>{ls.filter((_, i) => t >= k.t + i / Q).join("")}</div>;
  const est: Record<string, React.CSSProperties> = {
    serifa: { fontFamily: "PlayI", fontStyle: "normal", letterSpacing: "-.03em" }, laco: { fontFamily: "Laco", WebkitTextStroke: k.cor === "p" ? "0.6px #0b0b0b" : "0.8px #fff" }, assina: { fontFamily: "Assina" },
    grossa: { fontFamily: "Mont", fontWeight: 800, letterSpacing: "-.065em" }, limpa: { fontFamily: "Mont", fontWeight: 500, letterSpacing: "-.02em" },
  };
  return <div style={{ ...base, fontSize: tam, lineHeight: 1.15, color: cor(k.cor), transform: `rotate(${k.rot ?? 0}deg)`, ...est[k.tipo] }}>
    {ls.map((c, i) => {
      const p = pr(t, k.t + i / Q, k.tipo === "limpa" ? 5 : 6, k.tipo === "serifa" ? Easing.out(Easing.back(2.2)) : Easing.out(Easing.quad));
      return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", opacity: Math.min(1, p * 1.5), transform: k.tipo === "serifa" ? `scale(${0.2 + 0.8 * p})` : `translateX(${(1 - p) * -8}px)`, transformOrigin: "50% 85%", filter: p < 1 && k.tipo !== "serifa" ? `blur(${(1 - Math.min(1, p)) * 5}px)` : undefined, textShadow: relevo(k.cor) }}>{c}</span>;
    })}</div>;
};

// ---------- objetos que encenam a palavra ----------
const Nota: React.FC<{ w: number }> = ({ w }) => (
  <svg width={w} height={w * 0.46} viewBox="0 0 200 92"><rect width="200" height="92" rx="3" fill="#E9F0CF" /><rect x="6" y="6" width="188" height="80" fill="none" stroke="#5D7A43" strokeWidth="3" /><circle cx="100" cy="46" r="27" fill="#A9BF86" stroke="#5D7A43" strokeWidth="2.5" />
    <text x="100" y="56" textAnchor="middle" fontFamily="Mont" fontWeight="800" fontSize="27" fill="#3C5528">R$</text><text x="17" y="28" fontFamily="Mont" fontWeight="800" fontSize="16" fill="#3C5528">100</text><text x="183" y="80" textAnchor="end" fontFamily="Mont" fontWeight="800" fontSize="16" fill="#3C5528">100</text></svg>);
const Vidro: React.FC<{ img: string; w: number; h: number; q: number; s: number }> = ({ img, w, h, q, s }) => {
  const nx = 6, ny = 8, pt = (i: number, j: number) => [i === 0 || i === nx ? (i / nx) * 100 : ((i + (rnd(i * 31 + j, s) - 0.5) * 0.75) / nx) * 100, j === 0 || j === ny ? (j / ny) * 100 : ((j + (rnd(i * 17 + j * 7, s + 3) - 0.5) * 0.75) / ny) * 100];
  const cacos: { p: number[][]; k: number }[] = [];
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const a = pt(i, j), b = pt(i + 1, j), c = pt(i + 1, j + 1), d = pt(i, j + 1); const k = i * 20 + j; cacos.push({ p: rnd(k, s) > 0.5 ? [a, b, c] : [a, b, d], k }, { p: rnd(k, s) > 0.5 ? [a, c, d] : [b, c, d], k: k + 200 }); }
  const e = Easing.out(Easing.cubic)(Math.min(1, q / 1.1));
  return <div style={{ position: "absolute", width: w, height: h, perspective: 900 }}>{cacos.map(({ p, k }) => {
    const cx = (p[0][0] + p[1][0] + p[2][0]) / 3, cy = (p[0][1] + p[1][1] + p[2][1]) / 3, dx = (cx - 50) * 7 * e + (rnd(k, s + 1) - 0.5) * 260 * e, dy = (cy - 55) * 5.5 * e + (rnd(k, s + 2) - 0.6) * 240 * e + 130 * q * q;
    return <Img key={k} src={url(img)} style={{ position: "absolute", width: w, height: h, objectFit: "cover", clipPath: `polygon(${p.map((v) => `${v[0]}% ${v[1]}%`).join(",")})`, transformOrigin: `${cx}% ${cy}%`, transform: `translate(${dx}px,${dy}px) rotateX(${(rnd(k, 5) - 0.5) * 420 * e}deg) rotateY(${(rnd(k, 6) - 0.5) * 420 * e}deg) rotate(${(rnd(k, 7) - 0.5) * 120 * e}deg) scale(${1 - 0.25 * e})`, filter: `brightness(${0.75 + rnd(k, 8) * 0.6})` }} />;
  })}</div>;
};
const tri = "M0 -20 C6 -20 24 10 20 16 C16 21 -16 21 -20 16 C-24 10 -6 -20 0 -20Z";
const Obj: React.FC<{ o: Objeto }> = ({ o }) => {
  const t = useT();
  if (o.tipo === "dinheiro") {
    if (t < o.t || (o.ate && t > o.ate)) return null; const d = t - o.t, n = o.n ?? 16;
    return <AbsoluteFill style={{ perspective: 1000 }}>{Array.from({ length: n }, (_, i) => {
      const z = 0.5 + rnd(i, 2) * 0.9, a = (i / n) * 6.283 + rnd(i, 3), e = 1 - Math.exp(-d * 3.2), cai = o.modo === "cai";
      const x = cai ? rnd(i, 4) * W : W / 2 + Math.cos(a) * (230 + 420 * rnd(i, 5)) * e * 1.25, y = cai ? -220 - rnd(i, 6) * 1100 + d * (1500 * z + 500) : 640 + Math.sin(a) * (190 + 520 * rnd(i, 7)) * e * 1.15 - 30 * d;
      return <div key={i} style={{ position: "absolute", left: x - 80, top: y - 40, opacity: Math.min(1, d * 9), transform: `scale(${z * (cai ? 1 : 0.4 + 0.6 * e)}) rotateX(${rnd(i, 8) * 360 + d * 190}deg) rotateY(${rnd(i, 9) * 200 + d * 130}deg) rotate(${rnd(i, 10) * 360 + d * 60}deg)`, filter: `blur(${z > 1.2 ? 4 : 0}px) drop-shadow(0 0 9px rgba(215,240,40,.9)) drop-shadow(0 0 22px rgba(190,230,20,.45))` }}><Nota w={190} /></div>;
    })}</AbsoluteFill>;
  }
  if (o.tipo === "fotos") {
    if (t < o.t) return null; const c = [[-300, 60, -12, 330, 430], [0, 0, 0, 330, 560], [300, 60, 12, 330, 470]];
    return <>{[0, 2, 1].map((i) => { const p = pr(t, o.t + i * 0.03, 9, Easing.out(Easing.back(1.3))), [dx, dy, r, w, h] = c[i], q = o.quebra != null ? t - (o.quebra + [0.32, 0.16, 0][i]) : -1;
      return <div key={i} style={{ position: "absolute", left: o.x + dx * p - w / 2, top: o.y + dy + (1 - p) * 520, width: w, height: h, transform: `rotate(${r * p}deg) scale(${0.5 + 0.5 * p})` }}>
        {q > 0 ? <Vidro img={o.imgs[i % o.imgs.length]} w={w} h={h} q={q} s={i + 1} /> : <Img src={url(o.imgs[i % o.imgs.length])} style={{ width: w, height: h, objectFit: "cover", borderRadius: 26, boxShadow: "0 20px 50px rgba(0,0,0,.6)" }} />}</div>; })}</>;
  }
  if (o.tipo === "luz") {
    const ts = o.pts.map((p) => p[0]); if (t < ts[0] || t > ts[ts.length - 1]) return null;
    const x = interpolate(t, ts, o.pts.map((p) => p[1]), cl), y = interpolate(t, ts, o.pts.map((p) => p[2]), cl);
    return <svg style={{ position: "absolute", left: x - 100, top: y - 100, overflow: "visible" }} width="200" height="200"><circle cx="100" cy="100" r="95" fill="url(#lz)" /><defs><radialGradient id="lz"><stop offset="0" stopColor="#FFC93A" stopOpacity=".75" /><stop offset="1" stopColor="#FF9A00" stopOpacity="0" /></radialGradient></defs><path d={tri} fill={AM} transform={`translate(100 100) rotate(${t * 260}) scale(1.35)`} /></svg>;
  }
  if (o.tipo === "ponteiro") {
    const C = Math.PI * o.raio, a = pr(t, o.t, 9, Easing.linear), v = interpolate(t, [o.t + 0.25, o.ate], [0, 0.94], cl), r = Math.PI * (1 + v); if (t < o.t - 0.05) return null;
    const d = `M ${o.x - o.raio} ${o.y} A ${o.raio} ${o.raio} 0 0 1 ${o.x + o.raio} ${o.y}`;
    return <svg width={W} height={H} style={{ position: "absolute", overflow: "visible", filter: "drop-shadow(0 8px 14px rgba(0,0,0,.45))" }}><path d={d} fill="none" stroke="#fff" strokeWidth="42" strokeDasharray={`${C * a} ${C * 2}`} /><path d={d} fill="none" stroke={VM} strokeWidth="38" strokeLinecap="round" strokeDasharray={`${C * v} ${C * 2}`} opacity={v > 0.01 ? 1 : 0} />
      <g transform={`translate(${o.x + Math.cos(r) * (o.raio + 58)} ${o.y + Math.sin(r) * (o.raio + 58)}) rotate(${(v - 0.5) * 180 + 180})`} opacity={a} style={{ filter: "drop-shadow(0 0 16px #FFB000)" }}><path d={tri} fill={AM} /></g></svg>;
  }
  if (o.tipo === "mapa") {
    const g = (mapas as Record<string, string[]>)[o.uf]; if (!g || t < o.t) return null; const p = pr(t, o.t, 9), c = o.w / g[0].length, h = g.length * c, raios = Easing.out(Easing.quad)(Math.min(1, (t - o.t) * 2));
    return <div style={{ position: "absolute", left: o.x - o.w / 2, top: o.y - h / 2, width: o.w, height: h, transform: `scale(${0.25 + 0.75 * p})`, transformOrigin: "50% 90%", filter: p < 0.95 ? `blur(${(1 - p) * 14}px)` : undefined }}>
      {[1.32, 1.22, 1.13, 1.06].map((s, i) => <svg key={i} viewBox={`0 0 ${g[0].length} ${g.length}`} style={{ position: "absolute", inset: 0, transform: `scale(${1 + (s - 1) * raios})`, opacity: 0.05 + 0.045 * i, filter: "blur(3px)" }}>{pontos(g)}</svg>)}
      <svg viewBox={`0 0 ${g[0].length} ${g.length}`} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 0 7px rgba(255,235,235,.8))" }}>{pontos(g)}</svg></div>;
  }
  if (o.tipo === "selos") return <div style={{ position: "absolute", left: o.x, top: o.y, display: "flex", gap: 34 }}>{o.itens.filter((i) => t >= i.t).map((i) => { const p = pr(t, i.t, 7, Easing.out(Easing.back(2.4))); return (
    <div key={i.s} style={{ textAlign: "center", transform: `scale(${p})`, fontFamily: "Mont", color: BR }}><div style={{ width: 132, height: 80, borderRadius: 26, border: "5px solid #fff", background: `linear-gradient(135deg,#E3303D,${VM} 60%,#7d0a14)`, font: "800 40px/72px Mont", boxShadow: "0 10px 22px rgba(0,0,0,.5)" }}>{i.s}</div><div style={{ font: "italic 800 25px/1.5 Mont", textShadow: "0 3px 8px #000" }}>{i.p}</div></div>); })}</div>;
  if (o.tipo === "polaroides") {
    const p = [[120, 170, 1.7, -14], [905, 150, 1.5, 16], [560, 90, 0.8, 5], [80, 1430, 0.7, -20], [985, 1600, 2.1, 24], [990, 700, 0.8, -8], [70, 820, 0.75, 10], [330, 1720, 0.6, 14]], d = t - o.t; if (d < 0) return null;
    return <>{p.map(([x, y, z, r], i) => <div key={i} style={{ position: "absolute", left: x - 90 + (x - 540) * d * 0.05 * z, top: y - 110 + (y - 960) * d * 0.05 * z, width: 180, transform: `scale(${z * (1 + d * 0.07)}) rotate(${r + d * 5 * (i % 2 ? 1 : -1)}deg)`, background: "#EFE6D8", padding: "10px 10px 34px", boxShadow: "0 18px 30px rgba(0,0,0,.5)", filter: `sepia(.35) ${z > 1.4 ? "blur(3.5px)" : ""}`, opacity: Math.min(1, d * 8) }}><Img src={url(o.imgs[i % o.imgs.length])} style={{ width: 160, height: 170, objectFit: "cover", display: "block" }} /></div>)}</>;
  }
  const f = interpolate(t, [o.t, o.t + (o.dur ?? 0.8)], [1, 0], { ...cl, easing: Easing.inOut(Easing.quad) });
  return <svg width={W} height={H} style={{ position: "absolute", filter: "drop-shadow(0 6px 5px rgba(0,0,0,.5))" }}><path d={o.d} pathLength={1} fill="none" stroke={VM} strokeWidth="13" strokeLinecap="round" strokeDasharray="1 1" strokeDashoffset={f} opacity={f > 0.995 ? 0 : 1} /></svg>;
};
const pontos = (g: string[]) => g.flatMap((l, j) => [...l].map((c, i) => (c === "1" ? <rect key={`${i}-${j}`} x={i + 0.12} y={j + 0.12} width=".74" height=".74" rx=".2" fill="#FBEFEF" /> : null)));

// ---------- fundos ----------
const Estudio: React.FC<{ k: "vermelho" | "petroleo" }> = ({ k }) => { const v = k === "vermelho"; return (
  <AbsoluteFill style={{ background: v ? "radial-gradient(ellipse 75% 50% at 50% 27%,#7a1512 0%,#4b0d0b 40%,#1b0808 78%,#0d0707 100%)" : "radial-gradient(ellipse 80% 55% at 50% 30%,#14424a 0%,#0c2a30 45%,#061418 100%)" }}>
    <div style={{ position: "absolute", left: 150, top: 0, width: 90, height: 1010, background: v ? "linear-gradient(#2b3a2c,#38402b 60%,#1a1712)" : "linear-gradient(#0d2e34,#0b2227)", opacity: 0.75, filter: "blur(7px)" }} />
    {!v && <div style={{ position: "absolute", left: -40, top: 760, width: 1160, height: 330, borderRadius: 60, background: "repeating-linear-gradient(90deg,#8a7a24 0 86px,#5d5217 92px 98px)", opacity: 0.55, filter: "blur(9px)" }} />}
    <div style={{ position: "absolute", left: 0, right: 0, top: 1080, bottom: 0, background: v ? "linear-gradient(#170a09,#0c0809)" : "linear-gradient(#0a1a1e,#050d10)", filter: "blur(12px)" }} />
    {[[690, 60, 46], [820, 120, 70], [930, 40, 34]].map(([x, y, r], i) => <div key={i} style={{ position: "absolute", left: x, top: y, width: r * 2, height: r * 2, borderRadius: "50%", background: "#FFF6EA", filter: "blur(9px)", boxShadow: "0 0 70px 34px rgba(255,220,200,.35)", opacity: v ? 1 : i === 1 ? 0.9 : 0 }} />)}
    <div style={{ position: "absolute", left: -160, top: 120, width: 420, height: 800, background: "radial-gradient(ellipse,rgba(120,160,180,.28),transparent 65%)", transform: "rotate(-24deg)" }} />
  </AbsoluteFill>); };
const Textura: React.FC<{ op?: number }> = ({ op = 0.5 }) => { const f = Math.floor(useT() * 8); return <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: op, mixBlendMode: "screen", pointerEvents: "none" }}>{Array.from({ length: 16 }, (_, i) => rnd(i + f * 13, 3) > 0.45 ? <path key={i} d={`M${rnd(i + f, 1) * W} ${rnd(i + f, 2) * H} q${rnd(i, 4) * 22 - 11} ${rnd(i, 5) * 22 - 11} ${rnd(i, 6) * 26 - 13} ${rnd(i, 7) * 14}`} stroke="#ddd" strokeWidth={1 + rnd(i, 8) * 3} fill="none" /> : null)}</svg>; };
const Pelicula: React.FC = () => <>{[0, 1].map((l) => <div key={l} style={{ position: "absolute", top: 0, bottom: 0, [l ? "right" : "left"]: 0, width: 26, background: "#070505", color: "#E2873A", font: "800 15px/26px Mont", writingMode: "vertical-rl", letterSpacing: 3, transform: l ? undefined : "rotate(180deg)", textAlign: "center", opacity: 0.95 }}>IDEIA 400 ▸ 24 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ▸ 24A &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; FILME 5035 ▸ 25</div>)}</>;
const Reticula: React.FC<{ src: string; ponto?: number; foco?: string }> = ({ src, ponto = 9, foco }) => (
  <div style={{ position: "absolute", inset: 0, filter: "contrast(5)", background: "#fff", overflow: "hidden" }}><Img src={url(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: foco, filter: "grayscale(1) contrast(1.15) brightness(1.12) blur(1px)" }} />
    <div style={{ position: "absolute", inset: -20, backgroundImage: "radial-gradient(circle at center,#303030,#d8d8d8)", backgroundSize: `${ponto}px ${ponto}px`, mixBlendMode: "hard-light", opacity: 0.62, transform: "rotate(0deg)" }} /></div>);
const rasgado = (s: number, n = 22) => { const p: string[] = []; const j = (i: number, k: number) => rnd(i, s + k) * 3.2; for (let i = 0; i <= n; i++) p.push(`${(i / n) * 100}% ${j(i, 1)}%`); for (let i = 0; i <= n; i++) p.push(`${100 - j(i, 2)}% ${(i / n) * 100}%`); for (let i = n; i >= 0; i--) p.push(`${(i / n) * 100}% ${100 - j(i, 3)}%`); for (let i = n; i >= 0; i--) p.push(`${j(i, 4)}% ${(i / n) * 100}%`); return `polygon(${p.join(",")})`; };
const Rasgo: React.FC<{ s: number; style: React.CSSProperties; children: React.ReactNode; borda?: number }> = ({ s, style, children, borda = 12 }) => (
  <div style={{ position: "absolute", filter: "drop-shadow(0 12px 18px rgba(0,0,0,.55))", ...style }}><div style={{ position: "absolute", inset: 0, background: "#F2EEE6", clipPath: rasgado(s) }} /><div style={{ position: "absolute", inset: borda, clipPath: rasgado(s + 9), overflow: "hidden" }}>{children}</div></div>);
const linhas = "repeating-linear-gradient(0deg,rgba(0,0,0,.17) 0 2px,transparent 2px 6px)";
const ondas = (t: number, c: string, op: number) => <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: op }}>{["M-60 300 C300 520 380 -60 700 120 S1010 760 1160 560", "M1140 60 C860 420 1180 900 860 1100 S1180 1700 820 1980", "M-40 1300 C260 1000 330 1560 620 1720 S900 1640 1140 1900"].map((d, i) => <path key={i} d={d} fill="none" stroke={c} strokeWidth="16" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={Math.max(0, 1 - t * (1.5 - i * 0.2))} />)}</svg>;

// ---------- câmera ----------
const camera = (ks: Cam[] | undefined, t: number, de: number) => { let c = { z: 1, x: 0, y: 0 }; if (ks) { c = { z: ks[0].z, x: ks[0].x ?? 0, y: ks[0].y ?? 0 }; for (const k of ks.slice(1)) { const p = interpolate(t, [k.t, k.t + (k.dur ?? 0.45)], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) }); c = { z: c.z + (k.z - c.z) * p, x: c.x + ((k.x ?? 0) - c.x) * p, y: c.y + ((k.y ?? 0) - c.y) * p }; } } else c.z = 1.12 - 0.09 * (1 - Math.exp(-(t - de) * 1.3)); return c; };

type Fase = "tudo" | "negativo" | "branco";
const CenaV: React.FC<{ c: Cena; fase?: Fase }> = ({ c, fase = "tudo" }) => {
  const t = useT(), d = t - c.de, cam = camera(c.cam, t, c.de);
  const txt = (f: boolean) => (c.textos ?? []).filter((x) => !!x.frente === f || (f && x.tipo === "bloco" && x.contorno)).map((x, i) => <T key={i} x={f && !x.frente ? ({ ...x, frente: true } as Texto) : x} />);
  const obj = (f: boolean) => (c.objetos ?? []).filter((o) => (o.tipo === "luz" || o.tipo === "ponteiro" || o.tipo === "selos" || (o.tipo === "dinheiro" && !!o.frente)) === f).map((o, i) => <Obj key={i} o={o} />);
  const tr = `translate(${cam.x}px,${cam.y}px) scale(${cam.z})`;
  if (c.tipo === "fala") {
    const ds = c.foco != null ? interpolate(t, [c.foco, c.foco + 0.3], [13, 0], cl) : 0, inv = fase === "negativo" ? "invert(1) " : "";
    const pes = c.recorte && <div style={{ position: "absolute", inset: 0, transform: `translate(${c.px ?? 0}px,${c.py ?? 0}px) scale(${(c.espelha ? -1 : 1) * (c.pz ?? 1)},${c.pz ?? 1})`, transformOrigin: "50% 100%", filter: inv + (c.estudio && fase !== "negativo" ? `brightness(.78) contrast(1.12) saturate(.88) ${c.estudio === "petroleo" ? "hue-rotate(-6deg)" : ""}` : "") + (ds ? ` blur(${ds}px)` : "") }}><Video src={c.recorte} ini={c.ini} de={c.de} alfa style={{ position: "absolute", bottom: 0, width: W }} />
      </div>;
    if (fase !== "tudo") return <AbsoluteFill style={{ background: fase === "branco" ? "#fff" : undefined }}><AbsoluteFill style={{ transform: tr }}>{pes}</AbsoluteFill></AbsoluteFill>;
    return <AbsoluteFill style={{ background: "#0b0606", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${cam.x * 0.6}px,${cam.y * 0.6}px) scale(${1 + (cam.z - 1) * 0.6})`, filter: ds ? `blur(${ds}px)` : undefined }}>{c.src ? <Video src={c.src} ini={c.ini} de={c.de} style={{ width: W, height: H, objectFit: "cover" }} /> : <Estudio k={c.estudio ?? "vermelho"} />}</AbsoluteFill>
      <AbsoluteFill style={{ transform: tr }}>{obj(false)}{txt(false)}</AbsoluteFill><AbsoluteFill style={{ transform: tr }}>{pes}</AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 40%,transparent 55%,rgba(0,0,0,.5))" }} /><AbsoluteFill style={{ transform: tr }}>{obj(true)}{txt(true)}</AbsoluteFill></AbsoluteFill>;
  }
  if (c.tipo === "poster") {
    const x0 = 66, w = 948, col = w / 3, y0 = 560, sobe = (t - c.de) * -26;
    return <AbsoluteFill style={{ background: VE, overflow: "hidden" }}><AbsoluteFill style={{ background: VE, transform: `scale(${1.06 + d * 0.012}) translateY(${sobe + 30}px)` }}>
      <div style={{ position: "absolute", left: x0, top: y0, width: w, height: 1040, overflow: "hidden", mixBlendMode: "lighten" }}><Reticula src={c.img} /></div>
      <div style={{ position: "absolute", left: x0 + 2 * col, top: y0 - 312, width: col, height: 306, background: "linear-gradient(160deg,#d8cfd0,#a59b9d 55%,#ddd3d3)" }} />
      <div style={{ position: "absolute", left: x0, top: y0, width: col, height: 306, background: "linear-gradient(20deg,#8d8587,#cfc6c6)", overflow: "hidden" }}>{[-62, -30, 2, 34, 64].map((r, i) => <div key={i} style={{ position: "absolute", left: 128, top: 78, width: 84, height: 240 * pr(t, c.de + i * 0.04, 9), borderRadius: 60, background: VE, transform: `rotate(${r}deg)`, transformOrigin: "50% 100%", bottom: -10 }} />)}</div>
      {[1, 2].map((i) => <div key={i} style={{ position: "absolute", left: x0 + col * i - 3, top: y0, width: 6, height: 620, background: VE }} />)}{[306, 612].map((y) => <div key={y} style={{ position: "absolute", left: x0, top: y0 + y - 3, width: w, height: 6, background: VE }} />)}
      {c.miudo && <div style={{ position: "absolute", left: x0 + col + 18, top: y0 + 18, width: col - 36, font: "800 30px/1.22 Mont", letterSpacing: "-.04em", color: CR, textAlign: "center" }}>{c.miudo.split(" ").filter((_, i) => t > c.de + 0.12 + i * 0.07).join(" ")}</div>}
      {c.lado && <div style={{ position: "absolute", left: x0 + w - 62, top: y0 - 296, fontFamily: "Bloco", fontSize: 44, lineHeight: 1, letterSpacing: 2, color: VE, writingMode: "vertical-rl" }}>{c.lado}</div>}
      <T x={{ tipo: "bloco", p: c.numero, x: x0 + col, y: y0 - 330, tam: 318, t: c.tNumero, cor: "b" }} />
      <T x={{ tipo: "grossa", p: c.forte, x: x0 + 300, y: y0 + 490, tam: Math.min(270, (700 / larg(c.forte, "800 100px Mont")) * 112), t: c.tForte }} />
      <T x={{ tipo: "bloco", p: c.bloco, x: x0 + 455, y: y0 + 770, tam: 230, t: c.tBloco }} /><T x={{ tipo: "laco", p: c.laco, x: x0 + 455 + larg(c.bloco, "230px Bloco") / 2 + 14, y: y0 + 850, tam: 130, t: c.tLaco, rot: -4 }} />
      <svg style={{ position: "absolute", left: x0 + 770, top: y0 - 420 }} width="170" height="90"><path d="M8 20 L20 78 L36 18 L50 80 L66 14 L78 82 L96 12 L106 80 L124 16 L134 76 L152 10 L160 70" fill="none" stroke="#f2e9e9" strokeWidth="7" strokeLinejoin="round" strokeLinecap="round" /></svg>
    </AbsoluteFill><AbsoluteFill style={{ background: "radial-gradient(rgba(0,0,0,.16) 1px,transparent 2px) 0 0/7px 9px" }} /><Textura op={0.35} /><Pelicula />{txt(true)}</AbsoluteFill>;
  }
  if (c.tipo === "chao") {
    const p = Easing.out(Easing.cubic)(Math.min(1, d / 0.85)), cw = 420, chh = 300, g = 16;
    return <AbsoluteFill style={{ background: "#1a0507", overflow: "hidden", perspective: 1500 }}><div style={{ position: "absolute", left: 540, top: 960, transformStyle: "preserve-3d", transform: `translateZ(${interpolate(p, [0, 1], [620, 60]) - d * 60}px) rotateX(${interpolate(p, [0, 1], [18, 40])}deg) rotateZ(${interpolate(p, [0, 1], [-34, -17])}deg)`, filter: d < 0.12 ? "blur(9px)" : undefined }}>
      <div style={{ position: "absolute", left: -2000, top: -2200, width: 4000, height: 4000, background: `radial-gradient(circle at 50% 55%,#A81A25,${VE} 60%)` }} />
      {Array.from({ length: 63 }, (_, i) => { const a = (i % 7) - 3, b = Math.floor(i / 7) - 4; if (c.palavras.some((w) => w.lin === b && (w.col === a || w.col + 1 === a))) return null; const q = pr(t, c.de + 0.1 + (Math.abs(a) + Math.abs(b)) * 0.055, 6); return (
        <div key={i} style={{ position: "absolute", left: a * (cw + g) - cw / 2, top: b * (chh + g) - chh / 2, width: cw, height: chh, borderRadius: 24, overflow: "hidden", border: "2px solid rgba(255,255,255,.35)", opacity: q, filter: `brightness(.95) saturate(.8) blur(${(1 - q) * 10}px)` }}><Img src={url(c.imgs[(i * 3 + Math.floor(i / 7)) % c.imgs.length])} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>); })}
      {c.palavras.map((w, i) => { const tam = w.tam ?? 280, l = larg(w.p, `${tam}px Bloco`); return <div key={i} style={{ position: "absolute", left: w.col * (cw + g) - cw / 2 + (2 * cw + g - l) / 2, top: w.lin * (chh + g) - chh / 2 + (chh - tam) / 2, fontFamily: "Bloco", fontSize: tam, lineHeight: 1, display: "flex", color: "#EFECE8" }}>{[...w.p].map((k, j) => { const q = pr(t, w.t + (j * 1.2) / Q, 5, Easing.out(Easing.back(1.8))); return <span key={j} style={{ whiteSpace: "pre", transform: `scale(${q})`, opacity: Math.min(1, q * 2), textShadow: "7px 9px 0 rgba(20,2,4,.75)" }}>{k}</span>; })}</div>; })}
    </div><AbsoluteFill style={{ background: "linear-gradient(rgba(10,2,3,.85),transparent 22%,transparent 80%,rgba(10,2,3,.5))" }} />{txt(true)}</AbsoluteFill>;
  }
  if (c.tipo === "galeria") {
    const p = interpolate(t, [c.gira - 0.12, c.gira + 0.3], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) }), gw = 1240, gh = 1100, vel = p > 0.05 && p < 0.95;
    const foto = (s: string, x: number) => <div style={{ position: "absolute", left: x, top: 0, width: gw, height: gh, overflow: "hidden", background: "#ddd" }}><Img src={url(s)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.35) brightness(1.1)" }} /><div style={{ position: "absolute", right: 110, top: 90, width: 280, height: 280, borderRadius: "50%", background: "#C4152A", mixBlendMode: "multiply" }} /><div style={{ position: "absolute", inset: 0, background: "linear-gradient(200deg,transparent 62%,rgba(190,16,36,.9))", mixBlendMode: "multiply" }} /></div>;
    return <AbsoluteFill style={{ background: "#E4E2E0", overflow: "hidden", perspective: 1300 }}><div style={{ position: "absolute", left: 540, top: 960, transform: `rotateZ(${90 * (1 - p)}deg) scale(${0.72 + 0.1 * p + d * 0.02}) translate(${-gw / 2 + (1 - p) * (gw + 40)}px,${-gh / 2}px)`, filter: vel ? "blur(10px)" : "drop-shadow(-3px 0 0 rgba(255,0,60,.35)) drop-shadow(3px 0 0 rgba(0,160,255,.35))" }}>
      {foto(c.imgs[0], -gw - 40)}<div style={{ position: "absolute", left: 0, top: 0, width: gw, height: gh, background: "#E8E6E4" }}><T x={{ tipo: "bloco", p: c.bloco, x: gw / 2, y: 50, tam: Math.min(980, (1120 / larg(c.bloco, "100px Bloco")) * 100), estica: Math.min(2.4, 960 / Math.min(980, (1120 / larg(c.bloco, "100px Bloco")) * 100)), t: c.tBloco }} /><T x={{ tipo: "grossa", p: c.forte, x: 330, y: 620, tam: 310, t: c.tForte }} /><T x={{ tipo: "serifa", p: c.serifa, x: 250, y: 400, tam: 190, t: c.tSerifa }} /></div>
      {foto(c.imgs[1], gw + 40)}{foto(c.imgs[2], 2 * gw + 80)}</div><AbsoluteFill style={{ boxShadow: "inset 0 0 160px rgba(0,0,0,.35)" }} />{txt(true)}</AbsoluteFill>;
  }
  if (c.tipo === "tvs") {
    const tv = [[-90, -60, 620, 0], [560, -90, 640, 1], [-190, 420, 400, 2], [215, 330, 660, 3], [890, 430, 420, 1], [-240, 830, 440, 0], [860, 860, 470, 2], [-200, 1250, 430, 3], [850, 1300, 460, 0], [230, 900, 620, 2]];
    return <AbsoluteFill style={{ background: "linear-gradient(#2a2e33,#0b0d11 45%)", overflow: "hidden" }}><AbsoluteFill style={{ transform: tr }}>
      {tv.map(([x, y, w, s], i) => { const h = w * 0.76, chi = rnd(Math.floor(t * 12) + i * 7, 4) > 0.88; return <div key={i} style={{ position: "absolute", left: x, top: y, width: w, height: h, borderRadius: 22, background: i % 3 === 1 ? "linear-gradient(#4a3022,#24160f)" : "linear-gradient(#34383d,#15171a)", boxShadow: "0 24px 50px rgba(0,0,0,.8), inset 0 2px 0 rgba(255,255,255,.14)", transform: `rotate(${(rnd(i, 3) - 0.5) * 6}deg)` }}>
        <div style={{ position: "absolute", left: w * 0.06, top: h * 0.09, width: w * 0.7, height: h * 0.8, borderRadius: "14% / 16%", overflow: "hidden", border: "9px solid #0a0a0b", filter: `brightness(${chi ? 1.7 : 1.05}) ${i % 4 === 2 ? "sepia(1) hue-rotate(165deg) saturate(3.4)" : "saturate(.8)"}` }}><Midia src={c.telas[s % c.telas.length]} de={c.de} /><div style={{ position: "absolute", inset: 0, background: `${linhas}, radial-gradient(ellipse at 40% 30%,rgba(255,255,255,.2),transparent 55%)`, boxShadow: "inset 0 0 50px rgba(0,0,0,.7)" }} /></div>
        {[0.2, 0.42].map((k) => <div key={k} style={{ position: "absolute", left: w * 0.815, top: h * k, width: w * 0.11, height: w * 0.11, borderRadius: "50%", background: "radial-gradient(#777,#1c1c1e 60%)", border: "2px solid #000" }} />)}{[0.68, 0.73, 0.78].map((k) => <div key={k} style={{ position: "absolute", left: w * 0.81, top: h * k, width: w * 0.13, height: 4, background: "#050505" }} />)}</div>; })}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 45% at 50% 62%,rgba(8,12,18,.72),transparent)" }} />{obj(false)}{txt(false)}
      {c.recorte && <div style={{ position: "absolute", inset: 0, transform: `translate(${c.px ?? 0}px,${c.py ?? 0}px) scale(${c.pz ?? 1})`, transformOrigin: "50% 100%", filter: "brightness(.86) contrast(1.1) saturate(.85)" }}><Video src={c.recorte} ini={c.ini} de={c.de} alfa style={{ position: "absolute", bottom: 0, width: W }} /></div>}
      {txt(true)}{obj(true)}</AbsoluteFill><AbsoluteFill style={{ boxShadow: "inset 0 0 240px rgba(0,0,0,.75)" }} /></AbsoluteFill>;
  }
  if (c.tipo === "papel") {
    const h = 760, y = (H - h) / 2, im = c.imgs, n = Math.max(0, c.tira.filter((k) => t >= k.t - 0.04).length), total = c.tira.map((k) => k.p).join(" "), lw = larg(total, "800 58px PlayI") + 90, cob = n / c.tira.length, abre = pr(t, c.tira[Math.max(0, n - 1)].t, 5);
    const lg = lw * Math.max(0, cob - (1 - abre) / c.tira.length);
    return <AbsoluteFill style={{ background: "#050406" }}><div style={{ position: "absolute", left: 0, right: 0, top: y, height: h, overflow: "hidden", background: `radial-gradient(circle at 60% 40%,#7d0c12,${VE})` }}>{ondas(d, "rgba(255,255,255,.12)", 1)}<div style={{ position: "absolute", inset: 0, transform: `scale(${1 + d * 0.035})` }}>
      <Rasgo s={3} style={{ left: 24, top: 40, width: 400, height: 650, transform: "rotate(-4deg)" }}><Midia src={im[0]} de={c.de} /></Rasgo><Rasgo s={8} style={{ left: 660, top: -40, width: 470, height: 400, transform: "rotate(5deg)" }}><Midia src={im[1 % im.length]} de={c.de} /></Rasgo>
      <div style={{ position: "absolute", left: 345, top: 95, width: 430, height: 540, borderRadius: 26, overflow: "hidden", boxShadow: "0 26px 50px rgba(0,0,0,.65)", transform: "rotate(1deg)" }}><Midia src={im[2 % im.length]} de={c.de} /></div>
      <Rasgo s={5} borda={0} style={{ left: 1020 - lw, top: 580, width: Math.max(1, lg), height: 116, transform: "rotate(-3deg)", opacity: lg > 4 ? 1 : 0 }}><div style={{ width: lw, height: 116, background: "#F2EEE6", padding: "14px 40px", font: "58px/1.3 PlayI", color: "#2a2422", whiteSpace: "pre", letterSpacing: "-.02em" }}>{total}</div></Rasgo></div><div style={{ position: "absolute", inset: 0, background: linhas, opacity: 0.35 }} /></div>{txt(true)}</AbsoluteFill>;
  }
  if (c.tipo === "janela") return <AbsoluteFill style={{ background: CH }}><AbsoluteFill style={{ background: "repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 2px,transparent 2px 9px)" }} /><div style={{ position: "absolute", left: 75, top: 490, width: 930, height: 930, borderRadius: 120, overflow: "hidden", border: `4px solid ${VM}`, boxShadow: "0 30px 70px rgba(0,0,0,.7)" }}><Midia src={c.src} de={c.de} ini={c.ini} style={{ transform: `scale(${1.05 + d * 0.03})`, filter: "saturate(.45) brightness(1.12) sepia(.12) hue-rotate(215deg)" }} /><div style={{ position: "absolute", inset: 0, background: linhas }} /></div>{txt(false)}{txt(true)}</AbsoluteFill>;
  if (c.tipo === "filme") {
    const q = (i: number) => { const p = pr(t, c.de + i * 0.03, 11); return (i === 1 ? -1 : 1) * (1 - p) * 420; };
    const quadro = (i: number, ch: React.ReactNode) => <div style={{ position: "absolute", left: 68 + q(i), top: 150 + i * 545, width: 944, height: 505, borderRadius: 60, background: "#CBC9C7", overflow: "hidden" }}>{ch}</div>;
    const pal = (k: { p: string; laco?: string; t: number }) => { const tam = 452, l = larg(k.p, `${tam}px Bloco`), ex = Math.min(1.75, 850 / l); return <><div style={{ position: "absolute", left: 472, top: 26, transform: `scaleX(${ex}) translateX(-50%)`, transformOrigin: "0 0", fontFamily: "Bloco", fontSize: tam, lineHeight: 1, display: "flex", color: "#111" }}>{[...k.p].map((ch, j) => { const p = pr(t, k.t + (j * 1.3) / Q, 6, Easing.linear); return <span key={j} style={{ whiteSpace: "pre", opacity: p * 0.98, WebkitMaskImage: "radial-gradient(circle,#000 38%,transparent 60%)", WebkitMaskSize: p < 0.9 ? "8px 8px" : "8px 8px, 100% 100%", ...(p >= 0.9 ? { WebkitMaskImage: "none" } : {}) }}>{ch}</span>; })}</div>{k.laco && <T x={{ tipo: "laco", p: k.laco, x: 56, y: 6, tam: 150, t: k.t }} />}</>; };
    return <AbsoluteFill style={{ background: "#181716", overflow: "hidden" }}><AbsoluteFill style={{ background: "radial-gradient(rgba(255,255,255,.10) 1.4px,transparent 2px) 0 0/9px 9px" }} />{quadro(0, pal(c.cima))}
      {quadro(1, <><AbsoluteFill style={{ width: 944 }}>{ondas(d * 1.2, "rgba(30,30,30,.35)", 1)}</AbsoluteFill>{c.meio?.img ? <div style={{ position: "absolute", inset: 0, transform: `translateY(${(1 - pr(t, c.meio.t, 9)) * 100}%)` }}><div style={{ position: "absolute", inset: 0, background: "#C4152A" }} /><div style={{ position: "absolute", inset: 0, mixBlendMode: "multiply" }}><Reticula src={c.meio.img} ponto={10} /></div></div> :
        [[472, 1.25, 0], [235, 0.86, 0.1], [710, 0.86, 0.16]].map(([x, z, a], i) => <svg key={i} viewBox="-100 -210 200 210" width={330 * z} style={{ position: "absolute", left: x - 165 * z, bottom: -(1 - pr(t, (c.meio?.t ?? c.de) + a, 9)) * 480, filter: "drop-shadow(0 0 16px rgba(0,0,0,.35))" }}><defs><pattern id={`r${i}`} width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#C81D30" /><circle cx="3.5" cy="3.5" r="1.7" fill="#8d0f1e" /></pattern></defs><path d="M0 -205 C32 -205 42 -178 38 -150 C35 -124 22 -112 20 -104 C28 -90 84 -88 92 -44 L96 0 L-96 0 L-92 -44 C-84 -88 -28 -90 -20 -104 C-22 -112 -35 -124 -38 -150 C-42 -178 -32 -205 0 -205Z" fill={`url(#r${i})`} /></svg>)}</>)}
      {quadro(2, pal(c.baixo))}<Textura op={0.55} /><Pelicula />{txt(true)}</AbsoluteFill>;
  }
  if (c.tipo === "objeto") return <AbsoluteFill style={{ background: "#191919" }}><div style={{ position: "absolute", left: 0, right: 0, top: 470, height: 960, overflow: "hidden", background: "radial-gradient(ellipse at 40% 35%,#5b5a57,#2f2f2d 75%)" }}><div style={{ position: "absolute", left: 120, top: 130, width: 840, height: 640, borderRadius: 40, overflow: "hidden", transform: `scale(${interpolate(d, [0, 0.35], [1.35, 1], { ...cl, easing: eo }) + d * 0.02}) rotate(-2deg)`, filter: `grayscale(.55) contrast(1.15) brightness(.92) blur(${interpolate(d, [0, 0.22], [12, 0], cl)}px)`, boxShadow: "0 30px 70px rgba(0,0,0,.6)" }}><Midia src={(c.src ?? c.img)!} de={c.de} ini={c.ini} /></div>
    <svg width={W} height="960" style={{ position: "absolute", inset: 0 }}>{["M230 -10 C310 260 470 420 560 960", "M770 -10 C860 330 760 640 690 960"].map((p, i) => <path key={i} d={p} fill="none" stroke="#A3121F" strokeWidth={i ? 7 : 12} opacity=".85" pathLength={1} strokeDasharray="1 1" strokeDashoffset={Math.max(0, 1 - (d - 0.1) * 2.4)} />)}</svg></div><Textura op={0.6} /><Pelicula />{obj(true)}{txt(true)}{txt(false)}</AbsoluteFill>;
  if (c.tipo === "tiras") {
    const y = [430, 610, 800], h = [900, 1310, 1000];
    return <AbsoluteFill style={{ background: CR, overflow: "hidden" }}>{ondas(d * 0.9, "#C9404F", 0.35)}{c.imgs.slice(0, 3).map((m, i) => { const p = pr(t, c.de + i * 0.05, 11); return <div key={i} style={{ position: "absolute", left: 130 + i * 288, top: y[i] + (1 - p) * (i % 2 ? 700 : -700), width: 262, height: h[i], overflow: "hidden", transform: `skewY(${(1 - p) * -9}deg) rotate(${(1 - p) * -7}deg)`, transformOrigin: "50% 100%" }}><Midia src={m.src} de={c.de} style={{ objectPosition: m.foco, transform: `scale(${(m.zoom ?? 1) + d * 0.03})`, filter: "contrast(1.05) saturate(.85)" }} /></div>; })}{txt(false)}{txt(true)}</AbsoluteFill>;
  }
  const m = pr(t, c.tMarca, 9), bola = (i: number) => { const u = Math.max(0, t - c.tMarca + 0.55 - i * 0.07), k = 940 - Math.abs(Math.cos(u * 5.2)) * 420 * Math.exp(-u * 1.5); return u <= 0 || u > 1.25 ? null : <div key={i} style={{ position: "absolute", left: 300 + i * 190 + u * 130, top: k + 60, width: 44, height: 44 + 26 * Math.abs(Math.sin(u * 5.2)) * Math.exp(-u * 2), borderRadius: "50%", background: i === 1 ? "#B00713" : "#fff", boxShadow: `0 0 34px ${i === 1 ? "#f0142a" : "rgba(255,255,255,.7)"}`, opacity: interpolate(u, [1.05, 1.25], [1, 0], cl) }} />; };
  const tb = Math.min(300, (820 / larg(c.marca, "100px Bloco")) * 100);
  return <AbsoluteFill style={{ background: "#000" }}>{[0, 1, 2].map(bola)}{c.simbolo && <div style={{ position: "absolute", left: 0, right: 0, top: 660, textAlign: "center", opacity: pr(t, c.tMarca + 0.35, 8) }}><Img src={url(c.simbolo)} style={{ height: 210 }} /></div>}
    <div style={{ position: "absolute", left: 0, right: 0, top: 890, display: "flex", justifyContent: "center", fontFamily: "Bloco", fontSize: tb, lineHeight: 1, whiteSpace: "pre", color: "#F3ECDD", opacity: m, letterSpacing: 2, textShadow: `0 0 26px rgba(255,235,210,.55), ${(1 - m) * -34}px 0 0 rgba(230,10,30,.8), ${(1 - m) * 26}px 0 0 rgba(255,255,255,.4)`, filter: m < 0.98 ? `blur(${(1 - m) * 6}px)` : undefined }}>{c.marca}</div>
    {(c.linhas ?? []).map((l, i) => <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 890 + tb + 46 + i * 50, textAlign: "center", font: "italic 800 31px Mont", color: "#d9d2c6", letterSpacing: ".01em", clipPath: `inset(0 ${100 - 100 * pr(t, c.tMarca + 0.55 + i * 0.1, 12)}% 0 0)` }}>{l}</div>)}{txt(false)}{txt(true)}</AbsoluteFill>;
};

// ---------- transições: a cena nova diz como ENTRA ----------
const zz = (d: number) => { const p: number[][] = []; for (let i = 0; i <= 18; i++) p.push([50 + Math.sin(i * 1.9) * 3.4 + (rnd(i, 21) - 0.5) * 5 + d, (i / 18) * 100]); return p; };
// As larguras são medidas em canvas: só desenha depois de a fonte carregar, senão a palavra sai do lugar.
export const Ideia: React.FC<{ roteiro: RoteiroIdeia }> = (p) => {
  const [ok, setOk] = useState(false), [h] = useState(() => delayRender("fontes"));
  useEffect(() => { ideiaFonts.then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  return ok ? <Filme {...p} /> : null;
};
const Filme: React.FC<{ roteiro: RoteiroIdeia }> = ({ roteiro: r }) => {
  const t = useT(), { fps } = useVideoConfig(), q = 1 / Q, e = 0.0005;
  return <AbsoluteFill style={{ background: "#000" }}>
    {r.cenas.map((c, i) => {
      const prox = r.cenas[i + 1], n = prox?.entra, u = (t - c.de) / q, k = prox ? (t - prox.de) / q : -99;                                                   // u e k em quadros de 24
      const fica = n === "rasgo" ? 8 * q : n === "recorte-negativo" ? 2 * q : 0; if (t < c.de - e || t >= c.ate + fica - e) return null;
      let st: React.CSSProperties = {};
      if (c.entra === "flash") { const b = [2.5, 1.6, 1, 2.1, 1.4, 1.12][Math.floor(u)] ?? 1; st = b > 1 ? { filter: `brightness(${b}) contrast(${1 + (b - 1) * 0.12}) blur(${(b - 1) * 2.2}px)` } : {}; }
      if (c.entra === "raio" && u < 6) { const p = eo(u / 6); st = { transform: `scale(${1.7 - 0.7 * p})`, filter: `blur(${(1 - p) * 16}px)` }; }
      if (c.entra === "chicote" && u < 5) { const p = eo(u / 5); st = { transform: `translateY(${(1 - p) * -30}%) scale(${1 + (1 - p) * 0.75})`, filter: `blur(${(1 - p) * 20}px)` }; }
      if (c.entra === "barras" && u < 5) st = { filter: `brightness(${1 + (5 - u) * 0.45}) blur(${(5 - u) * 2.4}px)` };
      if (n === "chicote" && k > -4) st = { transform: `translateY(${((k + 4) / 4) ** 2 * 30}%) scale(${1 + ((k + 4) / 4) ** 2 * 0.65})`, filter: `blur(${(k + 4) * 5}px)` };
      if (c.entra === "recorte-negativo" && u < 4) return <CenaV key={i} c={c} fase={u < 2 ? "negativo" : "branco"} />;
      if (n === "rasgo" && k > -5) {
        const ab = k < 0 ? 0.35 * ((k + 5) / 5) : 0.35 + ((k / 8) ** 2) * 62, a = zz(0), pol = (l: boolean) => `polygon(${l ? "0% 0%," : "100% 0%,"}${a.map((p) => `${p[0]}% ${p[1]}%`).join(",")},${l ? "0% 100%" : "100% 100%"})`;
        return <AbsoluteFill key={i} style={{ zIndex: 5 }}>{[true, false].map((l) => <AbsoluteFill key={String(l)} style={{ transform: `translateX(${(l ? -1 : 1) * ab}%) rotate(${(l ? -1 : 1) * Math.max(0, k) * 0.5}deg)`, transformOrigin: "50% 100%", filter: `drop-shadow(${l ? 9 : -9}px 0 0 #F4F0E8) drop-shadow(0 0 18px rgba(0,0,0,.6))` }}><AbsoluteFill style={{ clipPath: pol(l) }}><CenaV c={c} /></AbsoluteFill></AbsoluteFill>)}</AbsoluteFill>;
      }
      const bar = n === "barras" && k > -9 ? Easing.inOut(Easing.quad)((k + 9) / 9) * 540 : 0;
      return <AbsoluteFill key={i} style={{ ...st, overflow: "hidden" }}><CenaV c={c} />{bar > 0 && [0, 1].map((b) => <div key={b} style={{ position: "absolute", left: -40, right: -40, [b ? "bottom" : "top"]: -30, height: bar + 30, background: "#040304", filter: "blur(13px)" }} />)}</AbsoluteFill>;
    })}
    {r.cenas.filter((c) => c.entra === "negativo").map((c, i) => { const k = Math.floor((t - c.de) / q + e), y = c.tipo === "tiras" ? 45 : 50; return <React.Fragment key={i}>{k >= -4 && k <= -2 && <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: `${y}%`, background: "#fff", mixBlendMode: "difference" }} />}{k >= -2 && k <= 0 && <div style={{ position: "absolute", left: 0, right: 0, top: `${y}%`, bottom: 0, background: "#fff", mixBlendMode: "difference" }} />}</React.Fragment>; })}
    {r.voz && <Audio src={url(r.voz)} volume={r.vozVol ?? 1} />}{r.musica && <Audio src={url(r.musica)} startFrom={Math.round((r.musicaIni ?? 0) * fps)} volume={(f) => (r.musicaVol ?? 0.3) * interpolate(f, [(r.dur - 0.8) * fps, r.dur * fps], [1, 0], cl)} />}
    {(r.sfx ?? []).map((s, i) => <Sequence key={i} from={Math.max(0, Math.round(s.t * fps))} layout="none"><Audio src={url(s.src)} volume={s.vol ?? 0.5} /></Sequence>)}
  </AbsoluteFill>;
};
