import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
// ============================================================
// Estilo "letreiro-seriado" — medido no vídeo sobre "Todo Mundo Odeia o Chris" (ver styles/letreiro-seriado/STYLE.md)
// Letra gorda anos 70 com contorno, na cor da própria cena, crescendo letra por letra atrás da pessoa.
// Medidas em px de um quadro com 720 de altura (16:9) ou 720 de largura (9:16); `u` escala para o formato final.
// ============================================================
export const letreiroFonts = Promise.all([
  loadFont({ family: "Cooper", url: staticFile("fonts/Cooper-900.ttf"), weight: "900" }),
  loadFont({ family: "Open Sans", url: staticFile("fonts/OpenSans-600.ttf"), weight: "600" }),
]);
export type Midia = { src: string; ini?: number; x?: number; y?: number; zoom?: number; anda?: number; vel?: number };
export type Linha = { t: string; at: number; tam?: number; cor?: string; contorno?: string; giro?: number; arco?: number; dx?: number; dy?: number };
export type Ponto = { t: number; x: number; y: number; s?: number; r?: number };   // x,y em fração do quadro; s escala; r graus
export type Bloco = {
  linhas: Linha[]; x: number; y: number;          // centro do bloco pronto, em fração do quadro
  ate?: number; sai?: "corte" | "letras";
  entra?: "letras" | "palavras" | "pronto";       // letra por letra · palavra inteira crescendo · pronto no corte (com avanço lento)
  passo?: number;                                 // quadros (24 fps) entre uma letra e a outra: 0,5 rápido · 1 padrão · 2 lento
  tam?: number; cor: string; contorno?: string; esp?: number; entrelinha?: number; alinha?: "meio" | "esq" | "dir"; giro?: number;
  atras?: boolean; anda?: number; segue?: Ponto[];  // atras = entre o fundo e o recorte; segue = grudado no cenário (rastrear.py)
};
export type Item = { src: string; x: number; y: number; w: number; at: number; de?: "esq" | "dir" | "cima" | "baixo"; giro?: number; adesivo?: boolean; foto?: boolean; gira?: number; frente?: boolean };   // frente = por cima da faixa de papel de baixo
export type Colagem = { raios: string[]; papel?: string; tinta?: string; itens: Item[] };
export type Cena = {
  de: number; ate: number; midia?: Midia; cor?: string; colagem?: Colagem;
  recorte?: string;                                // webm transparente da pessoa, mesmo trecho e mesmo começo da mídia
  contornoPessoa?: string; espPessoa?: number; fundoPB?: number;  // cor do contorno · fundo P&B (0 a 1) com a pessoa em cor
  efeitoEm?: number;                               // segundo em que contorno e P&B aparecem de uma vez (padrão: começo da cena)
  textos?: Bloco[]; cartao?: { src: string; at: number; w?: number; cresce?: number }; brilho?: number; vinheta?: number;
};
export type Legenda = { t: string; at: number; ate: number };
export type RoteiroLetreiro = {
  dur: number; formato?: "16:9" | "9:16" | "1:1" | "4:5"; fps?: number; cenas: Cena[]; legendas?: Legenda[]; legendaY?: number;
  audio?: string; audioVol?: number; musica?: { src: string; de: number; ate: number; ini?: number; vol?: number | [number, number][]; fade?: number }[];   // vol: número ou [[segundo, volume], ...] (sobe nas pausas da fala)
  sfx?: { src: string; at: number; vol?: number }[]; direcao?: { tema: string; tom: string; ideia: string };
};
export const DIM_LETREIRO = { "16:9": [1920, 1080], "9:16": [1080, 1920], "1:1": [1080, 1080], "4:5": [1080, 1350] } as const;

const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const cub = (v: number) => 1 - Math.pow(1 - cl(v), 3);
const DUR = 17 / 24;            // cada letra cresce de 0 a 100% em 17 quadros a 24 fps, saída cúbica (erro médio < 2% contra a medição)
const SAI = 10 / 24;            // na saída a letra encolhe mais rápido
const TR = 0.012;               // espaço entre letras medido
const useU = () => { const { width: W, height: H } = useVideoConfig(); return { W, H, u: Math.min(W, H) / 720 }; };
const ehVideo = (s: string) => /\.(mp4|mov|webm)$/i.test(s);

