import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig, random } from "remotion";
import { loadFont } from "@remotion/fonts";
import { Cena, COR, Desenho, EmPe, estrelaPath, Expr, florPath, Folha, Pessoa, Risco } from "./Desenho";
import { Cena2, Futebol } from "./Futebol";
import { CamadaMural, Fundo, Mural, Tom } from "./Mural";
// ============================================================
// Estilo "rabisco-papel" — medido na referência (styles/rabisco-papel/STYLE.md)
// Fala de câmera + legenda amarela, intercalada com colagem desenhada em papel creme.
// Guiado por roteiro JSON. Canvas 1080x1920. Posições x,y = CENTRO do elemento.
// ============================================================
const F = (family: string, file: string, weight: string) => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const rabiscoFonts = Promise.all([F("Nimbus Sans", "NimbusSans-Regular.otf", "400"), F("Poppins", "Poppins-800.ttf", "800"), F("Archivo Black", "ArchivoBlack-400.ttf", "400"), F("Rabisco Mao", "Kalam-400.ttf", "400"), F("Grandstander", "Grandstander-900.ttf", "900"), F("Patrick Hand", "PatrickHand-400.ttf", "400"), F("Simonetta", "Simonetta-900.ttf", "900")]);
type Cor = keyof typeof COR;
type Base = { at: number; x: number; y: number; rot?: number; ate?: number };
export type Camada = Base & (
  | { tipo: "palavra"; w: string; size: number; marca?: Cor; forma?: "bloco" | "fita" | "pilula"; ponta?: "dir" | "esq"; largura?: number }
  | { tipo: "linha"; palavras: { w: string; at: number; size: number; marca?: Cor; forma?: "bloco" | "fita" | "pilula"; ponta?: "dir" | "esq"; rot?: number; dy?: number }[]; max?: number } // frase centrada em x: mede e distribui sozinha, nunca encavala
  | { tipo: "forma"; forma: "flor" | "estrela" | "elipse"; cor: Cor; w: number; h?: number }
  | { tipo: "quadro"; desenho?: Desenho; src?: string; w: number; fundo?: Cor; expr?: Expr; raios?: number; pessoa?: Pessoa }
  | { tipo: "seta"; w: number }                                   // seta grossa; rot 0 = direita, 90 = baixo
  | { tipo: "risco"; para: [number, number]; curva?: number }      // seta fina desenhada de (x,y) até `para`
  | { tipo: "folha"; w: number; titulo: string; riscos?: Risco[]; cai?: boolean }
  | { tipo: "boneco"; h: number; aponta?: number; expr?: Expr }
  | { tipo: "futebol"; cena: Cena2; w: number; elenco?: Pessoa[] }   // cenas de futebol 600x600 (Futebol.tsx)
  | { tipo: "img"; src: string; w: number }
);
type Take = { src: string; in: number; zoom?: number; x?: number; y?: number };  // zoom 1 = cobre; x,y = foco 0..1
export type Plano = { de: number; ate: number; empurra?: boolean } & (   // empurra: entra da direita levando a cena anterior
  | { tipo: "mural"; fundo?: Fundo; cor?: Tom; cortina?: boolean; take?: Take; congela?: string; treme?: number; camadas: (Camada | CamadaMural)[] }
  | { tipo: "fala"; take: Take } | { tipo: "dividida"; cima: Take; baixo: Take; corte: number }
  | { tipo: "papel"; camadas: Camada[] }
  | { tipo: "final"; logo?: string; linha1: string; linha2: string; arroba: string; img?: string }
  | { tipo: "fim"; logo: string; frase?: string; elenco?: Pessoa[]; fundo?: string }); // cartela de encerramento: logo clara + turma desenhada
export type Roteiro = { fps?: number; dur: number; pessoa?: Pessoa; audio?: string; musica?: string; musicaVol?: number; planos: Plano[];
  legendas: { de: number; ate: number; w: string; cor?: string }[]; marca?: string; glitch?: number[]; sfx?: { src: string; at: number; vol?: number }[] };

export const PASSO = 0.08;                                  // tudo no papel anda a 12,5 q/s (cada pose segura 2 quadros a 25)
const POP = [0.6, 1.0, 1.08, 1.04];                          // medido em "changing"/"angles"
const passo = (t: number, at: number) => Math.floor((t - at) / PASSO + 1e-4);
const pop = (k: number) => (k < 0 ? 0 : POP[k] ?? 1);
const abre = (k: number) => (k < 0 ? 0 : [0.1, 0.72, 1][k] ?? 1);

