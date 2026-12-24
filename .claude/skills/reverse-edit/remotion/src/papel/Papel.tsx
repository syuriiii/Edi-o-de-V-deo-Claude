import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, random, Sequence } from "remotion";
import { loadFont } from "@remotion/fonts";
// ============================================================
// Estilo "papel-reticula" — medido na referência (ver styles/papel-reticula/STYLE.md)
// Tudo é guiado por um roteiro JSON: cenas -> camadas. Canvas 1080x1920, 30 fps.
// ============================================================
const F = (family: string, file: string, weight: string) => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const papelFonts = Promise.all([
  F("Tinos", "Tinos-400.ttf", "400"), F("Inter", "Inter-400.ttf", "400"), F("Inter", "Inter-500.ttf", "500"), F("Inter", "Inter-600.ttf", "600"),
  F("Inter Tight", "InterTight-600.ttf", "600"), F("Inter Tight", "InterTight-700.ttf", "700"), F("Archivo", "Archivo-900.ttf", "900"),
]);
export const COR = { papel: "#F4F6F3", tinta: "#161816", ouro: "#B08420" };

type Base = { x: number; y: number; dx?: number; dy?: number; at?: number }; // dx/dy = deslocamento inicial (parallax)
export type Palavra = { w: string; at: number; ouro?: boolean };
export type Camada = Base & (
  | { tipo: "texto"; papel: "serif" | "linha" | "hero" | "caps"; size: number; track?: number; palavras: Palavra[]; letras?: boolean; caixa?: boolean; abre?: "esquerda" | "centro" }
  | { tipo: "paragrafo"; w: number; size: number; texto: string; ultima?: "center" | "left"; track?: number }
  | { tipo: "rotulo"; size: number; texto: string }
  | { tipo: "img"; src: string; w: number; h: number; card?: number; raio?: number; blocos?: boolean; solido?: boolean; moldura?: boolean }
  | { tipo: "pisca"; srcs: string[]; w: number; h: number; cada?: number; raio?: number; sombra?: boolean; mult?: boolean }
  | { tipo: "forma"; forma: "quadrado" | "circulo" | "asterisco" | "painel" | "barra"; w: number; h?: number; cor?: string; giro?: number }
);
export type Cena = {
  de: number; ate: number; camadas: Camada[];
  entra?: "foco" | "zoom" | "corte";       // foco: desfocado->nítido | zoom: sai do borrão radial
  sai?: "foco" | "zoom" | "dissolve" | "corte";
  zoom0?: number;                            // escala inicial da câmera (assenta em 1)
};
export type Roteiro = { dur: number; audio?: string; musica?: string; musicaVol?: number; sfx?: { src: string; at: number; vol?: number }[]; cenas: Cena[] };

const FPS = 30, TAU = 0.6, ANTES = 3 / FPS;
const cl = (v: number) => Math.max(0, Math.min(1, v));
const out3 = (v: number) => 1 - Math.pow(1 - cl(v), 3);

