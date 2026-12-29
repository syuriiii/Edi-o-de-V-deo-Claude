import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
// ============================================================
// Estilo "impacto-pb" — medido no vídeo "Pressure" (ver styles/impacto-pb/STYLE.md)
// Tudo entra seco. Texto branco em modo diferença: vira preto no fundo branco e azulado em cima da pele.
// Medidas em px de um quadro 960x720; `u` escala para o formato final.
// ============================================================
const F = (file: string) => loadFont({ family: "Heros", url: staticFile(`fonts/${file}`), weight: "700" });
export const impactoFonts = F("TeXGyreHeros-700.otf");
export const BRANCO = "#FCFCFC";

export type Midia = { src: string; ini?: number; x?: number; y?: number; zoom?: number; escuro?: number; pb?: number };
export type Palavra = { t: string; at: number };
export type Texto = {
  linhas: Palavra[][];                       // cada palavra aparece no seu `at`, já na posição final
  tam?: "p" | "m" | "g" | "gg" | "xg" | number;
  ate?: number; cx?: number; cy?: number;    // centro em fração do quadro (0,5 = meio)
  sombra?: boolean;                          // texto branco normal com sombra (em cima de mosaico), sem modo diferença
  estouro?: number;                          // nº de quadros em que entra gigante antes de assentar (o "NO")
};
export type Fundo =
  | { tipo: "preto" } | { tipo: "branco" }
  | ({ tipo: "midia" } & Midia)
  | { tipo: "rajada"; fotos: Midia[]; cada?: number }                            // 1 foto a cada 8 quadros
  | { tipo: "mosaico"; itens: (Midia & { at: number; c: [number, number, number, number] })[] }  // c = x,y,w,h em fração
  | ({ tipo: "cartao"; larg?: number; cima?: Palavra; baixo?: Palavra } & Midia);
export type Cena = { de: number; ate: number; fundo: Fundo; textos?: Texto[]; entra?: "corte" | "estrobo" | "estrobo-giro"; piscas?: number };
export type RoteiroImpacto = {
  dur: number; formato?: "4:3" | "9:16" | "16:9" | "1:1"; cenas: Cena[]; apaga?: number;   // apaga = segundos do escurecer final
  audio?: string; audioVol?: number; musica?: string; musicaIni?: number; musicaVol?: number;
  sfx?: { src: string; at: number; vol?: number }[]; direcao?: { tema: string; tom: string; ideia: string };
};
export const TAMANHO = { p: 38, m: 56, g: 91, gg: 103, xg: 152 };
export const DIM = { "4:3": [1440, 1080], "9:16": [1080, 1920], "16:9": [1920, 1080], "1:1": [1080, 1080] } as const;

const useU = () => { const { width: W, height: H } = useVideoConfig(); return { W, H, u: H > W ? (W / 960) * 1.25 : H / 720 }; };
const q = (s: number, fps: number) => Math.round(s * fps);

let ctx: CanvasRenderingContext2D | null = null;
const larguraEm = (t: string, tr: number) => {
  ctx ??= document.createElement("canvas").getContext("2d")!; ctx.font = "700 100px Heros";
  return ctx.measureText(t).width / 100 + tr * t.length;
};
const SVG: React.CSSProperties = { position: "absolute", inset: 0, overflow: "visible" };

