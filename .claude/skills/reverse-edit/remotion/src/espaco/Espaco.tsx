// Estilo palavra-no-espaco: texto preso à cena em volta da pessoa, câmera virtual e 3 mundos (quadrinho, jornal, investigação).
// Tudo vem do roteiro JSON (ver styles/palavra-no-espaco/STYLE.md). Tempos em segundos ABSOLUTOS do vídeo.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/fonts";

const W = 1080, H = 1920, FPS = 30, LEAD = 2;
const AM = "#FCDC2C", AM_TIT = "#FCCC04", BR = "#FFFFFF";
const ff = (family: string, file: string, weight = "400") => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const espacoFonts = Promise.all([
  ff("InterTight", "InterTight-700.ttf", "700"), ff("Anton", "Anton-400.ttf"), ff("Mao", "ReenieBeanie-400.ttf"),
  ff("Script", "Damion-400.ttf"), ff("Marcador", "PermanentMarker-400.ttf"), ff("Prata", "Prata-400.ttf"), ff("Tinos", "Tinos-400.ttf"),
]);

type Cam = { t: number; x: number; y: number; z: number; r?: number; dur?: number };
export type Pal = { p: string; t: number; am?: boolean; dx?: number };
type TextoBase = { x: number; y: number; tam?: number; rot?: number; sai?: number; desfoca?: number; atras?: boolean };
export type Texto = TextoBase & (
  | { tipo: "pilha" | "linha"; palavras: Pal[]; italico?: boolean }
  | { tipo: "arco"; palavras: Pal[]; raio: number; inicio?: number }              // x,y = centro do círculo; inicio = grau da 1ª letra (180 = esquerda)
  | { tipo: "mao" | "script"; texto: string; t: number; dur?: number; branco?: boolean }
  | { tipo: "selecao"; texto: string; t: number }
  | { tipo: "placa"; linhas: Pal[]; balao?: boolean; interroga?: number }         // x,y = canto superior esquerdo
  | { tipo: "solto"; palavras: (Pal & { tam?: number; dy?: number })[] }          // Anton com sombra seca
  | { tipo: "faixa"; palavras: Pal[]; t: number }
  | { tipo: "caixa"; texto: string; t: number }
  | { tipo: "pilulas"; antes: string; t: number; itens: Pal[] });
type Painel = { x: number; y: number; w: number; h: number; cor?: string; src?: string; de?: number; img?: string; foco?: string };
export type Cena = { de: number; ate: number; entra?: "corte" | "negativo" | "chicote" | "zoom"; cam?: Cam[]; textos?: Texto[] } & (
  | { tipo: "fala"; src: string; ini?: number; recorte?: string; escuro?: number }
  | { tipo: "quadrinho"; paineis: Painel[]; baloes?: { x: number; y: number; w: number; h: number; texto: string; t: number; rot?: number; ponta?: "baixo" | "cima" }[]; nuvens?: number[][] }
  | { tipo: "jornal"; titulo: Pal[]; foto?: string; video?: string; ini?: number; legenda: Pal[]; circulo?: { x: number; w: number; t: number } }
  | { tipo: "investigacao"; numero: number; fotos: { x: number; y: number; w: number; h: number; rot?: number; img?: string; src?: string; ini?: number }[]; notas: { x: number; y: number; w: number; rot?: number; linhas: string[]; t: number }[]; cai?: number }
  | { tipo: "camadas"; fundo: string; camadas: { img: string; prof: number; x: number; y: number; w: number; desfoque?: number }[] });
export type RoteiroEspaco = { dur: number; voz?: string; musica?: string; musicaVol?: number; cenas: Cena[]; sfx?: { t: number; src: string; vol?: number }[] };

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const eo = Easing.bezier(0.16, 1, 0.3, 1);
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return x - Math.floor(x); };
const url = (s: string) => (/^https?:/.test(s) ? s : staticFile(s));
const useT = () => React.useContext(Tempo);
const Tempo = React.createContext(0);                                              // tempo absoluto (s)
const prog = (t: number, at: number, q: number, e = eo) => interpolate((t - at) * FPS + LEAD, [0, q], [0, 1], { ...cl, easing: e });