const Texto: React.FC<{ c: Extract<Camada, { tipo: "texto" }>; t: number }> = ({ c, t }) => {
  const est = {
    serif: { fontFamily: "Tinos", fontWeight: 400, tr: -0.045 }, linha: { fontFamily: "Inter", fontWeight: 600, tr: -0.065 },
    hero: { fontFamily: "Inter Tight", fontWeight: 700, tr: -0.012 }, caps: { fontFamily: "Inter", fontWeight: 400, tr: -0.095 },
  }[c.papel];
  const t0 = c.palavras[0].at - ANTES;
  // o tracking entra solto e fecha: assinatura do estilo
  const tr = (c.track ?? est.tr) + 0.055 * Math.exp(-Math.max(0, t - t0) / 0.45) * (c.papel === "hero" ? 0.6 : 1);
  const corBase = c.caixa ? "#F7F7F4" : c.papel === "hero" ? COR.ouro : COR.tinta;
  const abre = out3((t - t0) / 0.4);
  const recorte = !c.caixa ? undefined : c.abre === "centro" ? `inset(0 ${50 * (1 - abre)}% 0 ${50 * (1 - abre)}%)` : `inset(0 ${100 * (1 - abre)}% 0 0)`;
  return (
    <div style={{ ...est, fontSize: c.size, letterSpacing: `${tr}em`, lineHeight: c.caixa ? 0.93 : 1, whiteSpace: "pre", color: corBase, clipPath: recorte,
      background: c.caixa ? COR.ouro : undefined, padding: c.caixa ? "0 0.06em 0 0.05em" : undefined }}>
      {c.palavras.map((p, i) => {
        const q = cl((t - p.at + ANTES) / (c.papel === "hero" ? 0.33 : 0.27));
        return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", opacity: q, color: p.ouro ? COR.ouro : undefined, filter: q < 1 ? `blur(${(1 - q) * 4}px)` : undefined }}>
          {c.letras ? [...p.w].map((ch, k) => <span key={k} style={{ opacity: cl((t - p.at + ANTES - k * 0.045) / 0.25) }}>{ch}</span>) : p.w}{i < c.palavras.length - 1 ? " " : ""}</span>;
      })}
    </div>
  );
};

const Card: React.FC<{ w: number; h: number; e: number; raio: number; children: React.ReactNode }> = ({ w, h, e, raio, children }) => (
  <div style={{ position: "relative", width: w, height: h }}>
    {/* sombra longa para baixo-direita + lateral extrudada */}
    <div style={{ position: "absolute", inset: 0, transform: `translate(${e * 2}px,${e * 2.6}px)`, background: "rgba(0,0,0,.72)", filter: `blur(${e * 1.4}px)`, borderRadius: raio }} />
    {Array.from({ length: Math.round(e) }, (_, i) => <div key={i} style={{ position: "absolute", inset: 0, transform: `translate(${e - i}px,${e - i}px)`, background: "#1c1e1c", borderRadius: raio }} />)}
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", borderRadius: raio }}>{children}</div>
  </div>
);

