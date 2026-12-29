import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
// ============================================================
// Estilo "depoimento-cinema" — medido num corte de podcast (ver styles/depoimento-cinema/STYLE.md)
// Fala + cenas de cinema, legenda serifada pequena no centro, destaque grande só em palavra-chave, final com logo escrito à mão.
// Medidas em px de um quadro com lado menor = 720 (o da referência). Serve em 16:9 e 9:16.
// ============================================================
const F = (family: string, file: string, weight: string) => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const depoimentoFonts = Promise.all([
  F("Playfair Dep", "Playfair-o20-900.ttf", "900"), F("Inter Dep", "Inter-300.ttf", "300"), F("Inter Dep", "Inter-600.ttf", "600"),
  F("Tinos Dep", "Tinos-400.ttf", "400"), F("Assinatura Dep", "ReenieBeanie-400.ttf", "400"),
]);
const TRK = -.082;   // espaçamento da palavra grande (medido por sobreposição)
export const CORES = { ouro: "#CFBC49", vermelho: "#E90004" };

export type Clima = "fala" | "dor" | "luz" | "nenhum";
export type Clipe = {
  src: string; de: number; ate: number; ini?: number; vel?: number;
  x?: number; y?: number; zoom?: number;     // enquadramento: x/y de 0 a 1 (ponto que fica parado no zoom), zoom inicial
  anda?: number;                              // zoom por segundo: 0.043 = o da abertura; 0 = parado
  clima?: Clima; pisca?: boolean;             // luz falhando (só em cena de dor)
};
export type Destaque = {
  palavra: string; antes?: string | [string, string]; depois?: string; at: number; ate: number;
  cor?: string; x: number; y: number; size?: number;           // x = borda esquerda e y = linha de base, de 0 a 1
  antesDx?: number; depoisDx?: number;                         // px; se faltar, encaixa sozinho no vão das letras
};
export type Legenda = { t: string; at: number; ate: number; surge?: boolean };
export type Final = {
  de: number; fundo: string; ini?: number; giro?: number; linhas: string[]; icones?: string[];
  logo?: string; tracos?: { d: string[]; box: string; w: number; grosso?: number }; nome?: string; logoW?: number; escreve?: number;
};
export type RoteiroDepoimento = {
  dur: number; formato?: "16:9" | "9:16"; fps?: number; barras?: number; audio?: string; audioVol?: number; musica?: string; musicaIni?: number; musicaVol?: number;
  direcao?: { tema: string; tom: string; ideia: string };
  sfx?: { src: string; at: number; vol?: number }[]; clipes: Clipe[]; legendas?: Legenda[]; legendaY?: number; destaques?: Destaque[]; final?: Final;
};

const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ehVideo = (s: string) => /\.(mp4|mov|webm)$/i.test(s);
// luz falhando: brilho por quadro (30 fps) medido na referência; ~2,8 piscadas por segundo
const PISCA = [67, 67, 62, 39, 33, 25, 25, 17, 15, 17, 40, 40, 57, 62, 63, 66, 66, 56, 39, 30, 39, 39, 57, 68, 52, 23, 23, 14, 23, 60, 72, 72, 64, 34, 22, 18, 18, 15, 15, 18, 44, 44, 66, 68, 63, 65, 65, 50, 22, 14, 23, 23, 60, 72, 63, 30, 30, 16, 15, 14].map((v) => cl(v / 70, 0.2, 1));
// clima: a cor já deve vir tratada no clipe (grade_match.py); isto é só o acerto final
const FILTRO: Record<Clima, string> = {
  fala: "contrast(1.05) saturate(.92)", dor: "contrast(1.1) saturate(.75) brightness(1.02)",
  luz: "contrast(1.02) saturate(.7) brightness(1.04)", nenhum: "none",
};
const TOM: Record<Clima, string> = { fala: "rgba(14,30,26,.16)", dor: "rgba(10,26,26,.12)", luz: "rgba(120,112,96,.10)", nenhum: "transparent" };

const larg = (() => { let c: CanvasRenderingContext2D | null = null; return (t: string, font: string, track: number, px: number) => {
  c = c ?? document.createElement("canvas").getContext("2d")!; c.font = font; return c.measureText(t).width + track * px * t.length; }; })();