// largura real do texto (o canvas usa a mesma fonte já carregada)
let ctx: CanvasRenderingContext2D | null = null;
const larg = (w: string, size: number) => { ctx = ctx ?? document.createElement("canvas").getContext("2d")!; ctx.font = `${size}px "Nimbus Sans"`; return ctx.measureText(w).width; };

const Marca: React.FC<{ w: number; h: number; cor: string; forma: string; ponta: string; k: number }> = ({ w, h, cor, forma, ponta, k }) => {
  const a = h * 0.17, n = h * 0.24;
  const d = forma === "pilula" ? `M${h / 2},0 L${w - h / 2},0 A${h / 2},${h / 2} 0 0 1 ${w - h / 2},${h} L${h / 2},${h} A${h / 2},${h / 2} 0 0 1 ${h / 2},0 Z`
    : forma === "fita" ? (ponta === "dir" ? `M0,4 L${w},0 L${w - n},${h * 0.26} L${w},${h * 0.5} L${w - n},${h * 0.74} L${w},${h} L4,${h - 2} Z` : `M0,0 L${w},4 L${w - 4},${h} L0,${h} L${n},${h * 0.74} L0,${h * 0.5} L${n},${h * 0.26} Z`)
    : `M${a},3 Q${w * 0.5},-3 ${w - a},2 Q${w},3 ${w - 1},${a} L${w - 3},${h - a} Q${w - 3},${h} ${w - a * 1.4},${h - 1} Q${w * 0.5},${h + 3} ${a},${h - 2} Q1,${h - 2} 1,${h - a} L3,${a} Q2,3 ${a},3 Z`;
  return <svg width={w} height={h} style={{ position: "absolute", left: -w / 2, top: -h / 2, overflow: "visible", clipPath: k < 1 ? `inset(-20px ${100 - 100 * k}% -20px -20px)` : undefined }}><path d={d} fill={cor} /></svg>;
};