const Conteudo: React.FC<{ c: Camada; t: number; cena: Cena; id: string }> = ({ c, t, cena, id }) => {
  const f = Math.round(t * FPS), at = c.at ?? cena.de;
  if (c.tipo === "texto") return <Texto c={c} t={t} />;
  const q = c.at == null ? 1 : cl((t - at) / 0.3);
  if (c.tipo === "paragrafo") return <div style={{ width: c.w, fontFamily: "Inter", fontWeight: 500, fontSize: c.size, lineHeight: 1.12, letterSpacing: `${c.track ?? -0.045}em`, textAlign: "justify", textAlignLast: c.ultima ?? "left", color: COR.tinta, opacity: q }}>{c.texto}</div>;
  if (c.tipo === "rotulo") return <div style={{ fontFamily: "Archivo", fontWeight: 900, fontSize: c.size, letterSpacing: "0.005em", lineHeight: 1, whiteSpace: "pre", color: COR.tinta, opacity: q }}>{c.texto}</div>;
  if (c.tipo === "img") {
    const im = <Img src={staticFile(c.src)} style={{ width: c.w, height: c.h, objectFit: "cover", display: "block", filter: "grayscale(1)" }} />;
    const k = f - Math.round(at * FPS);
    const blocos = c.blocos && k < 12 ? [0, 1, 2].filter((i) => k < 12 - i * 2).map((i) => {
      const s = `${id}${Math.floor(k / 2)}${i}`;
      return <div key={i} style={{ position: "absolute", background: "#F4F5F2", left: `${random(s + "x") * 75}%`, top: `${random(s + "y") * 70}%`, width: `${18 + random(s + "w") * 16}%`, height: `${12 + random(s + "h") * 24}%` }} />;
    }) : null;
    const dentro = <div style={{ position: "relative", width: c.w, height: c.h, opacity: q, borderRadius: c.raio, overflow: "hidden", outline: c.moldura ? "2px solid rgba(20,22,20,.55)" : undefined, outlineOffset: 8 }}>{im}{blocos}</div>;
    return c.card ? <Card w={c.w} h={c.h} e={c.card} raio={c.raio ?? 3}>{dentro}</Card> : dentro;
  }
  if (c.tipo === "pisca") {
    const i = Math.floor((f - Math.round(at * FPS)) / (c.cada ?? 4)); // troca seca, sem fusão
    const idx = ((i % c.srcs.length) + c.srcs.length) % c.srcs.length;
    return <div style={{ width: c.w, height: c.h, overflow: "hidden", borderRadius: c.raio, opacity: q, boxShadow: c.sombra ? "38px 38px 46px rgba(0,0,0,.28)" : undefined }}>
      {c.srcs.map((s, j) => <Img key={j} src={staticFile(s)} style={{ position: "absolute", width: c.w, height: c.h, objectFit: "cover", opacity: j === idx ? 1 : 0, filter: "grayscale(1)", borderRadius: c.raio }} />)}</div>;
  }
  const cor = c.cor ?? COR.tinta, h = c.h ?? c.w, g = (c.giro ?? 0) * (t - cena.de);
  if (c.forma === "barra") return <div style={{ width: c.w, height: h * out3((t - at) / 0.9), background: cor }} />;
  if (c.forma === "asterisco") return <svg width={c.w} height={c.w} viewBox="-50 -50 100 100" style={{ transform: `rotate(${g}deg)`, opacity: q, overflow: "visible" }}>
    {[0, 72, 144, 216, 288].map((a) => <line key={a} x1={0} y1={0} x2={0} y2={-46} stroke={cor} strokeWidth={6} transform={`rotate(${a})`} />)}</svg>;
  return <div style={{ width: c.w, height: h, background: cor, opacity: q, borderRadius: c.forma === "circulo" ? "50%" : 0, transform: `rotate(${g}deg)` }} />;
};

const CenaV: React.FC<{ c: Cena; t: number; n: number }> = ({ c, t, n }) => {
  const u = t - c.de, r = c.ate - t;
  const d = Math.exp(-u / TAU);                     // câmera: decaimento exponencial, nunca para de vez
  const s = Math.pow(cl(1 - r / 0.3), 2.2);         // saída nos últimos 9 quadros
  const sai = c.sai ?? "foco";
  const escala = 1 + ((c.zoom0 ?? 1.06) - 1) * d - (sai === "foco" ? 0.09 * s : 0) - 0.006 * u;
  return (
    <AbsoluteFill style={{ transform: `scale(${escala})` }}>
      <div style={{ position: "absolute", inset: -600, background: COR.papel }} />
      {c.camadas.map((l, i) => {
        const mult = (l.tipo === "img" && !l.card && !l.solido) || (l.tipo === "pisca" && l.mult);
        return <div key={i} style={{ position: "absolute", left: l.x, top: l.y, transform: `translate(${(l.dx ?? 0) * d}px,${(l.dy ?? 0) * d}px)`, mixBlendMode: mult ? "multiply" : undefined }}>
          <Conteudo c={l} t={t} cena={c} id={`${n}-${i}`} /></div>;
      })}
    </AbsoluteFill>
  );
};

// retícula: ponto escuro + brilho deslocado na diagonal (relevo), linhas alternadas. Período medido 3,2 px @470 = 7,35 px @1080
const Reticula: React.FC<{ o: number }> = ({ o }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o }}>
    <defs><pattern id="ret" width={14.7} height={14.7} patternUnits="userSpaceOnUse">
      {[[3.7, 3.7], [11.05, 11.05]].map(([x, y], i) => <g key={i}>
        <circle cx={x} cy={y} r={2.5} fill="#000" fillOpacity={0.36} />
        <ellipse cx={x + 3.6} cy={y + 3.6} rx={5} ry={1.9} transform={`rotate(-45 ${x + 3.6} ${y + 3.6})`} fill="#fff" fillOpacity={0.5} /></g>)}
    </pattern></defs><rect width={1080} height={1920} fill="url(#ret)" />
  </svg>
);