const Midia: React.FC<{ c: Clipe; extra?: React.CSSProperties }> = ({ c, extra }) => {
  const { fps } = useVideoConfig(); const f = useCurrentFrame(); const u = f / fps;
  const s: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(c.x ?? .5) * 100}% ${(c.y ?? .5) * 100}%`, transformOrigin: `${(c.x ?? .5) * 100}% ${(c.y ?? .5) * 100}%`, transform: `scale(${(c.zoom ?? 1) * (1 + (c.anda ?? 0) * u)})` };
  const k = c.clima ?? "fala"; const luz = c.pisca ? PISCA[Math.floor(u * 30) % PISCA.length] : 1;
  return (
    <AbsoluteFill style={{ filter: FILTRO[k], ...extra }}>
      {ehVideo(c.src) ? <OffthreadVideo muted src={staticFile(c.src)} startFrom={Math.round((c.ini ?? 0) * fps)} playbackRate={c.vel ?? 1} style={s} /> : <Img src={staticFile(c.src)} style={s} />}
      <AbsoluteFill style={{ background: TOM[k] }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 85% at 50% 48%, transparent 45%, rgba(0,0,0,${k === "luz" ? .32 : k === "nenhum" ? 0 : .5}) 118%)` }} />
      {luz < 1 && <AbsoluteFill style={{ background: "#040908", opacity: 1 - luz }} />}
    </AbsoluteFill>
  );
};

// ---------- destaque: frase pequena + palavra grande. Tudo entra junto, na frente da palavra falada
const Palavra: React.FC<{ d: Destaque }> = ({ d }) => {
  const { fps, width, height } = useVideoConfig(); const q = (useCurrentFrame() / fps) * 30; const u = Math.min(width, height) / 720;
  let S = (d.size ?? 112) * u; const HF = (px: number) => `900 ${px}px "Playfair Dep"`; const w0 = larg(d.palavra, HF(S), TRK, S);
  const x = d.x * width, max = width - 28 * u - x; if (w0 > max) S *= max / w0;        // nunca passa da margem
  const y = d.y * height, p = 27.3 * u, PF = `300 ${p}px "Inter Dep"`; const H = (t: string) => larg(t, HF(S), TRK, S);
  const xh = S * .452;                                                                // altura-x da Playfair 900 neste corpo óptico
  const sobe = 44 * u * Math.pow(.8, q), op = cl((q - .5) / 3.5), desl = (at: number) => 30 * u * Math.pow(.8, Math.max(0, q - at));
  // encaixe da linha de cima: depois da 1ª haste (d, b, l…) ou dos dois lados do pingo do i
  const A = d.antes; const pingo = d.palavra.search(/[ij]/); const par = Array.isArray(A);
  const dxA = d.antesDx !== undefined ? d.antesDx * u : /^[bdfhkltA-ZÀ-Ú]/.test(d.palavra) ? H(d.palavra[0]) + 3 * u : 2 * u;
  const desc = d.palavra.search(/[pqgjyç]/); const dxD = d.depoisDx !== undefined ? d.depoisDx * u : desc >= 0 ? H(d.palavra.slice(0, desc + 1)) - (d.palavra[desc] === "p" ? S * .12 : 0) + 1 * u : 2 * u;
  const peq: React.CSSProperties = { position: "absolute", whiteSpace: "pre", font: PF, letterSpacing: "-.03em", color: "#fff", lineHeight: 1, textShadow: `0 ${u}px ${5 * u}px rgba(0,0,0,.45)` };
  const cor = d.cor ?? CORES.ouro; const brilha = cor.toLowerCase() === CORES.vermelho.toLowerCase();
  const linha = (t: string, dx: number, b: number, at: number, k: string) => <div key={k} style={{ ...peq, left: x + (bate && k === "a" ? 2 * u : dx) + desl(at), top: b - p * .864, opacity: cl((q - at + 1) / 4) }}>{t}</div>;
  // a linha de cima cabe entre as hastes? Se bater em haste ou pingo (d, l, t, i, j…), sobe para cima deles
  const x0 = dxA, x1 = dxA + (typeof A === "string" ? larg(A, PF, -.03, p) : 0);
  const bate = !par && !!A && [...d.palavra].some((ch, i) => /[bdfhklijtáéíóúâêôãõà]/i.test(ch) && H(d.palavra.slice(0, i)) < x1 + 3 * u && H(d.palavra.slice(0, i + 1)) > x0 + 6 * u);
  const cima = y - (bate ? S * .705 : xh) - 9.5 * u, baixo = y + 26.5 * u;
  return (
    <AbsoluteFill>
      <svg width={width} height={height} style={{ position: "absolute", overflow: "visible", opacity: op, filter: brilha ? `drop-shadow(0 0 ${5 * u}px rgba(233,0,4,.55)) drop-shadow(0 ${3 * u}px ${8 * u}px rgba(0,0,0,.6))` : `drop-shadow(${3 * u}px ${4 * u}px ${6 * u}px rgba(0,0,0,.5))` }}>
        <text x={x - 4 * u} y={y + sobe} fill={cor} style={{ font: HF(S), letterSpacing: `${TRK}em` }}>{d.palavra}</text>
      </svg>
      {par ? [linha(A[0], (d.antesDx ?? 2) * u, cima, -1.5, "a"), linha(A[1], pingo >= 0 ? H(d.palavra.slice(0, pingo + 1)) + 8 * u : larg(A[0] + "  ", PF, -.03, p), cima, -1.5, "b")]
        : A ? linha(A, dxA, cima, -1.5, "a") : null}
      {d.depois ? linha(d.depois, dxD, baixo, 3, "d") : null}
    </AbsoluteFill>
  );
};