const Item: React.FC<{ c: Camada; t: number; pessoa: Pessoa; id: string }> = ({ c, t, pessoa, id }) => {
  const k = passo(t, c.at); if (k < 0 || (c.ate != null && t >= c.ate)) return null;
  const em = (s: number, f: React.ReactNode, r = c.rot ?? 0) => <div style={{ position: "absolute", left: c.x, top: c.y, transform: `rotate(${r}deg) scale(${s})` }}>{f}</div>;
  if (c.tipo === "palavra") {
    const w = larg(c.w, c.size), mw = c.largura ?? w + c.size * 0.46, mh = c.size * (c.forma === "fita" ? 1.12 : 1.05), kt = c.marca ? k - 1 : k; // o marca-texto abre um passo antes da palavra
    return <>{c.marca && em(1, <Marca w={mw} h={mh} cor={COR[c.marca]} forma={c.forma ?? "bloco"} ponta={c.ponta ?? "dir"} k={abre(k)} />)}
      {kt >= 0 && em(pop(kt), <div style={{ position: "absolute", transform: "translate(-50%,-50%)", whiteSpace: "pre", fontFamily: "Nimbus Sans", fontSize: c.size, lineHeight: 1, color: COR.tinta, WebkitTextStroke: `${c.size * 0.03}px ${COR.tinta}` }}>{c.w}</div>)}</>;
  }
  if (c.tipo === "forma") { const h = c.h ?? c.w;
    return em(pop(k), <svg width={c.w} height={h} viewBox="-50 -50 100 100" preserveAspectRatio="none" style={{ position: "absolute", left: -c.w / 2, top: -h / 2, overflow: "visible" }}>
      {c.forma === "elipse" ? <ellipse rx={50} ry={50} fill={COR[c.cor]} /> : <path d={c.forma === "flor" ? florPath(50, 13) : estrelaPath(50)} fill={COR[c.cor]} />}</svg>, (c.rot ?? 0) + (c.forma === "elipse" ? 0 : Math.floor(k / 5) % 2 ? 2.5 : 0)); }
  if (c.tipo === "quadro") { const h = c.w * 250 / 360, r = c.raios != null ? passo(t, c.raios) : -1;
    return em(pop(k), <svg width={c.w} height={h} viewBox="0 0 360 250" style={{ position: "absolute", left: -c.w / 2, top: -h / 2, overflow: "visible" }}>
      {r >= 0 && [[-14, 40, -160], [-14, 118, 180], [-14, 196, 160], [374, 40, -24], [374, 118, 4], [374, 196, 24]].map(([x, y, a], i) => <g key={i} transform={`translate(${x},${y}) rotate(${a})`}><path d={`M${r < 2 ? 0 : 6},0 L${Math.min(58, 24 + r * 16)},0`} stroke={COR.amarelo} strokeWidth={5} strokeLinecap="round" /><circle cx={Math.min(82, 40 + r * 16)} r={3.4} fill={COR.amarelo} /></g>)}
      <defs><clipPath id={id}><path d="M14,3 Q180,-3 344,4 Q357,4 357,16 Q362,120 355,236 Q354,248 342,248 Q180,253 15,246 Q3,246 3,234 Q-2,120 4,15 Q4,3 14,3 Z" /></clipPath></defs>
      <g clipPath={`url(#${id})`}>{c.src ? <image href={staticFile(c.src)} width={360} height={250} preserveAspectRatio="xMidYMid slice" /> : <Cena d={c.desenho ?? "notebook"} pessoa={{ ...pessoa, ...c.pessoa }} p={k} e={r >= 0 ? { boca: "o", olhos: "arregalados", olhar: [0, 0] } : c.expr} fundo={c.fundo && COR[c.fundo]} />}</g></svg>); }
  if (c.tipo === "seta") return em(pop(k), <svg width={c.w} height={c.w * 0.72} viewBox="0 0 100 72" style={{ position: "absolute", left: -c.w / 2, top: -c.w * 0.36, overflow: "visible" }}><path d="M2,24 L52,22 L50,2 Q76,16 98,36 Q76,56 51,70 L52,50 L3,50 Z" fill={COR.tinta} /></svg>);
  if (c.tipo === "risco") { const [X, Y] = [c.para[0] - c.x, c.para[1] - c.y], n = Math.hypot(X, Y), b = c.curva ?? 0.35, mx = X / 2 - Y * b, my = Y / 2 + X * b, q = [0.3, 0.7, 1][Math.min(2, k)], an = Math.atan2(Y - my, X - mx) * 57.3;
    return <svg style={{ position: "absolute", left: c.x, top: c.y, overflow: "visible" }} width={1} height={1}><path d={`M0,0 Q${mx},${my} ${X},${Y}`} pathLength={1} strokeDasharray={`${q} 2`} fill="none" stroke={COR.tinta} strokeWidth={6} strokeLinecap="round" />
      {q === 1 && <path transform={`translate(${X},${Y}) rotate(${an})`} d={`M${-Math.min(24, n * 0.2)},-16 L0,0 L${-Math.min(24, n * 0.2)},16`} fill="none" stroke={COR.tinta} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />}</svg>; }
  if (c.tipo === "folha") { const q = c.cai === false ? 0 : [-760, -640, -330, -60, 40, 62, 24][k] ?? 0, h = c.w * 520 / 350;
    return <div style={{ position: "absolute", left: c.x, top: c.y + q, transform: `rotate(${(c.rot ?? 0) - q * 0.008}deg)` }}><svg width={c.w} height={h} viewBox="0 0 350 520" style={{ position: "absolute", left: -c.w / 2, top: -h / 2, overflow: "visible" }}><Folha titulo={c.titulo} riscos={c.riscos ?? []} t={t} /></svg></div>; }
  if (c.tipo === "boneco") { const a = c.aponta == null ? 0 : [0, 0.45, 1.08][Math.max(-1, passo(t, c.aponta)) + 0] ?? (passo(t, c.aponta) < 0 ? 0 : 1 + [0, 0.05, 0, -0.05][Math.floor(k / 3) % 4]), w = c.h * 300 / 470;
    return <div style={{ position: "absolute", left: c.x, top: c.y }}><svg width={w} height={c.h} viewBox="0 0 300 470" style={{ position: "absolute", left: -w / 2, top: -c.h / 2, overflow: "visible" }}><EmPe pessoa={pessoa} p={k} braco={a} e={{ olhar: [-4, -3], ...(a ? {} : { boca: "seria" as const }), ...c.expr }} /></svg></div>; }
  if (c.tipo === "futebol") return em(pop(k), <svg width={c.w} height={c.w} viewBox="0 0 600 600" style={{ position: "absolute", left: -c.w / 2, top: -c.w / 2, overflow: "visible" }}><Futebol d={c.cena} elenco={c.elenco ?? [pessoa]} p={k} id={id} /></svg>);
  if (c.tipo !== "img") return null; // "linha" já virou "palavra" em expande()
  return em(pop(k), <Img src={staticFile(c.src)} style={{ position: "absolute", width: c.w, transform: "translate(-50%,-50%)" }} />);
};