// ---------- câmera: cada chave é alcançada rápido (~8 quadros) e depois a câmera deriva devagar ----------
const camAt = (ks: Cam[], t: number) => {
  let c = { x: ks[0].x, y: ks[0].y, z: ks[0].z, r: ks[0].r ?? 0 }, ult = ks[0].t;
  for (const k of ks.slice(1)) {
    const p = interpolate(t, [k.t, k.t + (k.dur ?? 0.3)], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
    c = { x: c.x + (k.x - c.x) * p, y: c.y + (k.y - c.y) * p, z: c.z + (k.z - c.z) * p, r: c.r + ((k.r ?? 0) - c.r) * p };
    if (t >= k.t) ult = k.t;
  }
  void ult; return { ...c, z: c.z * (1 + 0.022 * Math.max(0, t - ks[0].t)) };
};
const Mundo: React.FC<{ cam: Cam[]; prende?: boolean; children: React.ReactNode }> = ({ cam, prende, children }) => {
  const t = useT(); const trava = (c: ReturnType<typeof camAt>) => {
    if (!prende) return c; const z = Math.max(1, c.z), mx = W / 2 / z, my = H / 2 / z;     // nunca mostra a borda do vídeo
    return { ...c, z, x: Math.min(W - mx, Math.max(mx, c.x)), y: Math.min(H - my, Math.max(my, c.y)) };
  };
  const a = trava(camAt(cam, t)), b = trava(camAt(cam, t - 1 / FPS));
  const v = Math.hypot(a.x - b.x, a.y - b.y) * a.z + Math.abs(a.z - b.z) * 700;            // px/quadro -> borrão de movimento
  const bl = Math.min(13, Math.max(0, v - 9) * 0.11);
  return <AbsoluteFill style={{ filter: bl > 0.4 ? `blur(${bl}px)` : undefined }}>
    <div style={{ position: "absolute", width: W, height: H, transformOrigin: "0 0", transform: `translate(${W / 2}px,${H / 2}px) scale(${a.z}) rotate(${a.r}deg) translate(${-a.x}px,${-a.y}px)` }}>{children}</div>
  </AbsoluteFill>;
};

// ---------- letra a letra com rastro ----------
const Letras: React.FC<{ s: string; at: number; dir?: number; passo?: number }> = ({ s, at, dir = 0, passo = 0.6 }) => {
  const t = useT(); const d = [[1, 0], [0, 1], [-1, 0], [0, -1]][dir % 4];
  return <>{[...s].map((c, i) => {
    const p = prog(t, at + (i * passo) / FPS, 6), q = 1 - p;
    return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", marginRight: c === " " ? "0.07em" : undefined, opacity: p <= 0 ? 0 : Math.min(1, 0.25 + p), filter: q > 0.04 ? `blur(${q * 7}px)` : undefined,
      transform: q > 0.002 ? `translate(${d[0] * q * 130}px,${d[1] * q * 130}px) scale(${1 + Math.abs(d[0]) * q * 1.6},${1 + Math.abs(d[1]) * q * 1.6})` : undefined }}>{c}</span>;
  })}</>;
};
const brilho = (am?: boolean) => am ? "0 0 16px rgba(252,220,44,.55), 0 0 46px rgba(252,220,44,.38)" : "0 0 16px rgba(255,255,255,.42), 0 0 44px rgba(255,255,255,.28)";
const sans: React.CSSProperties = { fontFamily: "InterTight", fontWeight: 700, letterSpacing: "-0.015em", whiteSpace: "pre", lineHeight: 1 };

const Placa: React.FC<{ b: Extract<Texto, { tipo: "placa" }> }> = ({ b }) => {
  const t = useT(), tam = b.tam ?? 150, t0 = b.linhas[0].t, abre = prog(t, t0 + 0.12, 9);
  const pt = b.linhas.map((_, i) => (i === b.linhas.length - 1 ? tam : tam * 0.62));
  const enf = prog(t, t0 + 0.35, 10);
  return <div style={{ position: "relative", display: "inline-block", padding: `${tam * 0.16}px ${tam * 0.26}px ${tam * 0.14}px ${tam * 0.2}px` }}>
    <div style={{ position: "absolute", inset: 0, transformOrigin: "100% 50%", transform: `scaleX(${abre})`, filter: abre < 0.97 ? `blur(${(1 - abre) * 18}px)` : undefined }}>
      <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
        <g transform="translate(-1.5 4)"><path d="M1 1 L99 0 L97 99 L2 100Z" fill="#0a0a0a" /></g>
        <path d="M0 2 L100 0 L98 97 L1 100Z" fill="#fff" /><path d="M1.4 4 L99 2 L97 94 L2.2 97Z" fill={AM_TIT} />
      </svg>
      {b.balao && <svg width={tam * 0.7} height={tam * 0.62} viewBox="0 0 70 62" style={{ position: "absolute", left: "64%", top: "calc(100% - 7px)", overflow: "visible" }}>
        <path d="M-4 0 L10 64 L66 0Z" fill="#0a0a0a" /><path d="M0 0 L14 58 L62 0Z" fill="#fff" /><path d="M4 -3 L17 48 L56 -3Z" fill={AM_TIT} /></svg>}
      <div style={{ position: "absolute", right: 8, bottom: 14, width: "34%", height: "62%", opacity: 0.5, backgroundImage: "radial-gradient(#b98f00 1.6px, transparent 2px)", backgroundSize: "11px 11px", WebkitMaskImage: "linear-gradient(135deg,transparent 35%,#000)" }} />
    </div>
    {b.linhas.map((l, i) => <div key={i} style={{ position: "relative", fontFamily: "Anton", fontSize: pt[i], lineHeight: 1.12, letterSpacing: "-0.012em", whiteSpace: "pre", color: "#050505", marginTop: i ? (/[ÁÉÍÓÚÂÊÔÃÕ]/.test(l.p) ? pt[i] * 0.05 : -pt[i] * 0.1) : 0 }}><Letras s={l.p} at={l.t} dir={2} /></div>)}
    {b.interroga != null && <div style={{ position: "absolute", left: "calc(100% - 26px)", top: -tam * 0.45, fontFamily: "Anton", fontSize: tam * 1.95, lineHeight: 1.1, color: "#ececec", textShadow: "-4px 4px 0 #0a0a0a,-8px 8px 0 #0a0a0a,-12px 12px 0 #0a0a0a" }}><Letras s="?" at={b.interroga} dir={3} /></div>}
    <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      {[[-9, 40, -3, 52], [-10, 62, -3, 62], [-6, 22, -1, 36]].map((l, i) => <line key={i} x1={l[2]} y1={l[3]} x2={l[2] + (l[0] - l[2]) * enf} y2={l[3] + (l[1] - l[3]) * enf} stroke={i % 2 ? "#fff" : AM_TIT} strokeWidth={7} strokeLinecap="round" vectorEffect="non-scaling-stroke" opacity={enf > 0.02 ? 1 : 0} />)}
    </svg>
  </div>;
};