export const Papel: React.FC<{ roteiro: Roteiro }> = ({ roteiro }) => {
  const f = useCurrentFrame(), t = f / FPS;
  const n = roteiro.cenas.findIndex((c) => t >= c.de - 1e-6 && t < c.ate - 1e-6);
  const c = roteiro.cenas[n];
  let foco = 0, raio = 0, some = 1;
  if (c) {
    const e = c.entra ?? "foco", s = c.sai ?? "foco", u = t - c.de, r = c.ate - t;
    if (e === "foco") foco = 26 * Math.pow(1 - cl(u / 0.22), 1.6);
    if (e === "zoom") raio = Math.pow(1 - cl(u / 0.14), 1.4);
    if (s === "foco") foco = Math.max(foco, 7 * Math.pow(1 - cl(r / 0.12), 1.5));
    if (s === "zoom") raio = Math.max(raio, Math.pow(1 - cl(r / 0.36), 1.3));
    if (s === "dissolve") some = cl(r / 0.14);
  }
  const N = 20; // borrão radial: cópias escaladas; franja azul/laranja por cópia
  return (
    <AbsoluteFill style={{ background: COR.papel, overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}><defs>
        {/* dissolve em manchas (limiar sobre ruído) */}
        <filter id="dissolve" colorInterpolationFilters="sRGB" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves={2} seed={4} />
          <feColorMatrix type="matrix" values={`0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  14 0 0 0 ${-10 + 7 * some}`} result="m" /><feComposite in="SourceGraphic" in2="m" operator="in" /></filter>
        {/* franjas da transição radial */}
        <filter id="azul" colorInterpolationFilters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 -.10  0 1 0 0 0  0 0 1 0 .22  0 0 0 1 0" /></filter>
        <filter id="laranja" colorInterpolationFilters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 .24  0 1 0 0 .08  0 0 1 0 -.10  0 0 0 1 0" /></filter>
      </defs></svg>
      <AbsoluteFill style={{ background: "radial-gradient(120% 80% at 50% 45%, rgba(255,255,255,.28), rgba(0,0,0,.035))" }} />
      {c && <AbsoluteFill style={{ filter: [foco > 0.2 ? `blur(${foco}px)` : "", some < 1 ? "url(#dissolve)" : ""].join(" ").trim() || undefined }}>
        {raio < 0.01 ? <CenaV c={c} t={t} n={n} /> :
          Array.from({ length: N }, (_, i) => <AbsoluteFill key={i} style={{ opacity: 1 / (i + 1), transform: `scale(${Math.exp(raio * 3.1 * (i / N))})`, transformOrigin: "42% 50%",
            filter: `blur(${raio * 3}px)${raio > 0.15 && i > N * 0.72 ? " url(#azul)" : raio > 0.15 && i < N * 0.28 ? " url(#laranja)" : ""}` }}><CenaV c={c} t={t} n={n} /></AbsoluteFill>)}
      </AbsoluteFill>}
      <Reticula o={1 - cl(foco / 9)} />
      {roteiro.audio && <Audio src={staticFile(roteiro.audio)} />}
      {roteiro.musica && <Audio src={staticFile(roteiro.musica)} volume={roteiro.musicaVol ?? 0.35} />}
      {(roteiro.sfx ?? []).map((x, i) => <Sequence key={i} from={Math.round(x.at * FPS)} layout="none"><Audio src={staticFile(x.src)} volume={x.vol ?? 0.6} /></Sequence>)}
    </AbsoluteFill>
  );
};