let ctx: CanvasRenderingContext2D | null = null;
const medir = (t: string) => { ctx ??= document.createElement("canvas").getContext("2d")!; ctx.font = "900 100px Cooper"; return ctx.measureText(t).width / 100; };
// posição de cada letra (em em), já com o kerning da fonte
const posLetras = (t: string) => { const c = Array.from(t); return { c, x: c.map((_, i) => medir(c.slice(0, i + 1).join("")) - medir(c[i]) + i * TR), w: c.map(medir), larg: medir(t) + (c.length - 1) * TR }; };

const noTrilho = (p: Ponto[] | undefined, t: number) => {
  if (!p?.length) return { x: 0, y: 0, s: 1, r: 0 };
  const g = (q: Ponto) => ({ x: q.x, y: q.y, s: q.s ?? 1, r: q.r ?? 0 });
  if (t <= p[0].t) return g(p[0]); const i = p.findIndex((q) => q.t > t); if (i < 0) return g(p[p.length - 1]);
  const a = g(p[i - 1]), b = g(p[i]), k = (t - p[i - 1].t) / (p[i].t - p[i - 1].t), m = (m1: number, m2: number) => m1 + (m2 - m1) * k;
  return { x: m(a.x, b.x), y: m(a.y, b.y), s: m(a.s, b.s), r: m(a.r, b.r) };
};

const Letras: React.FC<{ b: Bloco; fim: number }> = ({ b, fim }) => {
  const { fps } = useVideoConfig(); const t = useCurrentFrame() / fps; const { W, H, u } = useU();
  const ini = Math.min(...b.linhas.map((l) => l.at)); const ate = b.ate ?? fim; const entra = b.entra ?? "letras";
  const passo = (b.passo ?? 1) / 24, total = b.linhas.reduce((n, l) => n + Array.from(l.t.replace(/ /g, "")).length, 0);
  const saida = b.sai === "letras" ? Math.min(0.35, total * 0.02) + SAI : 0;     // termina de sumir em `ate`
  if (t < ini - 0.001 || t >= ate) return null;
  const base = b.tam ?? 112, margem = W * 0.94;
  const tr = noTrilho(b.segue, t), avanco = 1 + (b.anda ?? (entra === "pronto" ? 0.08 : 0)) * (t - ini);
  const L = b.linhas.map((l) => { const p = posLetras(l.t); const s0 = (l.tam ?? base) * u; return { l, p, s: Math.min(s0, margem / p.larg) }; });
  const Y: number[] = []; let y = 0; L.forEach((o, i) => { y += i ? (b.entrelinha ?? 0.87) * o.s : 0; Y.push(y + (o.l.dy ?? 0) * u); });
  const topo = -0.7 * L[0].s, alt = Y[Y.length - 1] - topo, maxL = Math.max(...L.map((o) => o.p.larg * o.s));
  let n = 0; let resta = total;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <g transform={`translate(${(b.x + tr.x) * W} ${(b.y + tr.y) * H}) rotate(${(b.giro ?? 0) + tr.r}) scale(${tr.s * avanco}) translate(0 ${-topo - alt / 2})`}>
        {L.map(({ l, p, s }, i) => {
          const x0 = (b.alinha === "esq" ? -maxL / 2 : b.alinha === "dir" ? maxL / 2 - p.larg * s : (-p.larg * s) / 2) + (l.dx ?? 0) * u;
          const esp = (b.esp ?? 0.08) * s, cor = l.cor ?? b.cor, cont = l.contorno ?? b.contorno; let k = -1, pal = 0;
          const g = p.c.map((ch, j) => {
            if (ch === " ") { pal++; return null; }
            k++; n++; resta--; const atraso = entra === "palavras" ? pal * 5 / 24 : k * passo;
            let e = entra === "pronto" ? (t >= l.at ? 1 : 0) : cub((t - l.at - atraso + 0.5 / fps) / DUR);
            // saída: a última letra some primeiro, ao contrário da entrada
            if (saida) { const d = (resta / Math.max(1, total)) * (saida - SAI); e *= 1 - Math.pow(cl((t - (ate - saida) - d) / SAI), 2); }
            const cx = x0 + (p.x[j] + p.w[j] / 2) * s, f = p.larg ? (p.x[j] + p.w[j] / 2) / p.larg - 0.5 : 0;
            const arco = l.arco ?? 0, dy = arco * s * (4 * f * f - 1), ang = Math.atan((arco * 8 * f) / Math.max(1, p.larg)) * 57.3;
            return e > 0.02 ? { ch, j, tf: `translate(${cx} ${dy}) rotate(${ang}) scale(${e})` } : null;
          });
          const st: React.CSSProperties = { fontFamily: "Cooper", fontWeight: 900, fontSize: s };
          return (
            <g key={i} transform={`translate(0 ${Y[i]}) rotate(${l.giro ?? 0})`}>
              {cont && g.map((q) => q && <text key={"c" + q.j} transform={q.tf} textAnchor="middle" style={st} fill={cont} stroke={cont} strokeWidth={esp * 2} strokeLinejoin="round">{q.ch}</text>)}
              {g.map((q) => q && <text key={q.j} transform={q.tf} textAnchor="middle" style={st} fill={cor}>{q.ch}</text>)}
            </g>
          );
        })}
      </g>
    </svg>
  );
};