const TextoV: React.FC<{ b: Texto }> = ({ b }) => {
  const t = useT();
  const sai = b.sai == null ? 0 : interpolate(t, [b.sai - 0.2, b.sai], [0, 1], cl);
  const df = b.desfoca == null ? 0 : interpolate(t, [b.desfoca, b.desfoca + 0.35], [0, 1], cl);
  const caixa: React.CSSProperties = { position: "absolute", left: b.x, top: b.y, transform: `rotate(${b.rot ?? 0}deg)`, transformOrigin: "0 0", opacity: (1 - sai) * (1 - df * 0.5), filter: sai + df > 0.02 ? `blur(${sai * 14 + df * 5}px)` : undefined, whiteSpace: "pre" };
  if (sai >= 1) return null;
  switch (b.tipo) {
    case "pilha": case "linha": { const tam = b.tam ?? 74, lin = b.tipo === "linha";
      return <div style={{ ...caixa, ...sans, fontSize: tam, fontStyle: b.italico ? "italic" : undefined, display: lin ? "flex" : undefined, gap: tam * 0.24 }}>
        {b.palavras.map((w, i) => <div key={i} style={{ marginLeft: (w.dx ?? 0) * tam, height: lin ? undefined : tam * 0.74, color: w.am ? AM : BR, textShadow: brilho(w.am) }}><Letras s={w.p} at={w.t} dir={i} /></div>)}</div>; }
    case "arco": { const tam = b.tam ?? 62; let ang = b.inicio ?? 165; const el: React.ReactNode[] = [];
      const c = document.createElement("canvas").getContext("2d")!; c.font = `700 ${tam}px InterTight`;
      b.palavras.forEach((w, i) => { [...(w.p + " ")].forEach((ch, j) => {
        const lw = c.measureText(ch).width - tam * 0.012, g = (lw / b.raio) * (180 / Math.PI), a = ang - g / 2; ang -= g;
        const p = prog(t, w.t + (j * 0.5) / FPS, 6), q = 1 - p, am = a + q * -26, r = (am * Math.PI) / 180;       // entra correndo pela curva
        el.push(<span key={`${i}-${j}`} style={{ position: "absolute", left: Math.cos(r) * b.raio, top: Math.sin(r) * b.raio, transform: `translate(-50%,-50%) rotate(${am - 90}deg) scaleX(${1 + q * 1.5})`, opacity: p <= 0 ? 0 : 1, filter: q > 0.04 ? `blur(${q * 7}px)` : undefined, color: w.am ? AM : BR, textShadow: brilho(w.am) }}>{ch}</span>); }); });
      return <div style={{ ...caixa, ...sans, fontSize: tam }}>{el}</div>; }
    case "mao": case "script": { const tam = b.tam ?? 130, p = interpolate(t, [b.t - LEAD / FPS, b.t + (b.dur ?? 0.45)], [0, 1], cl), mao = b.tipo === "mao", cor = b.branco ? BR : AM;
      return <div style={{ ...caixa, fontFamily: mao ? "Mao" : "Script", fontSize: tam, lineHeight: 1.1, color: cor, WebkitTextStroke: mao ? `${tam * 0.016}px ${cor}` : undefined, textShadow: brilho(!b.branco), padding: "20px 40px", WebkitMaskImage: `linear-gradient(97deg,#000 ${p * 112 - 12}%,transparent ${p * 112}%)`, visibility: p <= 0 ? "hidden" : undefined }}>{b.texto}</div>; }
    case "selecao": { const tam = b.tam ?? 96, p = prog(t, b.t, 8); if (p <= 0) return null;
      const al: React.CSSProperties = { position: "absolute", width: 15, height: 15, background: "#FFF6A8", boxShadow: "0 0 10px rgba(252,220,44,.7)" };
      return <div style={{ ...caixa, ...sans, fontStyle: "italic", fontSize: tam, color: AM, textShadow: brilho(true), wordSpacing: "0.07em", padding: `${tam * 0.2}px ${tam * 0.32}px`, border: `3px dashed ${AM}`, background: "rgba(252,220,44,.13)", transform: `${caixa.transform} scale(${0.55 + 0.45 * p})`, transformOrigin: "0 100%", opacity: (caixa.opacity as number) * p }}>{b.texto}
        {[0, 50, 100].flatMap((x) => [0, 50, 100].filter((y) => x !== 50 || y !== 50).map((y) => <i key={`${x}${y}`} style={{ ...al, left: `calc(${x}% - 8px)`, top: `calc(${y}% - 8px)` }} />))}</div>; }
    case "placa": return <div style={caixa}><Placa b={b} /></div>;
    case "solto": return <div style={{ ...caixa, fontFamily: "Anton", lineHeight: 1 }}>{b.palavras.map((w, i) => <div key={i} style={{ position: "absolute", left: w.dx ?? 0, top: w.dy ?? 0, fontSize: w.tam ?? b.tam ?? 100, color: w.am ? AM_TIT : BR, textShadow: "-3px 3px 0 #0a0a0a,-6px 6px 0 #0a0a0a" }}><Letras s={w.p} at={w.t} dir={i + 3} /></div>)}</div>;
    case "faixa": { const tam = b.tam ?? 60, p = prog(t, b.t, 8);
      return <div style={{ ...caixa, fontFamily: "Anton", fontSize: tam, fontStyle: "italic", lineHeight: 1.1, display: "flex", gap: tam * 0.35, padding: `${tam * 0.2}px ${tam * 0.45}px`, background: "#080808", border: "4px solid #fff", outline: "5px solid #080808", clipPath: `inset(-10px ${(1 - p) * 100}% -10px -10px)` }}>{b.palavras.map((w, i) => <span key={i} style={{ color: w.am ? AM_TIT : BR }}><Letras s={w.p} at={w.t} dir={i} /></span>)}</div>; }
    case "caixa": { const tam = b.tam ?? 76, p = prog(t, b.t, 10);
      return <div style={{ ...caixa, ...sans, fontSize: tam, color: BR, padding: `${tam * 0.32}px ${tam * 0.45}px`, borderRadius: tam * 0.24, background: "linear-gradient(180deg,#1b1b1b,#050505)", border: "2px solid rgba(255,255,255,.32)", boxShadow: "0 14px 40px rgba(0,0,0,.5)", opacity: (caixa.opacity as number) * p, clipPath: `inset(-60px ${(1 - p) * 100}% -60px -60px)` }}>{b.texto}</div>; }
    case "pilulas": { const tam = b.tam ?? 74, c = document.createElement("canvas").getContext("2d")!; c.font = `700 ${tam}px InterTight`;
      const lg = b.itens.map((i) => c.measureText(i.p).width + tam * 0.7), xs: number[] = []; let x = 130; lg.forEach((l) => { xs.push(x); x += l + tam * 0.7; });
      const cy = 250, seg = (i: number) => { const x0 = i ? xs[i - 1] + lg[i - 1] / 2 : 60, x1 = xs[i] + lg[i] / 2; const s = i % 2 ? -1 : 1;
        return i ? `M${x0} ${cy + s * 40} C${x0 + 30} ${cy + s * 210},${x1 - 30} ${cy + s * 210},${x1} ${cy + s * 40}` : `M150 60 C210 170,-150 250,-90 370 C-40 440,${x1 - 60} 430,${x1} ${cy + 44}`; };
      const pa = interpolate(t, [b.t - 0.06, b.t + 0.25], [0, 1], cl);
      return <div style={caixa}>
        <svg width={10} height={10} style={{ position: "absolute", overflow: "visible", filter: "drop-shadow(0 0 8px rgba(255,255,255,.5))" }}>{b.itens.map((it, i) => { const p = interpolate(t, [it.t - 0.28, it.t + 0.02], [0, 1], cl); return p > 0 && <path key={i} d={seg(i)} fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray="1 2" strokeDashoffset={1 - p} />; })}</svg>
        <div style={{ position: "absolute", left: 0, top: -30, fontFamily: "Mao", fontSize: tam * 1.15, color: BR, WebkitTextStroke: "1px #fff", WebkitMaskImage: `linear-gradient(90deg,#000 ${pa * 110 - 10}%,transparent ${pa * 110}%)` }}>{b.antes}</div>
        {b.itens.map((it, i) => { const p = prog(t, it.t, 9), q = 1 - p; return p > 0 && <div key={i} style={{ position: "absolute", left: xs[i], top: cy, width: lg[i], textAlign: "center", ...sans, fontSize: tam, color: "#F2C200", padding: `${tam * 0.2}px 0 ${tam * 0.26}px`, borderRadius: tam * 0.26, border: "5px solid #F7D22E", background: `color-mix(in srgb,#fff ${p * 100}%,#F2A93B)`, boxShadow: "0 10px 30px rgba(0,0,0,.35)", transform: `translateY(-50%) rotate(${q * 7}deg) scale(${1 + q * 0.25},${0.4 + p * 0.6})`, filter: q > 0.05 ? `blur(${q * 6}px)` : undefined }}>{it.p}</div>; })}</div>; }
  }
};