const LegendaV: React.FC<{ l: Legenda; y: number }> = ({ l, y }) => {
  const { fps, width, height } = useVideoConfig(); const q = (useCurrentFrame() / fps) * 30; const u = Math.min(width, height) / 720;
  const t = l.t.toLocaleUpperCase("pt-BR"); let p = 25.4 * u; const w = larg(t, `400 ${p}px "Tinos Dep"`, .32, p); const max = width * .88; if (w > max) p *= max / w;
  return <div style={{ position: "absolute", left: 0, right: 0, top: y * height - p / 2 + 2 * u, textAlign: "center", whiteSpace: "pre", font: `400 ${p}px "Tinos Dep"`, lineHeight: 1, letterSpacing: ".32em", color: "#fff", opacity: l.surge ? cl(q / 10) : 1, textShadow: `0 ${1.5 * u}px ${4 * u}px rgba(0,0,0,.7)` }}>{t}</div>;
};

// ---------- final: passada rápida (4 quadros), vídeo desfocado e torto, logo escrito à mão
const FinalV: React.FC<{ f: Final; antes?: Clipe; dur: number }> = ({ f, antes, dur }) => {
  const { fps, width, height } = useVideoConfig(); const fr = useCurrentFrame(); const q = (fr / fps) * 30; const u = Math.min(width, height) / 720;
  if (q < 4) { // passada: a cena velha e a nova viram riscos diagonais
    const velho = q < 2; const g = [-18, 6, 14, -34][Math.floor(q)] ?? 0;
    return <AbsoluteFill style={{ overflow: "hidden", background: "#111" }}>
      <svg width={0} height={0}><filter id="risco" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={`${150 * u} ${14 * u}`} /></filter></svg>
      <AbsoluteFill style={{ transform: `rotate(${g}deg) scale(2.4) translateX(${(q - 1.5) * 9}%)`, filter: "url(#risco)" }}>
        <Sequence from={0} layout="none"><Midia c={velho && antes ? { ...antes, pisca: false, ini: (antes.ini ?? 0) + (antes.ate - antes.de) * (antes.vel ?? 1) - .2 } : { src: f.fundo, de: 0, ate: 1, ini: f.ini, clima: "nenhum" }} /></Sequence>
      </AbsoluteFill>
    </AbsoluteFill>;
  }
  const k = q - 4, seg = k / 30, esc = cl(seg / (f.escreve ?? 2.9)); const W = (f.logoW ?? 330) * u;
  const n = f.tracos?.d.length ?? 1;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ transform: `rotate(${(f.giro ?? -14) + seg * .9}deg) scale(1.5)`, filter: `blur(${9 * u}px) brightness(.72) contrast(1.15)` }}><Midia c={{ src: f.fundo, de: 0, ate: dur, ini: f.ini, clima: "nenhum" }} /></AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 90% at 50% 50%, transparent 40%, rgba(0,0,0,.55) 115%)" }} />
      <div style={{ position: "absolute", left: width / 2 - W / 2, width: W, top: height / 2 - 122 * u, height: 70 * u, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {f.tracos ? <svg viewBox={f.tracos.box} width={W} height={70 * u} fill="none" stroke="#fff" strokeWidth={f.tracos.w} strokeLinecap="round" strokeLinejoin="round">
          {f.tracos.d.map((d, i) => <path key={i} d={d} pathLength={1} strokeDasharray="1 2" strokeDashoffset={1 - cl(esc * n - i)} opacity={esc * n > i ? 1 : 0} />)}
        </svg> : <div style={{ clipPath: `inset(-30% ${100 - esc * 104}% -30% -4%)`, maxHeight: "100%", display: "flex", alignItems: "center" }}>
          {f.logo ? <Img src={staticFile(f.logo)} style={{ maxWidth: W, maxHeight: 70 * u }} /> : <span style={{ font: `400 ${92 * u}px "Assinatura Dep"`, lineHeight: .8, color: "#fff", whiteSpace: "nowrap" }}>{f.nome}</span>}
        </div>}
      </div>
      {f.linhas.map((t, i) => <div key={i} style={{ position: "absolute", left: 0, right: 0, top: height / 2 + (-13 + i * 37) * u, textAlign: "center", font: `600 ${Math.min(24.5 * u, width * .9 / (Math.max(...f.linhas.map((l) => l.length)) * 1.12))}px "Inter Dep"`, letterSpacing: ".355em", textIndent: ".355em", lineHeight: 1.05, color: "#fff", textShadow: `0 ${u}px ${6 * u}px rgba(0,0,0,.35)` }}>{t.toLocaleUpperCase("pt-BR")}</div>)}
      <div style={{ position: "absolute", left: 0, right: 0, top: height / 2 + 120 * u, display: "flex", gap: 34 * u, justifyContent: "center", alignItems: "center" }}>{(f.icones ?? []).map((s) => <Img key={s} src={staticFile(s)} style={{ height: 54 * u }} />)}</div>
    </AbsoluteFill>
  );
};