const Foto: React.FC<{ m: Midia; de: number; estilo?: React.CSSProperties; transp?: boolean; src?: string }> = ({ m, de, estilo, transp, src }) => {
  const { fps } = useVideoConfig(); const t = useCurrentFrame() / fps - de; const s = src ?? m.src;
  const st: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(m.x ?? 0.5) * 100}% ${(m.y ?? 0.5) * 100}%`,
    transform: `scale(${(m.zoom ?? 1) * (1 + (m.anda ?? 0) * t)})`, transformOrigin: `${(m.x ?? 0.5) * 100}% ${(m.y ?? 0.5) * 100}%`, ...estilo };
  return ehVideo(s) ? <Sequence from={Math.round(de * fps)} layout="none"><OffthreadVideo src={staticFile(s)} startFrom={Math.round((m.ini ?? 0) * fps)} playbackRate={m.vel ?? 1} transparent={transp} muted style={st} /></Sequence>
    : <Img src={staticFile(s)} style={st} />;
};

// contorno da pessoa: alfa engordado e alisado (borda de adesivo, sem serrilha)
const Borda: React.FC<{ id: string; cor: string; r: number }> = ({ id, cor, r }) => (
  <svg width={0} height={0} style={{ position: "absolute" }}><filter id={id} x="-10%" y="-10%" width="120%" height="120%" colorInterpolationFilters="sRGB">
    <feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="linear" slope={3} intercept={-1.2} /></feComponentTransfer>
    <feMorphology in="a" operator="dilate" radius={r * 0.6} /><feGaussianBlur stdDeviation={r * 0.55} />
    <feComponentTransfer result="b"><feFuncA type="linear" slope={9} intercept={-2.2} /></feComponentTransfer>
    <feFlood floodColor={cor} /><feComposite in2="b" operator="in" result="c" /><feMerge><feMergeNode in="c" /><feMergeNode in="SourceGraphic" /></feMerge>
  </filter></svg>
);

const rasgo = (id: string, x0: number, x1: number, y0: number, y1: number, amp: number) => {  // retângulo de papel rasgado
  const P: string[] = [], N = 34, r = (k: string) => (random(id + k) - 0.5) * amp;
  for (let i = 0; i <= N; i++) P.push(`${x0 + ((x1 - x0) * i) / N},${y0 + r("a" + i)}`); for (let i = 0; i <= N; i++) P.push(`${x1 + r("b" + i)},${y0 + ((y1 - y0) * i) / N}`);
  for (let i = N; i >= 0; i--) P.push(`${x0 + ((x1 - x0) * i) / N},${y1 + r("c" + i)}`); for (let i = N; i >= 0; i--) P.push(`${x0 + r("d" + i)},${y0 + ((y1 - y0) * i) / N}`);
  return "M" + P.join("L") + "Z";
};
const ColagemV: React.FC<{ c: Colagem; de: number }> = ({ c, de }) => {
  const { fps } = useVideoConfig(); const t = useCurrentFrame() / fps; const { W, H, u } = useU(); const papel = c.papel ?? "#F6EBD6", tinta = c.tinta ?? "#2B2622";
  const cor = cl((t - de) / 0.8), N = 28, R = Math.hypot(W, H), cx = W / 2, cy = H * 0.5;   // o fundo nasce desbotado e ganha cor em ~0,8 s
  const raio = Array.from({ length: N }, (_, i) => { const a = (i / N) * 6.2832, b = ((i + 1) / N) * 6.2832; return <path key={i} fill={c.raios[i % c.raios.length]} d={`M${cx},${cy}L${cx + R * Math.cos(a)},${cy + R * Math.sin(a)}L${cx + R * Math.cos(b)},${cy + R * Math.sin(b)}Z`} />; });
  const larg = W > H ? 0.36 : 0.62;
  return (<AbsoluteFill style={{ background: papel, overflow: "hidden" }}>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g opacity={0.45 + 0.55 * cor}>{raio}</g>
      <path d={rasgo("e", W * 0.5 - (W * larg) / 2 - 7 * u, W * 0.5 + (W * larg) / 2 + 7 * u, -40, H * 1.1, 16 * u)} fill="#FFFDF6" transform={`rotate(3 ${cx} ${cy})`} />
      <path d={rasgo("p", W * 0.5 - (W * larg) / 2, W * 0.5 + (W * larg) / 2, -40, H * 1.1, 11 * u)} fill={papel} transform={`rotate(3 ${cx} ${cy})`} />
      <g fill="none" stroke={tinta} strokeWidth={2 * u} strokeLinecap="round" opacity={0.8}>
        {[[0.27, 0.1, 0], [0.74, 0.12, 40], [0.3, 0.62, 200], [0.72, 0.68, 120]].map(([x, y, r], i) => <g key={i} transform={`translate(${x * W} ${y * H}) rotate(${r}) scale(${u})`}>
          {i % 2 ? <path d="M0-16 4-5 16-4 7 4 10 16 0 9-10 16-7 4-16-4-4-5Z" /> : <path d="M-30 6C-16-16 12-18 26 0M26 0 14-3M26 0 25-13" />}</g>)}
      </g>
    </svg>
    {[...c.itens.filter((x) => !x.frente), null, ...c.itens.filter((x) => x.frente)].map((it, i) => {
      if (!it) return <svg key={i} width={W} height={H} style={{ position: "absolute", inset: 0 }}><path d={rasgo("f", -40, W + 40, H * 0.855, H * 1.2, 16 * u)} fill="#FFFDF6" /><path d={rasgo("g", -40, W + 40, H * 0.868, H * 1.2, 12 * u)} fill={c.raios[0]} /></svg>;
      if (t < it.at - 0.001) return null; const p = cub((t - it.at) / 0.42), q = cub((t - it.at - 1 / fps) / 0.42);
      const d = { esq: [-1, 0.15], dir: [1, -0.1], cima: [0.2, -1], baixo: [0, 1] }[it.de ?? "baixo"], w = it.w * W, borr = Math.max(0, p - q) * 90 * u;
      const st: React.CSSProperties = { position: "absolute", left: it.x * W, top: it.y * H, width: w, transform: `translate(-50%,-50%) translate(${d[0] * (1 - p) * W * 0.6}px,${d[1] * (1 - p) * H * 0.75}px) rotate(${(it.giro ?? 0) + (1 - p) * (it.gira ?? 25)}deg)`,
        filter: `${it.adesivo !== false && !it.foto ? `url(#adesivo) ` : ""}drop-shadow(${3 * u}px ${5 * u}px ${5 * u}px rgba(30,20,10,.38))${borr > 0.4 ? ` blur(${borr.toFixed(1)}px)` : ""}` };
      return <Img key={i} src={staticFile(it.src)} style={{ ...st, ...(it.foto ? { border: `${8 * u}px solid #FFFDF6`, boxSizing: "border-box" } : {}) }} />;
    })}
    <Borda id="adesivo" cor="#FFFDF6" r={5 * u} />
  </AbsoluteFill>);
};