// ---------- mundos ----------
const Vid: React.FC<{ src: string; de: number; ini?: number; transp?: boolean; style?: React.CSSProperties }> = ({ src, de, ini = 0, transp, style }) =>
  <Sequence from={Math.round(de * FPS)} layout="none"><OffthreadVideo muted transparent={transp} src={url(src)} trimBefore={Math.round(ini * FPS)} style={{ width: "100%", height: "100%", objectFit: "cover", ...style }} /></Sequence>;
const Raios: React.FC<{ x: number; y: number; w: number; h: number; s: number }> = ({ x, y, w, h, s }) => {
  const f = Math.floor(useCurrentFrame() / 2);
  return <g>{Array.from({ length: 13 }, (_, i) => { const a = rnd(i + f * 13, s) * Math.PI * 2, cx = x + w / 2, cy = y + h / 2, r0 = Math.hypot(w, h) * (0.5 + rnd(i, f + s) * 0.08), r1 = r0 + 130 + rnd(i + 7, f) * 260, l = 0.006 + rnd(i, f) * 0.008;
    return <path key={i} d={`M${cx + Math.cos(a) * r0} ${cy + Math.sin(a) * r0} L${cx + Math.cos(a - l) * r1} ${cy + Math.sin(a - l) * r1} L${cx + Math.cos(a + l) * r1} ${cy + Math.sin(a + l) * r1}Z`} fill="#fff" opacity={0.8} />; })}</g>;
};
const abaulado = (p: Painel, k = 0) => { const { x, y, w, h } = p, a = x - k, b = y - k, c = x + w + k, d = y + h + k, u = w * 0.035, v = h * 0.022;   // moldura estufada (lente)
  return `M${a} ${b} Q${(a + c) / 2} ${b - u} ${c} ${b} Q${c + v} ${(b + d) / 2} ${c} ${d} Q${(a + c) / 2} ${d + u} ${a} ${d} Q${a - v} ${(b + d) / 2} ${a} ${b}Z`; };