// "linha" vira várias "palavra" com posição calculada (encolhe se passar de `max`)
const expande = (cs: Camada[]): Camada[] => cs.flatMap((c): Camada[] => {
  if (c.tipo !== "linha") return [c];
  const caixa = (p: { w: string; size: number; marca?: Cor }) => larg(p.w, p.size) + (p.marca ? p.size * 0.46 : 0), vao = (i: number) => (i ? Math.min(c.palavras[i - 1].size, c.palavras[i].size) * (c.palavras[i].marca || c.palavras[i - 1].marca ? 0.16 : 0.3) : 0);
  const total = c.palavras.reduce((a, p, i) => a + caixa(p) + vao(i), 0), z = Math.min(1, (c.max ?? 940) / total); let x = c.x - (total * z) / 2;
  return c.palavras.map((p, i) => { const w = caixa(p) * z; x += vao(i) * z; const cx = x + w / 2; x += w; return { tipo: "palavra", ...p, size: p.size * z, x: cx, y: c.y + (p.dy ?? 0), ate: c.ate } as Camada; });
});

// traço tremido + grão só na tinta (o papel fica limpo). A semente troca a cada 2 passos: "linha viva"
const Papel: React.FC<{ camadas: Camada[]; t: number; pessoa: Pessoa; n: number }> = ({ camadas, t, pessoa, n }) => {
  const s = Math.floor(t / PASSO / 2) % 3;
  return (
    <AbsoluteFill style={{ background: COR.papel }}>
      <svg width={0} height={0} style={{ position: "absolute" }}><filter id="mao" x="0" y="0" width="1" height="1" colorInterpolationFilters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={3} seed={3 + s} result="n" /><feDisplacementMap in="SourceGraphic" in2="n" scale={7} xChannelSelector="R" yChannelSelector="G" result="d" />
        <feTurbulence type="fractalNoise" baseFrequency="0.42" numOctaves={2} seed={11 + s} /><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 .9  2.2 0 0 0 -1.08" result="g" /><feColorMatrix in="d" type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 .45 .35 .28 0 -.04" result="l" /><feComposite in="l" in2="d" operator="in" result="ld" /><feComposite in="g" in2="ld" operator="in" result="gg" />
        <feMerge><feMergeNode in="d" /><feMergeNode in="gg" /></feMerge></filter></svg>
      <AbsoluteFill style={{ filter: "url(#mao)" }}>{expande(camadas).map((c, i) => <Item key={i} c={c} t={t} pessoa={pessoa} id={`q${n}-${i}`} />)}</AbsoluteFill>
    </AbsoluteFill>);
};