const CenaV: React.FC<{ c: Cena }> = ({ c }) => {
  const { fps } = useVideoConfig(); const f = useCurrentFrame(), t = f / fps; const { W, H, u } = useU();
  const on = t >= (c.efeitoEm ?? c.de) - 0.001, id = `p${Math.round(c.de * 1000)}`; const luz = c.brilho ?? 1;
  const atras = c.textos?.filter((b) => b.atras) ?? [], frente = c.textos?.filter((b) => !b.atras) ?? [];
  const pb = on ? c.fundoPB ?? 0 : 0;
  return (<AbsoluteFill style={{ background: c.cor ?? "#000", overflow: "hidden" }}>
    {c.colagem && <ColagemV c={c.colagem} de={c.de} />}
    {c.midia && <Foto m={c.midia} de={c.de} estilo={{ filter: `brightness(${luz * (1 - 0.3 * pb)}) saturate(${1.08 * (1 - pb)}) contrast(1.05)` }} />}
    {(c.vinheta ?? (c.midia ? 0.5 : 0)) > 0 && <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 75% at 50% 50%, transparent 55%, rgba(0,0,0,${c.vinheta ?? 0.5}) 115%)` }} />}
    {atras.map((b, i) => <Letras key={i} b={b} fim={c.ate} />)}
    {c.recorte && c.midia && (atras.length > 0 || on) && <>
      {on && c.contornoPessoa && <Borda id={id} cor={c.contornoPessoa} r={(c.espPessoa ?? 5) * u} />}
      <AbsoluteFill style={{ filter: on && c.contornoPessoa ? `url(#${id})` : undefined }}><Foto m={c.midia} src={c.recorte} de={c.de} transp estilo={{ filter: `brightness(${luz}) saturate(1.08) contrast(1.05)` }} /></AbsoluteFill></>}
    {frente.map((b, i) => <Letras key={i} b={b} fim={c.ate} />)}
    {c.cartao && t >= c.cartao.at && <Img src={staticFile(c.cartao.src)} style={{ position: "absolute", left: W / 2, top: H / 2, width: W * (c.cartao.w ?? 0.54), transform: `translate(-50%,-50%) scale(${1 + (c.cartao.cresce ?? 0.045) * (t - c.cartao.at)})`, boxShadow: `0 ${6 * u}px ${22 * u}px rgba(0,0,0,.35)` }} />}
  </AbsoluteFill>);
};

const Leg: React.FC<{ l: Legenda; y: number }> = ({ l, y }) => { const { W, H, u } = useU(); return (
  <div style={{ position: "absolute", left: W * 0.06, right: W * 0.06, top: y * H, transform: "translateY(-50%)", textAlign: "center", fontFamily: "Open Sans", fontWeight: 600, fontSize: (H > W ? 33 : 24.5) * u, lineHeight: 1.25, color: "#FFF", textWrap: "balance" as any, textShadow: `${1.5 * u}px ${1.5 * u}px ${2.5 * u}px rgba(0,0,0,.75), 0 0 ${7 * u}px rgba(0,0,0,.3)` }}>{l.t}</div>); };

const volEm = (v: number | [number, number][], t: number) => {
  if (typeof v === "number") return v; const i = v.findIndex((p) => p[0] > t); if (i <= 0) return v[i < 0 ? v.length - 1 : 0][1];
  const [a, b] = [v[i - 1], v[i]]; return a[1] + (b[1] - a[1]) * ((t - a[0]) / (b[0] - a[0]));
};
export const Letreiro: React.FC<{ roteiro: RoteiroLetreiro }> = ({ roteiro: r }) => {
  const [h] = React.useState(() => delayRender("fontes")); React.useEffect(() => { letreiroFonts.then(() => continueRender(h)); }, [h]);
  const [ok, setOk] = React.useState(false); React.useEffect(() => { letreiroFonts.then(() => setOk(true)); }, []);
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const q = (s: number) => Math.round(s * fps);
  const c = r.cenas.find((x) => f >= q(x.de) && f < q(x.ate)), l = r.legendas?.find((x) => f >= q(x.at) && f < q(x.ate));
  if (!ok) return null;
  return (<AbsoluteFill style={{ background: "#000" }}>
    {c && <CenaV key={c.de} c={c} />}{l && <Leg l={l} y={r.legendaY ?? (r.formato === "9:16" ? 0.76 : 0.805)} />}
    {r.audio && <Audio src={staticFile(r.audio)} volume={r.audioVol ?? 1} />}
    {r.musica?.map((m, i) => { const n = q(m.ate) - q(m.de), fd = q(m.fade ?? 0.08) || 1; return <Sequence key={"m" + i} from={q(m.de)} durationInFrames={n}><Audio src={staticFile(m.src)} startFrom={q(m.ini ?? 0)} volume={(k) => volEm(m.vol ?? 0.3, m.de + k / fps) * cl((n - k) / fd)} /></Sequence>; })}
    {r.sfx?.map((s, i) => <Sequence key={i} from={q(s.at)}><Audio src={staticFile(s.src)} volume={s.vol ?? 0.5} /></Sequence>)}
  </AbsoluteFill>);
};