const Quadrinho: React.FC<{ c: Extract<Cena, { tipo: "quadrinho" }> }> = ({ c }) => { const t = useT();
  return <>
    <div style={{ position: "absolute", left: -3000, top: -3000, width: 8000, height: 8000, background: "#0c0c0c" }} />
    <svg width={W} height={H} style={{ position: "absolute", overflow: "visible" }}>
      <defs>{c.paineis.map((p, i) => <clipPath key={i} id={`pn${c.de}-${i}`}><path d={abaulado(p)} /></clipPath>)}<radialGradient id="som"><stop offset=".45" stopOpacity="0" /><stop offset="1" stopOpacity=".42" /></radialGradient></defs>
      {c.paineis.map((p, i) => <path key={i} d={abaulado(p, 9)} fill={p.cor ?? "#111"} stroke="#fff" strokeWidth={13} />)}
      {c.paineis.filter((p) => p.src || p.img).map((p, i) => <Raios key={i} x={p.x} y={p.y} w={p.w} h={p.h} s={i + 1} />)}
    </svg>
    {c.paineis.map((p, i) => (p.src || p.img) && <div key={i} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, overflow: "visible" }}>
      <div style={{ position: "absolute", left: p.x - 40, top: p.y - 40, width: p.w + 80, height: p.h + 80, clipPath: `path("${abaulado({ ...p, x: 40, y: 40 })}")`, filter: "saturate(.8) contrast(1.12) brightness(.82)" }}>
        {p.src ? <Vid src={p.src} de={c.de} ini={p.de} style={{ objectPosition: p.foco }} /> : <Img src={url(p.img!)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: p.foco }} />}</div></div>)}
    <svg width={W} height={H} style={{ position: "absolute", overflow: "visible" }}>
      {c.paineis.map((p, i) => <g key={i}><path d={abaulado(p, 1)} fill="none" stroke="#0c0c0c" strokeWidth={8} /><path d={abaulado(p, 9)} fill="none" stroke="#fff" strokeWidth={10} /></g>)}
      {(c.nuvens ?? []).map(([x, y, s], i) => <g key={i} transform={`translate(${x} ${y}) scale(${s})`}><path d="M10 120 C-40 110 -20 50 25 62 C20 10 95 -10 115 35 C140 5 200 20 190 68 C240 60 250 118 205 122Z" fill="#f1f1f1" stroke="#0c0c0c" strokeWidth={9} /></g>)}
      {(c.baloes ?? []).map((b, i) => { const p = prog(t, b.t, 7); const s = b.ponta === "cima" ? -1 : 1; return p > 0 && <g key={i} transform={`translate(${b.x} ${b.y}) rotate(${b.rot ?? -14}) scale(${p})`}>
        <path d={`M${b.w * 0.05} ${s * b.h * 0.36} L${b.w * 0.2} ${s * b.h * 0.85} L${b.w * 0.26} ${s * b.h * 0.3}Z`} fill="#f4f4f4" stroke="#0c0c0c" strokeWidth={9} />
        <ellipse rx={b.w / 2} ry={b.h / 2} fill="#f4f4f4" stroke="#0c0c0c" strokeWidth={9} /><path d={`M${b.w * 0.07} ${s * b.h * 0.34} L${b.w * 0.2} ${s * b.h * 0.72} L${b.w * 0.24} ${s * b.h * 0.28}Z`} fill="#f4f4f4" />
        {b.texto.split("\n").map((l, j, a) => <text key={j} textAnchor="middle" y={(j - (a.length - 1) / 2) * b.h * 0.3 + b.h * 0.1} fontFamily="Marcador" fontSize={b.h * (a.length > 1 ? 0.28 : 0.4)}>{l}</text>)}</g>; })}
    </svg></>;
};
const LOREM = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in voluptate velit esse cillum. ";
const Jornal: React.FC<{ c: Extract<Cena, { tipo: "jornal" }> }> = ({ c }) => { const t = useT();
  const col = (l: number, top: number, w: number, h: number, k = 0): React.CSSProperties => ({ position: "absolute", left: l, top, width: w, height: h, overflow: "hidden", fontFamily: "Tinos", fontSize: 25, lineHeight: 1.24, textAlign: "justify", color: "#333", textIndent: k });
  const mid = React.useId().replace(/:/g, ""), pc = c.circulo ? interpolate(t, [c.circulo.t, c.circulo.t + 0.3], [0, 1], cl) : 0;
  return <div style={{ position: "absolute", left: -400, top: -500, width: 1900, height: 3100, background: "#dedede", filter: "grayscale(0)" }}><div style={{ position: "absolute", left: 400, top: 500, width: W, height: H }}>
    <div style={col(90, -260, 900, 330)}>{LOREM.repeat(4)}</div><div style={{ position: "absolute", left: 90, top: 118, width: 900, height: 5, background: "#222" }} />
    <div style={{ position: "absolute", left: 90, top: 150, width: 940, fontFamily: "Prata", fontSize: 92, lineHeight: 1.16, letterSpacing: "-0.03em", color: "#141414" }}>{c.titulo.map((w, i) => <span key={i} style={{ opacity: prog(t, w.t, 6) }}>{w.p.toUpperCase()} </span>)}</div>
    <div style={{ position: "absolute", left: 90, top: 500, width: 720, height: 640, background: "#111", overflow: "hidden", filter: "grayscale(1) contrast(1.25) brightness(.85)" }}>{c.video ? <Vid src={c.video} de={c.de} ini={c.ini} /> : c.foto && <Img src={url(c.foto)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}<AbsoluteFill style={{ background: "linear-gradient(transparent 55%,rgba(0,0,0,.92) 84%)" }} /></div>
    <div style={{ position: "absolute", left: 122, top: 1046, display: "flex", gap: 17, ...sans, fontSize: 64, color: BR }}>{c.legenda.map((w, i) => <span key={i} style={{ opacity: prog(t, w.t, 7), filter: `blur(${(1 - prog(t, w.t, 7)) * 6}px)` }}>{w.p}</span>)}</div>
    {c.circulo && pc > 0 && <svg style={{ position: "absolute", left: c.circulo.x, top: 1000, overflow: "visible" }} width={c.circulo.w} height={160} viewBox="0 0 400 160" preserveAspectRatio="none">
      <mask id={mid}><path d="M392 30 C300 -30 20 -5 8 80 C0 160 300 175 390 100 C430 60 340 10 220 14" fill="none" stroke="#fff" strokeWidth={40} pathLength={1} strokeDasharray="1 2" strokeDashoffset={1 - pc} /></mask>
      <g mask={`url(#${mid})`} fill="none" stroke="#E3121B" strokeLinecap="round"><path d="M392 30 C300 -30 20 -5 8 80 C0 160 300 175 390 100" strokeWidth={13} /><path d="M388 38 C290 -18 34 2 16 82 C12 146 300 164 386 98 C420 62 340 18 230 20" strokeWidth={6} /></g></svg>}
    <div style={col(840, 500, 190, 640)}>{LOREM.repeat(5)}</div><div style={col(90, 1190, 430, 900)}>{LOREM.repeat(6)}</div><div style={col(570, 1190, 460, 900, 40)}>{LOREM.repeat(6)}</div><div style={{ position: "absolute", left: 544, top: 1190, width: 2, height: 900, background: "#999" }} />
  </div></div>;
};
const NUM: Record<number, number[][]> = { 1: [[70, 40], [130, 0], [130, 300]], 2: [[0, 20], [180, 0], [190, 120], [10, 290], [200, 300]], 3: [[0, 0], [185, 0], [205, 40], [85, 135], [205, 175], [195, 300], [0, 300]], 4: [[150, 300], [150, 0], [0, 200], [200, 200]], 5: [[200, 0], [10, 0], [0, 130], [190, 140], [185, 290], [0, 300]] };
const Investigacao: React.FC<{ c: Extract<Cena, { tipo: "investigacao" }> }> = ({ c }) => { const t = useT();
  const cai = (i: number): React.CSSProperties => { if (c.cai == null) return {}; const d = Math.max(0, t - c.cai - i * 0.03); return { translate: `${(rnd(i, 3) - 0.5) * 300 * d}px ${d * d * 5200}px`, rotate: `${(rnd(i, 5) - 0.5) * 120 * d}deg`, filter: d > 0.05 ? `blur(${Math.min(9, d * 22)}px)` : undefined }; };
  const n = NUM[c.numero], ox = 440, oy = 800, bal = Math.sin(t * 2.2) * 3.5;
  const Pino = ({ x, y }: { x: number; y: number }) => <g transform={`translate(${x} ${y})`}><ellipse cx={8} cy={12} rx={17} ry={13} fill="rgba(0,0,0,.35)" /><circle r={16} fill="#D61B1B" /><circle cx={-5} cy={-6} r={5} fill="#ff8d80" /></g>;
  return <>
    <svg style={{ position: "absolute", left: -900, top: -900 }} width={2900} height={3800}><filter id="cortica"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves={3} seed={4} /><feColorMatrix values="0 0 0 0 .30  0 0 0 0 .18  0 0 0 0 .07  2.6 0 0 0 -1.05" /></filter><rect width="100%" height="100%" fill="#A98455" /><rect width="100%" height="100%" filter="url(#cortica)" /></svg>
    <svg width={W} height={H} style={{ position: "absolute", overflow: "visible" }}><g stroke="#2B3690" strokeWidth={6}><path d={`M-900 560 L${ox} ${oy}`} /><path d={`M${ox + n[1][0]} ${oy + n[1][1]} L2000 420`} /><path d={`M-900 1420 L${ox} ${oy + 300}`} /><path d={`M${ox + 200} ${oy + 300} L2000 1330`} /></g></svg>
    {c.fotos.map((f, i) => <div key={i} style={{ position: "absolute", left: f.x, top: f.y, width: f.w, height: f.h, transform: `rotate(${f.rot ?? 0}deg)` }}><div style={{ width: "100%", height: "100%", boxSizing: "border-box", border: "11px solid #efeae0", background: "#111", boxShadow: "-14px 22px 26px rgba(30,14,0,.5)", ...cai(i) }}>
      <div style={{ width: "100%", height: "100%", overflow: "hidden", filter: "sepia(.55) brightness(.62) contrast(1.15)" }}>{f.src ? <Vid src={f.src} de={c.de} ini={f.ini} /> : f.img && <Img src={url(f.img)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}</div><svg style={{ position: "absolute", left: "50%", top: -8, overflow: "visible" }} width={1} height={1}><Pino x={0} y={0} /></svg></div></div>)}
    {c.notas.map((o, i) => { const h = o.linhas.length * 62 + 56, p = prog(t, o.t - 0.12, 8); return <div key={i} style={{ position: "absolute", left: o.x, top: o.y, width: o.w, height: h, transform: `rotate(${o.rot ?? -1}deg)`, opacity: 0.55 + p * 0.45 }}><div style={{ width: "100%", height: "100%", filter: "drop-shadow(-10px 14px 12px rgba(30,14,0,.5))", ...cai(i + 9) }}>
      <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute" }}><path d={`M0 6 L100 0 L99 90 ${Array.from({ length: 22 }, (_, k) => `L${98 - k * 4.4} ${90 + rnd(k, i + 2) * 10}`).join(" ")} L0 94Z`} fill="#D9B98C" /></svg>
      <div style={{ position: "absolute", left: "38%", top: -20, width: 92, height: 38, background: "rgba(214,186,134,.82)", transform: "rotate(-3deg)" }} />
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", fontFamily: "Mao", fontSize: 74, lineHeight: "60px", color: "#17110b", WebkitTextStroke: "1.6px #17110b", whiteSpace: "pre" }}>{o.linhas.map((l, k) => <div key={k}>{l}</div>)}</div></div></div>; })}
    <svg width={W} height={H} style={{ position: "absolute", overflow: "visible" }}><g transform={`translate(${ox} ${oy})`}><polyline points={n.map(([x, y]) => `${x + 10},${y + 16}`).join(" ")} fill="none" stroke="rgba(30,14,0,.4)" strokeWidth={13} /><polyline points={n.map((q) => q.join()).join(" ")} fill="none" stroke="#E8DCC6" strokeWidth={13} />{n.map(([x, y], i) => <Pino key={i} x={x} y={y} />)}</g>
      <g transform={`translate(700 -480) rotate(${bal})`}><path d="M0 -900 V330" stroke="#15100a" strokeWidth={9} /><rect x={-24} y={320} width={48} height={74} rx={9} fill="#15100a" /><path d="M-24 390 C-30 440 -62 455 -62 510 A62 62 0 0 0 62 510 C62 455 30 440 24 390Z" fill="#FFF3B4" style={{ filter: "drop-shadow(0 0 46px #FFD766)" }} /></g></svg></>;
};
const Vinheta: React.FC<{ f?: number }> = ({ f = 0.55 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 68% at 50% 46%,transparent 45%,rgba(0,0,0,${f}))` }} />;

const CenaV: React.FC<{ c: Cena }> = ({ c }) => {
  const t = useT(), fr = Math.round((t - c.de) * FPS), tx = c.textos ?? [], cam = c.cam ?? [{ t: c.de, x: W / 2, y: H / 2, z: 1 }];
  const q = (n: number) => 1 - interpolate(fr, [0, n], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
  let st: React.CSSProperties = {};
  if (c.entra === "negativo") st = fr < 2 ? { filter: `invert(1) blur(${16 - fr * 6}px) saturate(1.3)`, transform: `scale(${1.25 - fr * 0.06})` } : { filter: q(8) > 0.05 ? `blur(${q(8) * 9}px)` : undefined, transform: `scale(${1 + q(8) * 0.12})` };
  if (c.entra === "chicote") st = { filter: q(7) > 0.03 ? `blur(${q(7) * 20}px)` : undefined, transform: `scale(${1 + q(7) * 0.35}) translateX(${q(7) * 130}px)` };
  if (c.entra === "zoom") st = { filter: q(8) > 0.03 ? `blur(${q(8) * 16}px)` : undefined, transform: `scale(${1 + q(8) * 0.7})` };
  const T = (a: boolean) => tx.filter((b) => !!b.atras === a).map((b, i) => <TextoV key={i} b={b} />);
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}><AbsoluteFill style={st}>
    {c.tipo === "fala" && <Mundo cam={cam} prende><AbsoluteFill><Vid src={c.src} de={c.de} ini={c.ini} /></AbsoluteFill><Vinheta f={c.escuro ?? 0.38} />{T(true)}{c.recorte && <AbsoluteFill><Vid src={c.recorte} de={c.de} ini={c.ini} transp /></AbsoluteFill>}{T(false)}</Mundo>}
    {c.tipo === "quadrinho" && <><Mundo cam={cam}><Quadrinho c={c} />{T(false)}</Mundo><AbsoluteFill style={{ opacity: 0.2, mixBlendMode: "multiply", backgroundImage: "radial-gradient(#000 1.1px,transparent 1.5px)", backgroundSize: "6px 6px" }} /><Vinheta /></>}
    {c.tipo === "jornal" && <><Mundo cam={cam}><Jornal c={c} />{T(false)}</Mundo><AbsoluteFill style={{ filter: "blur(7px)", WebkitMaskImage: "linear-gradient(#000 0,transparent 15%,transparent 66%,#000 94%)" }}><Mundo cam={cam}><Jornal c={c} /></Mundo></AbsoluteFill><AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 60% at 62% 42%,transparent 40%,rgba(0,0,0,.62))" }} /></>}
    {c.tipo === "investigacao" && <><Mundo cam={cam}><Investigacao c={c} />{T(false)}</Mundo><AbsoluteFill style={{ mixBlendMode: "multiply", background: "radial-gradient(circle at 66% 22%,#fff6df 0,#dcb682 38%,#6b4a2c 82%,#33200f)" }} /></>}
    {c.tipo === "camadas" && (() => { const k = camAt(cam, t); return <><AbsoluteFill><Img src={url(c.fundo)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.12 + (k.z - 1) * 0.25}) translate(${(W / 2 - k.x) * 0.15}px,${(H / 2 - k.y) * 0.15}px)` }} /></AbsoluteFill>{T(true)}
      {c.camadas.map((m, i) => <Img key={i} src={url(m.img)} style={{ position: "absolute", left: m.x, top: m.y, width: m.w, transformOrigin: `${W / 2 - m.x}px ${H / 2 - m.y}px`, transform: `scale(${1 + (k.z - 1) * m.prof}) translate(${(W / 2 - k.x) * m.prof}px,${(H / 2 - k.y) * m.prof}px)`, filter: m.desfoque ? `blur(${m.desfoque}px)` : undefined }} />)}{T(false)}<Vinheta f={0.4} /></>; })()}
  </AbsoluteFill></AbsoluteFill>;
};

export const Espaco: React.FC<{ roteiro: RoteiroEspaco }> = ({ roteiro: r }) => {
  const f = useCurrentFrame(), t = f / FPS;
  return <Tempo.Provider value={t}><AbsoluteFill style={{ background: "#000" }}>
    {r.cenas.map((c, i) => f >= Math.round(c.de * FPS) && f < Math.round(c.ate * FPS) && <CenaV key={i} c={c} />)}
    {r.voz && <Audio src={url(r.voz)} />}{r.musica && <Audio src={url(r.musica)} volume={r.musicaVol ?? 0.3} />}
    {(r.sfx ?? []).map((s, i) => <Sequence key={i} from={Math.max(0, Math.round(s.t * FPS))} layout="none"><Audio src={url(s.src)} volume={s.vol ?? 0.6} /></Sequence>)}
  </AbsoluteFill></Tempo.Provider>;
};
