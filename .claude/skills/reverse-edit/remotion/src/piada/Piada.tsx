import React from "react";
import { AbsoluteFill, Audio, Freeze, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { Objeto, Peca } from "./Desenho";
// ============================================================
// Estilo "piada-visual": cada frase vira uma piada na tela (ver styles/piada-visual/STYLE.md)
// Roteiro JSON: cenas (o que se vê) + textos (palavra seca, com o fundo escurecido). 30 fps, 16:9 ou 9:16.
// ============================================================
const F = (family: string, file: string, weight = "400", style = "normal") => loadFont({ family, url: staticFile(`fonts/${file}`), weight, style });
export const piadaFonts = Promise.all([
  F("TeX Gyre Heros", "TeXGyreHeros-700.otf", "700"), F("EB Garamond", "EBGaramond-400i.ttf", "400", "italic"), F("Darumadrop One", "DarumadropOne-400.ttf"),
  F("Monocraft", "Monocraft-400.ttf"), F("Patrick Hand", "PatrickHand-400.ttf"), F("Londrina Solid", "LondrinaSolid-900.ttf", "900"),
  F("Open Sans", "OpenSans-700.ttf", "700"), F("Open Sans", "OpenSans-400.ttf", "400"),
]);
export const COR = { ambar: "#FAB232", limao: "#C8FC43", verde: "#23F72A", vermelho: "#ED2023", claro: "#F7FBFD", escuro: "#010002", painel: "#0B0C11" };
const cor = (c?: string) => (c ? (COR as Record<string, string>)[c] ?? c : "#FFFFFF");

export type Fundo =
  | { tipo: "midia"; src: string; ini?: number; vel?: number; foco?: [number, number]; canto?: { src: string; w?: number; em?: number } }  // canto = câmera de reação
  | { tipo: "desenho"; mundo: "claro" | "escuro"; pecas: Peca[]; virar?: number }   // virar = segundo em que claro <-> escuro inverte
  | { tipo: "print"; titulo: string; texto: string; fonte: string; chapeu?: string; marca?: string }   // manchete REAL; fonte obrigatória (link)
  | { tipo: "cartela"; linhas: string[]; mundo?: "claro" | "escuro" }               // "TRÊS HORAS DEPOIS"
  | { tipo: "memoria"; cenas: { cena: number; t?: number; dur: number }[] }         // rebobina cenas já vistas, do fim para o começo
  | { tipo: "liso"; cor?: string };
export type Cena = { de: number; ate: number; fala?: string; piada?: string; fundo: Fundo; zoom?: [number, number]; foco?: [number, number]; abre?: { de: number; at: number; dur: number };
  entra?: "corte" | "acende" | "branco"; sai?: "corte" | "apaga"; durEntra?: number; durSai?: number };
export type Estilo = "grossa" | "torta" | "serifa" | "mao";
export type Linha = { estilo: Estilo; cor?: string; escala?: number; dx?: number; palavras: { w: string; at: number; cor?: string; ate?: number }[] };
export type Texto = { de: number; ate: number; linhas: Linha[]; escurece?: number; largura?: number; y?: number; brilho?: string; sai?: "corte" | "apaga" };
export type RoteiroPiada = { formato?: "16:9" | "9:16"; dur: number; direcao?: Record<string, string>; audio?: string; audioVol?: number; musica?: string; musicaIni?: number; musicaVol?: number;
  sfx?: { src: string; at: number; vol?: number }[]; cenas: Cena[]; textos: Texto[] };

const cl = (v: number) => Math.max(0, Math.min(1, v));
const suave = (v: number) => { const x = cl(v); return x * x * (3 - 2 * x); };

// tremido de desenho refeito à mão: 4 versões do contorno, trocadas a 8/s (desenho) ou 6/s (texto)
const Filtros: React.FC<{ u: number }> = ({ u }) => <svg width={0} height={0} style={{ position: "absolute" }}><defs>{[0, 1, 2, 3].map((d) => <React.Fragment key={d}>
  <filter id={`giz${d}`} x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency={0.022 / u} numOctaves={3} seed={d * 7 + 3} result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale={13 * u} xChannelSelector="R" yChannelSelector="G" result="a" />
    <feTurbulence type="fractalNoise" baseFrequency={0.16 / u} numOctaves={2} seed={d * 5 + 11} result="m" />
    <feDisplacementMap in="a" in2="m" scale={7 * u} xChannelSelector="G" yChannelSelector="R" />
  </filter>
  <filter id={`letra${d}`} x="-10%" y="-20%" width="120%" height="140%" colorInterpolationFilters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency={0.018 / u} numOctaves={1} seed={d * 9 + 2} result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale={11 * u} xChannelSelector="R" yChannelSelector="G" />
  </filter></React.Fragment>)}</defs></svg>;

const Desenho: React.FC<{ f: Extract<Fundo, { tipo: "desenho" }>; t: number; de: number }> = ({ f, t, de }) => {
  const { width: W, height: H, fps } = useVideoConfig(), u = Math.min(W, H) / 1000, d = Math.floor(t * 8 + 1e-6) % 4;
  const escuro = (f.mundo === "escuro") !== (f.virar !== undefined && t >= f.virar);
  const tinta = escuro ? "#F4F4F4" : "#161616", fundo = escuro ? COR.escuro : COR.claro;
  const vb = `${-W / u / 2} ${-H / u / 2} ${W / u} ${H / u}`;
  const tr = (c: Peca) => `translate(${c.x ?? 0} ${c.y ?? 0}) rotate(${c.giro ?? 0}) scale(${(c.s ?? 1) * (c.espelha ? -1 : 1)} ${c.s ?? 1})`;
  return <AbsoluteFill style={{ background: fundo }}>
    {f.pecas.map((c, i) => {
      if (t < (c.em ?? -1) - 1e-3 || t >= (c.ate ?? 1e9)) return null;
      const caixa = (w: number, h: number): React.CSSProperties => ({ position: "absolute", left: W / 2 + ((c.x ?? 0) - w / 2) * u, top: H / 2 + ((c.y ?? 0) - h / 2) * u, width: w * u, height: h * u, transform: `scaleX(${c.espelha ? -1 : 1}) rotate(${c.giro ?? 0}deg)` });
      if (c.p === "video") return <Sequence key={i} from={Math.round((c.em ?? de) * fps)} layout="none"><OffthreadVideo muted transparent playbackRate={c.vel ?? 1} src={staticFile(c.src)} startFrom={Math.round((c.ini ?? 0) * fps)} style={{ ...caixa(c.w, c.h), objectFit: "contain" }} /></Sequence>;
      if (c.p === "img") return <Img key={i} src={staticFile(c.src)} style={{ position: "absolute", left: W / 2 + ((c.x ?? 0) - c.w / 2) * u, top: H / 2 + (c.y ?? 0) * u, width: c.w * u, transform: `translateY(-50%) rotate(${c.giro ?? 0}deg)`,
        filter: `url(#giz${d})${escuro && c.inverte !== false ? " invert(1)" : ""}`, mixBlendMode: escuro ? "screen" : "multiply" }} />;
      if (c.p === "placa") { const z = 46 * (c.s ?? 1) * u; return <div key={i} style={{ position: "absolute", left: W / 2 + (c.x ?? 0) * u, top: H / 2 + (c.y ?? 0) * u, transform: "translate(-50%,-50%)", background: "rgba(92,92,92,.92)", color: "#fff", fontFamily: "Monocraft", fontSize: z, lineHeight: 1, padding: `${z * 0.16}px ${z * 0.16}px`, textShadow: `${z * 0.09}px ${z * 0.09}px 0 #3b3b3b`, whiteSpace: "pre" }}>{c.texto}</div>; }
      return <svg key={i} viewBox={vb} style={{ position: "absolute", inset: 0, width: W, height: H, filter: `url(#giz${d})` }}><g transform={tr(c)}><Objeto c={c} tinta={tinta} fundo={fundo} /></g></svg>;
    })}
  </AbsoluteFill>;
};

const Print: React.FC<{ f: Extract<Fundo, { tipo: "print" }> }> = ({ f }) => {
  const { width: W, height: H } = useVideoConfig(), z = W > H ? W * 0.0385 : W * 0.062;
  const [a, b] = f.marca ? [f.texto.split(f.marca)[0], f.texto.slice(f.texto.indexOf(f.marca) + f.marca.length)] : [f.texto, ""];
  return <AbsoluteFill style={{ background: "#FEFEFE", justifyContent: "center", alignItems: "center" }}><div style={{ width: W > H ? "72%" : "84%", fontFamily: "Open Sans" }}>
    {f.chapeu && <div style={{ color: "#B5121B", fontWeight: 700, fontSize: z * 0.34, marginBottom: z * 0.3, textTransform: "uppercase" }}>{f.chapeu}</div>}
    <div style={{ fontWeight: 700, fontSize: z, lineHeight: 1.36, letterSpacing: "-0.025em", color: "#1C1C1E" }}>{f.titulo}</div>
    <div style={{ fontSize: z * 0.42, lineHeight: 1.6, marginTop: z * 0.42, color: "#555" }}>{a}{f.marca && <span style={{ background: "#F0788C", color: "#222" }}>{f.marca}</span>}{b}</div>
  </div></AbsoluteFill>;
};

const Cartela: React.FC<{ f: Extract<Fundo, { tipo: "cartela" }>; t: number }> = ({ f, t }) => {
  const { width: W, height: H } = useVideoConfig(), u = Math.min(W, H) / 1000, d = Math.floor(t * 8 + 1e-6) % 4, claro = f.mundo === "claro";
  const w = W / u, h = H / u, m = 46, tinta = claro ? "#161616" : "#F4F4F4", n = Math.max(...f.linhas.map((l) => l.length)), z = Math.min(230, (w * 0.8) / (n * 0.52));
  const canto = "M0,0 C70,-46 118,18 60,54 C128,44 128,126 58,104 C78,168 -4,170 6,100 C-58,132 -76,54 -10,48 C-60,12 -36,-50 0,0 Z M22,46 L74,104 M150,30 q60,-26 120,4 M30,170 q-26,60 4,120";
  return <AbsoluteFill style={{ background: claro ? COR.claro : COR.escuro }}><svg viewBox={`0 0 ${w} ${h}`} style={{ width: W, height: H, filter: `url(#giz${d})` }}>
    <rect x={m} y={m} width={w - 2 * m} height={h - 2 * m} rx={26} fill="none" stroke={tinta} strokeWidth={6} /><rect x={m + 18} y={m + 18} width={w - 2 * m - 36} height={h - 2 * m - 36} rx={18} fill="none" stroke={tinta} strokeWidth={2.5} />
    {[[1, 1, 34, 34], [-1, 1, w - 34, 34], [1, -1, 34, h - 34], [-1, -1, w - 34, h - 34]].map(([a, b, x, y], i) => <path key={i} d={canto} transform={`translate(${x} ${y}) scale(${a} ${b})`} fill={claro ? COR.claro : COR.escuro} stroke={tinta} strokeWidth={5} strokeLinecap="round" />)}
    {f.linhas.map((l, i) => { const y = h / 2 + (i - (f.linhas.length - 1) / 2) * z * 0.98, W0 = [...l].reduce((s, c) => s + (c === " " ? 0.3 : /[I1]/.test(c) ? 0.32 : 0.52), 0); let x = w / 2 - (W0 * z) / 2;
      return [...l].map((c, k) => { const lw = (c === " " ? 0.3 : /[I1]/.test(c) ? 0.32 : 0.52) * z, X = x + lw / 2; x += lw; const g = Math.sin(k * 5.1 + i * 3) * 4; return <text key={i + "-" + k} x={X} y={y} transform={`rotate(${g} ${X} ${y})`} textAnchor="middle" dominantBaseline="central" fontFamily="Londrina Solid" fontWeight={900} fontSize={z * (1 + Math.sin(k * 3.7) * 0.06)} fill={tinta}>{c}</text>; }); })}
  </svg></AbsoluteFill>;
};

const Conteudo: React.FC<{ r: RoteiroPiada; c: Cena; fundo?: Fundo; semLuz?: boolean }> = ({ r, c, semLuz }) => {
  const { fps } = useVideoConfig(), q = useCurrentFrame(), t = q / fps, f = c.fundo, p = cl((t - c.de) / (c.ate - c.de));
  if (f.tipo === "memoria") return <Memoria r={r} c={c} f={f} />;
  let z = (c.zoom?.[0] ?? 1) + ((c.zoom?.[1] ?? 1) - (c.zoom?.[0] ?? 1)) * p;
  if (c.abre) z *= c.abre.de + (1 - c.abre.de) * suave((t - c.abre.at) / c.abre.dur);
  const [fx, fy] = c.foco ?? [50, 50];
  let luz = 1; if (!semLuz) { if (c.entra === "acende") luz *= cl((t - c.de) / (c.durEntra ?? 0.4)); if (c.sai === "apaga") luz *= cl((c.ate - t) / (c.durSai ?? 0.5)); }
  const m = f.tipo === "midia" ? f : null;
  return <AbsoluteFill style={{ background: "#000" }}>
    <AbsoluteFill style={{ opacity: luz, transform: `scale(${z})`, transformOrigin: `${fx}% ${fy}%` }}>
      {m && (/\.(jpe?g|png|webp)$/i.test(m.src) ? <Img src={staticFile(m.src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (m.foco ?? [50, 50]).map((v) => v + "%").join(" ") }} />
        : <Sequence from={Math.round(c.de * fps)} layout="none"><OffthreadVideo muted src={staticFile(m.src)} startFrom={Math.round((m.ini ?? 0) * fps)} playbackRate={m.vel ?? 1} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (m.foco ?? [50, 50]).map((v) => v + "%").join(" ") }} /></Sequence>)}
      {f.tipo === "desenho" && <Desenho f={f} t={t} de={c.de} />}{f.tipo === "print" && <Print f={f} />}{f.tipo === "cartela" && <Cartela f={f} t={t} />}{f.tipo === "liso" && <AbsoluteFill style={{ background: cor(f.cor ?? "escuro") }} />}
    </AbsoluteFill>
    {m?.canto && t >= (m.canto.em ?? c.de) && <Sequence from={Math.round((m.canto.em ?? c.de) * fps)} layout="none"><OffthreadVideo muted src={staticFile(m.canto.src)} style={{ position: "absolute", right: 0, bottom: 0, width: `${m.canto.w ?? 37}%` }} /></Sequence>}
    {c.entra === "branco" && !semLuz && t < c.de + 1.2 / fps && <AbsoluteFill style={{ background: "#fff" }} />}
  </AbsoluteFill>;
};
// rebobinar: as cenas voltam de trás para a frente, no escuro, e vão clareando até a que importa
const Memoria: React.FC<{ r: RoteiroPiada; c: Cena; f: Extract<Fundo, { tipo: "memoria" }> }> = ({ r, c, f }) => {
  const { fps } = useVideoConfig(), t = useCurrentFrame() / fps; let a = c.de, k = 0;
  while (k < f.cenas.length - 1 && t >= a + f.cenas[k].dur - 1e-4) a += f.cenas[k++].dur;
  const v = f.cenas[k], alvo = r.cenas[v.cena], ult = k === f.cenas.length - 1, base = v.t ?? (alvo.de + alvo.ate) / 2;
  const s = Math.max(alvo.de + 0.02, Math.min(alvo.ate - 0.04, ult ? base + (t - a) * 0.4 : base + v.dur * 2.5 - (t - a) * 2.5)), tot = f.cenas.slice(0, -1).reduce((x, y) => x + y.dur, 0);
  const luz = (ult ? 1 : 0.25 + 0.6 * cl((t - c.de) / tot)) * (c.sai === "apaga" ? cl((c.ate - t) / (c.durSai ?? 0.5)) : 1);
  return <AbsoluteFill style={{ background: "#000" }}><AbsoluteFill style={{ opacity: luz }}><Freeze frame={Math.round(s * fps)}><Conteudo r={r} c={alvo} semLuz /></Freeze></AbsoluteFill></AbsoluteFill>;
};