export const Depoimento: React.FC<{ roteiro: RoteiroDepoimento }> = ({ roteiro: r }) => {
  const { fps, width, height } = useVideoConfig(); const b = (r.barras ?? 40 / 720) * height; const Q = (t: number) => Math.round(t * fps);
  const S = (de: number, ate: number, k: string, el: React.ReactNode) => Q(ate) > Q(de) ? <Sequence key={k} from={Q(de)} durationInFrames={Q(ate) - Q(de)}>{el}</Sequence> : null;
  const fim = r.final?.de ?? r.dur;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: 0, top: b, width, height: height - 2 * b, overflow: "hidden" }}>
        {r.clipes.map((c, i) => S(c.de, c.ate, "c" + i, <Midia c={c} />))}
        {r.final && S(r.final.de, r.dur, "fim", <div style={{ position: "absolute", left: 0, top: -b, width, height }}><FinalV f={r.final} antes={r.clipes[r.clipes.length - 1]} dur={r.dur - r.final.de} /></div>)}
      </div>
      {(r.legendas ?? []).map((l, i) => S(l.at, Math.min(l.ate, fim), "l" + i, <LegendaV l={l} y={r.legendaY ?? .5} />))}
      {(r.destaques ?? []).map((d, i) => S(d.at, Math.min(d.ate, fim), "d" + i, <Palavra d={d} />))}
      {r.audio && <Audio src={staticFile(r.audio)} volume={r.audioVol ?? 1} />}
      {r.musica && <Audio src={staticFile(r.musica)} startFrom={Q(r.musicaIni ?? 0)} volume={r.musicaVol ?? .25} />}
      {(r.sfx ?? []).map((s, i) => <Sequence key={"s" + i} from={Math.max(0, Q(s.at))}><Audio src={staticFile(s.src)} volume={s.vol ?? .5} /></Sequence>)}
    </AbsoluteFill>
  );
};