const Video: React.FC<{ k: Take; h: number }> = ({ k, h }) => { const { fps } = useVideoConfig(), z = k.zoom ?? 1;
  return <div style={{ position: "relative", width: 1080, height: h, overflow: "hidden", background: "#000" }}><OffthreadVideo muted src={staticFile(k.src)} startFrom={Math.round(k.in * fps)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(k.x ?? 0.5) * 100}% ${(k.y ?? 0.5) * 100}%`, transform: `scale(${z})`, transformOrigin: `${(k.x ?? 0.5) * 100}% ${(k.y ?? 0.4) * 100}%` }} /></div>; };

// legenda: Poppins 800 amarela, contorno preto e extrusão para baixo-esquerda; troca seca, 1 a 3 palavras
export const Legenda: React.FC<{ w: string; y: number; cor?: string }> = ({ w, y, cor = "#F9DE74" }) => {
  const st: React.CSSProperties = { position: "absolute", left: 0, right: 0, top: y - 60, height: 120, lineHeight: "120px", textAlign: "center", fontFamily: "Poppins", fontWeight: 800, fontSize: 80, letterSpacing: "0.005em", whiteSpace: "pre" };
  const T = w.toLocaleUpperCase("pt-BR"), E = 14;
  return <>{Array.from({ length: E }, (_, i) => <div key={i} style={{ ...st, color: "#000", WebkitTextStroke: "8px #000", transform: `translate(${-(E - i)}px,${(E - i) * 0.62}px)` }}>{T}</div>)}
    <div style={{ ...st, color: "#000", WebkitTextStroke: "9px #000" }}>{T}</div><div style={{ ...st, color: cor }}>{T}</div></>;
};

const Glitch: React.FC<{ f: number }> = ({ f }) => { // 6 quadros: faixas estouradas + chiado colorido
  if (f < 0 || f > 5) return null; const forte = [0.55, 0.9, 0.45, 1, 0.75, 0.75][f];
  return <AbsoluteFill style={{ overflow: "hidden" }}>
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: forte * 0.6 }}><svg width={1080} height={1920}><filter id="chi"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.33" numOctaves={3} seed={f + 1} /><feColorMatrix type="matrix" values="2.4 0 0 0 -.75 0 2.4 0 0 -.75 0 0 2.4 0 -.7 0 0 0 0 1" /></filter><rect width={1080} height={1920} filter="url(#chi)" /></svg></AbsoluteFill>
    {Array.from({ length: 9 }, (_, i) => { const y = random(`y${f}${i}`) * 1700, h = 20 + random(`h${f}${i}`) * 260; return <div key={i} style={{ position: "absolute", left: -20 + random(`x${f}${i}`) * 80, width: 1120, top: y, height: h, mixBlendMode: i % 4 ? "screen" : "difference", opacity: 0.8 * forte, background: ["#ff9dff", "#fff", "#4ff4ff", "#ffe9ff", "#b49cff", "#fff"][i % 6] }} />; })}
    {f === 3 && <AbsoluteFill style={{ background: "rgba(246,255,246,.86)" }} />}
  </AbsoluteFill>; };

const Final: React.FC<{ p: Extract<Plano, { tipo: "final" }>; t: number }> = ({ p, t }) => { const s = Math.floor(t / PASSO);
  const tx: React.CSSProperties = { fontFamily: "Archivo Black", textTransform: "uppercase", lineHeight: 1, whiteSpace: "pre", textAlign: "center", width: 1080, position: "absolute" };
  const fit = (w: string, m: number) => Math.min(m, 900 / (w.length * 0.76));
  return <AbsoluteFill style={{ background: "#131313" }}>
    {Array.from({ length: 34 }, (_, i) => <div key={i} style={{ position: "absolute", left: random(`${Math.floor(s / 3)}a${i}`) * 1080, top: random(`${Math.floor(s / 3)}b${i}`) * 1920, width: 2 + random(`c${i}`) * 5, height: 2, background: "#fff", opacity: 0.32, transform: `rotate(${i * 47}deg)` }} />)}
    {p.logo && <Img src={staticFile(p.logo)} style={{ position: "absolute", left: 428, top: 212, width: 224, height: 224, objectFit: "contain", borderRadius: 16 }} />}
    <div style={{ ...tx, top: 496, fontSize: fit(p.linha1, 80), color: "#fff" }}>{p.linha1}</div><div style={{ ...tx, top: 578, fontSize: fit(p.linha2, 80), color: "#FFC300" }}>{p.linha2}</div>
    <div style={{ ...tx, top: 940, fontSize: fit(p.arroba, 72), color: "#fff" }}>{p.arroba}</div>
    {p.img && <Img src={staticFile(p.img)} style={{ position: "absolute", left: 175, top: 1105 + (t - p.de) * 4, width: 714, height: 404, boxSizing: "border-box", objectFit: "cover", border: "7px solid #fff", borderRadius: 18 }} />}
  </AbsoluteFill>; };

const Fim: React.FC<{ p: Extract<Plano, { tipo: "fim" }>; t: number }> = ({ p, t }) => { const k = passo(t, p.de + 0.3), k2 = passo(t, p.de + 0.9);
  return <AbsoluteFill style={{ background: p.fundo ?? "#1D2C78" }}>
    <Img src={staticFile(p.logo)} style={{ position: "absolute", left: 190, top: 430, width: 700, transform: `scale(${pop(k)})` }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", fontFamily: "Rabisco Mao", fontSize: 76, color: "#F9DE74", transform: `scale(${pop(k2)}) rotate(-2deg)` }}>{p.frase}</div>
    <svg width={840} height={840} viewBox="0 0 600 600" style={{ position: "absolute", left: 120, top: 860, overflow: "visible", transform: `scale(${pop(passo(t, p.de))})` }}><Futebol d="titulo" elenco={p.elenco ?? []} p={Math.max(0, passo(t, p.de))} id="fim" /></svg>
  </AbsoluteFill>; };

export const Rabisco: React.FC<{ roteiro: Roteiro }> = ({ roteiro: r }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps + 1e-6;
  const plano = r.planos.find((p) => t >= p.de && t < p.ate), leg = r.legendas.find((l) => t >= l.de && t < l.ate);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {r.planos.map((p, i) => { const de = Math.round(p.de * fps), sai = r.planos[i + 1]?.empurra ? Math.round(PASSO * 2 * fps) : 0;
        const vai = (q: number) => [0.8, 0.05][q] ?? 0, ke = p.empurra ? vai(passo(t, p.de)) : 0, ks = sai && t >= p.ate - 1e-4 ? vai(passo(t, p.ate)) - 1 : 0; // medido: 80% -> 5% -> 0
        return <Sequence key={i} from={de} durationInFrames={Math.max(1, Math.round(p.ate * fps) - de) + sai} style={{ transform: `translateX(${(ke + ks) * 1080}px)` }}>
          {p.tipo === "mural" ? <AbsoluteFill style={p.treme != null && t >= p.treme && t < p.treme + 0.32 ? { transform: `translate(${[22, -18, 12, -7][passo(t, p.treme)] ?? 0}px,${[-14, 16, -8, 5][passo(t, p.treme)] ?? 0}px) scale(1.03)` } : undefined}>{p.take && <AbsoluteFill><Video k={p.take} h={1920} /></AbsoluteFill>}{p.congela && <AbsoluteFill style={{ overflow: "hidden" }}><Img src={staticFile(p.congela)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.15)", transform: `scale(${[1, 1.1, 1.06][passo(t, p.de)] ?? 1.06})` }} /></AbsoluteFill>}<Mural {...p} nu={!!(p.take || p.congela)} t={t} outra={(c, n) => expande([c]).map((q, m) => <Item key={m} c={q} t={t} pessoa={r.pessoa ?? {}} id={`u${i}-${n}-${m}`} />)} /></AbsoluteFill> : p.tipo === "fala" ? <Video k={p.take} h={1920} /> : p.tipo === "dividida" ? <AbsoluteFill><Video k={p.cima} h={p.corte} /><Video k={p.baixo} h={1920 - p.corte} /></AbsoluteFill>
            : p.tipo === "papel" ? <Papel camadas={p.camadas} t={t} pessoa={r.pessoa ?? {}} n={i} /> : p.tipo === "fim" ? <Fim p={p} t={t} /> : <Final p={p} t={t} />}
        </Sequence>; })}
      {r.marca && plano && plano.tipo !== "fim" && plano.tipo !== "final" && <Img src={staticFile(r.marca)} style={{ position: "absolute", right: 64, top: 130, width: 176, zIndex: 2, opacity: plano.tipo === "papel" ? 0.55 : 0.8, filter: plano.tipo === "papel" ? "brightness(0)" : "drop-shadow(0 2px 5px rgba(0,0,0,.45))" }} />}
      {leg && <Legenda w={leg.w} cor={leg.cor} y={plano?.tipo === "dividida" ? plano.corte - 44 : 1490} />}
      {(r.glitch ?? []).map((g) => <Glitch key={g} f={Math.floor((t - g) * 25)} />)}
      {r.audio && <Audio src={staticFile(r.audio)} />}
      {r.musica && <Audio src={staticFile(r.musica)} volume={r.musicaVol ?? 0.3} />}
      {(r.sfx ?? []).map((x, i) => <Sequence key={i} from={Math.round(x.at * fps)} layout="none"><Audio src={staticFile(x.src)} volume={x.vol ?? 0.5} /></Sequence>)}
    </AbsoluteFill>);
};