const EST: Record<Estilo, { fam: string; peso: number; it?: string; tr: number; xh: number; sx: number; giro: number }> = {
  grossa: { fam: "TeX Gyre Heros", peso: 700, tr: -0.07, xh: 0.53, sx: 1, giro: 0 }, torta: { fam: "TeX Gyre Heros", peso: 700, tr: -0.07, xh: 0.53, sx: 1, giro: -11 },
  serifa: { fam: "EB Garamond", peso: 400, it: "italic", tr: -0.045, xh: 0.41, sx: 0.86, giro: 3 }, mao: { fam: "Darumadrop One", peso: 400, tr: 0, xh: 0.5, sx: 1, giro: 0 },
};
let ctx: CanvasRenderingContext2D | null = null;
const mede = (e: Estilo, s: string) => { ctx = ctx ?? document.createElement("canvas").getContext("2d")!; const E = EST[e]; ctx.font = `${E.it ?? ""} ${E.peso} 200px "${E.fam}"`; return (ctx.measureText(s).width / 200 + E.tr * s.length) * E.sx; };
const TextoGrande: React.FC<{ x: Texto; t: number }> = ({ x, t }) => {
  const { width: W, height: H } = useVideoConfig(), m = Math.min(W, H), u = m / 1000, q = Math.floor(t * 6 + 1e-6) % 4, larg = W * (x.largura ?? (W > H ? 0.66 : 0.84));
  const lin = x.linhas.map((l) => { const s = l.palavras.filter((p) => p.ate === undefined).map((p) => p.w).join(" "); return { l, s, w: mede(l.estilo, s) * (l.escala ?? 1) }; });
  const fz = Math.min(m * 0.33 / Math.max(...lin.map((a) => a.l.escala ?? 1)), larg / Math.max(...lin.map((a) => a.w)));   // a linha mais larga manda no tamanho
  const Y: number[] = []; lin.forEach((a, i) => { const z = fz * (a.l.escala ?? 1); Y.push(i ? Y[i - 1] + (a.l.estilo === "mao" ? 1.05 : EST[a.l.estilo].xh) * z + m * 0.018 : 0); });
  const topo = -0.72 * fz * (lin[0].l.escala ?? 1), meio = (topo + Y[Y.length - 1]) / 2, cy = H * (x.y ?? 0.5);
  const al = x.sai === "apaga" ? cl((x.ate - t) / 0.5) : 1;
  return <AbsoluteFill>
    <AbsoluteFill style={{ background: `rgba(0,0,0,${x.escurece ?? 0.72})` }} />
    {x.brilho && <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 42%, ${cor(x.brilho)}88 130%)`, opacity: cl((t - x.de) / 0.2) }} />}
    <AbsoluteFill style={{ filter: `url(#letra${q})`, opacity: al }}>{lin.map(({ l }, i) => {
      const E = EST[l.estilo], z = fz * (l.escala ?? 1), vis = l.palavras.filter((p) => p.ate === undefined || t < p.ate);
      return <div key={i} style={{ position: "absolute", left: W / 2 + (l.dx ?? 0) * W, top: cy + Y[i] - meio, whiteSpace: "pre", transform: `translate(-50%,0) scaleX(${E.sx}) skewX(${E.giro}deg)`, transformOrigin: "50% 0", height: 0,
        fontFamily: E.fam, fontWeight: E.peso, fontStyle: E.it, fontSize: z, letterSpacing: `${E.tr}em`, lineHeight: 0, fontVariantLigatures: "none", color: cor(l.cor), WebkitTextStroke: l.estilo === "grossa" ? `${z * 0.012}px` : l.estilo === "serifa" ? `${z * 0.008}px` : undefined,
        textShadow: i ? `0 ${6 * u}px ${20 * u}px rgba(0,0,0,.6), 0 0 ${8 * u}px rgba(0,0,0,.35)` : undefined }}>
        <span style={{ position: "relative", top: "-0.33em" }}>{vis.map((p, k) => <span key={k} style={{ opacity: t >= p.at - 1e-3 ? 1 : 0, color: p.cor ? cor(p.cor) : undefined }}>{p.w}{k < vis.length - 1 ? " " : ""}</span>)}</span></div>;
    })}</AbsoluteFill>
  </AbsoluteFill>;
};

export const Piada: React.FC<{ roteiro: RoteiroPiada }> = ({ roteiro: r }) => {
  const { fps, width, height } = useVideoConfig(), t = useCurrentFrame() / fps + 1e-4;
  const c = r.cenas.find((k) => t >= k.de && t < k.ate);
  return <AbsoluteFill style={{ background: "#000" }}>
    <Filtros u={Math.min(width, height) / 1000} />
    {c && <Conteudo key={r.cenas.indexOf(c)} r={r} c={c} />}
    {r.textos.filter((x) => t >= x.de && t < x.ate).map((x, i) => <TextoGrande key={i} x={x} t={t} />)}
    {r.audio && <Audio src={staticFile(r.audio)} volume={r.audioVol ?? 1} />}
    {r.musica && <Audio src={staticFile(r.musica)} startFrom={Math.round((r.musicaIni ?? 0) * fps)} volume={r.musicaVol ?? 0.25} />}
    {(r.sfx ?? []).map((s, i) => <Sequence key={"s" + i} from={Math.round(s.at * fps)} layout="none"><Audio src={staticFile(s.src)} volume={s.vol ?? 0.5} /></Sequence>)}
  </AbsoluteFill>;
};