const Foto: React.FC<{ m: Midia; de: number; padrao: number }> = ({ m, de, padrao }) => {
  const { fps } = useVideoConfig(); const claro = 1 - (m.escuro ?? padrao);
  const s: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(m.x ?? 0.5) * 100}% ${(m.y ?? 0.5) * 100}%`, transform: `scale(${m.zoom ?? 1})`, filter: `saturate(${1 - (m.pb ?? 0)}) brightness(${claro})` };
  return /\.(mp4|mov|webm)$/i.test(m.src)
    ? <Sequence from={q(de, fps)} layout="none"><OffthreadVideo src={staticFile(m.src)} startFrom={q(m.ini ?? 0, fps)} muted style={s} /></Sequence>
    : <Img src={staticFile(m.src)} style={s} />;
};

const Txt: React.FC<{ x: Texto; some?: number }> = ({ x, some = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const { W, H, u } = useU();
  const ini = q(Math.min(...x.linhas.flat().map((p) => p.at)), fps);
  if (f < ini || (x.ate != null && f >= q(x.ate, fps))) return null;
  const linhas = x.linhas.map((l) => l.map((p) => p.t).join(" "));
  const caixa = linhas.join("") === linhas.join("").toUpperCase() && /[A-ZÀ-Ü]/.test(linhas.join(""));
  const tr = caixa ? -0.037 : x.tam === "p" ? -0.03 : -0.043;
  let s = (typeof x.tam === "number" ? x.tam : TAMANHO[x.tam ?? "m"]) * u;
  s = Math.min(s, (W * 0.88) / Math.max(...linhas.map((l) => larguraEm(l, tr))));    // nunca passa da margem
  if (x.estouro && f < ini + x.estouro) s *= 17;
  const alt = s, y0 = (x.cy ?? 0.5) * H + (caixa ? 0.335 : 0.27) * s - ((linhas.length - 1) * alt) / 2;
  const cor = "#FFFFFF";
  return (
    <svg width={W} height={H} style={{ ...SVG, opacity: 1 - some, mixBlendMode: x.sombra ? "normal" : "difference", filter: x.sombra ? `drop-shadow(0 ${3 * u}px ${7 * u}px rgba(0,0,0,.55))` : undefined }}>
      {x.linhas.map((l, i) => (
        <text key={i} x={(x.cx ?? 0.5) * W + (tr * s) / 2} y={y0 + i * alt} textAnchor="middle" xmlSpace="preserve"
          style={{ fontFamily: "Heros", fontWeight: 700, fontSize: s, letterSpacing: tr * s }} fill={cor} stroke={cor} strokeWidth={0.012 * s}>
          {l.map((p, j) => <tspan key={j} opacity={1} fillOpacity={f >= q(p.at, fps) ? 1 : 0} strokeOpacity={f >= q(p.at, fps) ? 1 : 0}>{(j ? " " : "") + p.t}</tspan>)}
        </text>
      ))}
    </svg>
  );
};

const Fundos: React.FC<{ c: Cena }> = ({ c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const { W, H, u } = useU(); const b = c.fundo;
  if (b.tipo === "preto") return <AbsoluteFill style={{ background: "#000" }} />;
  if (b.tipo === "branco") return <AbsoluteFill style={{ background: BRANCO }} />;
  if (b.tipo === "midia") return <Foto m={b} de={c.de} padrao={0.6} />;
  if (b.tipo === "rajada") {
    const cada = b.cada ?? 8, i = Math.min(b.fotos.length - 1, Math.floor((f - q(c.de, fps)) / cada));
    return <Foto key={i} m={b.fotos[i]} de={c.de + (i * cada) / fps} padrao={0.65} />;
  }
  if (b.tipo === "mosaico") return <>{b.itens.filter((m) => f >= q(m.at, fps)).map((m, i) => (
    <div key={i} style={{ position: "absolute", overflow: "hidden", left: m.c[0] * W, top: m.c[1] * H, width: m.c[2] * W, height: m.c[3] * H }}><Foto m={m} de={m.at} padrao={0.58} /></div>))}</>;
  const w = (b.larg ?? 0.563) * W, h = (w * 9) / 16, x = (W - w) / 2, y = (H - h) / 2, s = 42 * u;
  const rot = (p: Palavra | undefined, px: number, py: number, a: "start" | "end") => p && f >= q(p.at, fps) &&
    <text x={px} y={py} textAnchor={a} fill="#000" stroke="#000" strokeWidth={0.012 * s} style={{ fontFamily: "Heros", fontWeight: 700, fontSize: s, letterSpacing: -0.045 * s }}>{p.t}</text>;
  return (<>
    <AbsoluteFill style={{ background: BRANCO }} />
    <div style={{ position: "absolute", overflow: "hidden", left: x, top: y, width: w, height: h }}><Foto m={b} de={c.de} padrao={0} /></div>
    <svg width={W} height={H} style={SVG}>{rot(b.cima, x + 1 * u, y - 6 * u, "start")}{rot(b.baixo, x + w - 0.045 * s, y + h + 30 * u, "end")}</svg>
  </>);
};

const CenaV: React.FC<{ c: Cena; some: number }> = ({ c, some }) => {
  const { fps } = useVideoConfig(); const k = useCurrentFrame() - q(c.de, fps);
  const pisca = c.entra?.startsWith("estrobo") && k < 2 * (c.piscas ?? 2) && k % 2 === 1;   // normal, negativo, normal, negativo
  // giro: chega ampliado e borrado, assenta em 4 quadros (média de 6 cópias = desfoque de movimento)
  const giro = c.entra === "estrobo-giro" && k < 4 ? 0.15 * Math.pow(0.5, k) : 0;
  const N = 6;
  const fundo = giro ? Array.from({ length: N }, (_, i) => { const a = giro * (0.35 + (0.65 * i) / (N - 1)); return (
    <AbsoluteFill key={i} style={{ opacity: 1 / (i + 1), transform: `scale(${1 + a}) rotate(${a * 14}deg)` }}><Fundos c={c} /></AbsoluteFill>); }) : <Fundos c={c} />;
  return (
    <AbsoluteFill style={{ background: "#000", isolation: "isolate", filter: pisca ? "invert(1)" : undefined, overflow: "hidden" }}>
      {fundo}{c.textos?.map((x, i) => <Txt key={i} x={x} some={some * 0.6} />)}
    </AbsoluteFill>
  );
};

export const Impacto: React.FC<{ roteiro: RoteiroImpacto }> = ({ roteiro: r }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const c = r.cenas.find((x) => f >= q(x.de, fps) && f < q(x.ate, fps));
  const fim = q(r.dur, fps), ap = q(r.apaga ?? 0, fps), op = ap ? Math.max(0, Math.min(1, (f - (fim - ap)) / ap)) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {c && <CenaV key={c.de} c={c} some={op} />}
      {op > 0 && <AbsoluteFill style={{ background: "#000", opacity: op }} />}
      {r.audio && <Audio src={staticFile(r.audio)} volume={r.audioVol ?? 1} />}
      {r.musica && <Audio src={staticFile(r.musica)} startFrom={q(r.musicaIni ?? 0, fps)} volume={r.musicaVol ?? 0.35} />}
      {r.sfx?.map((s, i) => <Sequence key={i} from={q(s.at, fps)}><Audio src={staticFile(s.src)} volume={s.vol ?? 0.6} /></Sequence>)}
    </AbsoluteFill>
  );
};
