// Estilo tipografia-cinetica: suíço branco/vermelho, serifa pixelada, contador, recorte P&B com retícula. Manual: styles/tipografia-cinetica/STYLE.md
import React from "react";
import { AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";

const VERM = "#F64B2E", PRETO = "#111111", CINZA = "#6F6F6F", PAPEL = "#F4F4F4";
const ff = (family: string, file: string, weight = "400") => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const cineticaFonts = Promise.all([
  ff("Suica", "Archivo-300.ttf", "300"), ff("Suica", "Archivo-500.ttf", "500"), ff("SuicaForte", "TeXGyreHeros-700.otf", "700"),
  ff("SerifaCinetica", "SerifaCinetica-500i.ttf"),
]);

type Fonte = "leve" | "media" | "negrito" | "serifa";
export type Texto = {
  t: string; de: number; ate?: number; x: number; y: number; tam: number;            // x,y = centro do texto, em px do vídeo final; de/ate em segundos do vídeo
  f?: Fonte; cor?: string; caixa?: boolean; pixel?: number;                          // pixel = lado do "pixel" da serifa (0 = lisa)
  entra?: "seco" | "varre" | "sobe" | "desfoca"; prof?: number;                      // prof = profundidade na saída do cartão (1 = anda junto)
};
type Base = { de: number; ate: number; entra?: "corte" | "negativo"; textos?: Texto[] };
export type Cena = Base & (
  | { tipo: "cartao"; src: string; ini?: number; foco?: string; escala?: number; dx?: number; dy?: number; pontos?: { x: number; y: number }; sai?: boolean }
  | { tipo: "numero"; inicio: number; fim: number; para: number; casas?: number; antes?: string; unidade?: string; tUnidade?: number; tam: number; y?: number; sai?: boolean }
  | { tipo: "palavras"; zoom?: [number, number]; linhaY?: number; linhaFim?: number }
  | { tipo: "recorte"; src: string; rec: string; ini?: number; video: { x: number; y: number; w: number; h: number }; painel: { x: number; y: number; w: number; h: number; r?: number }; gigante?: { t: string; tam: number; x: number; y: number }; zoom?: number; reticula?: number }
  | { tipo: "fala"; src: string; ini?: number; foco?: string; zoom?: [number, number]; escuro?: number }
  | { tipo: "preto" });
export type RoteiroCinetica = {
  dur: number; fps?: number; formato?: "9:16" | "16:9"; passo?: number; cor?: string; voz?: string; vozVol?: number; musica?: string; musicaVol?: number; musicaIni?: number;
  somAuto?: boolean; sfxVol?: number; sfx?: { t: number; src: string; vol?: number }[]; cenas: Cena[];
};

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const expo = Easing.out(Easing.exp);
const url = (s: string) => (/^https?:/.test(s) ? s : staticFile(s));
const Ctx = React.createContext({ q: 0, fps: 30, W: 1080, H: 1920, U: 1, cor: VERM });   // q = quadro já "em passo de 2"
const useC = () => React.useContext(Ctx);
const ip = (v: number, a: number[], b: number[], easing: (n: number) => number = (n) => n) => interpolate(v, a, b, { ...cl, easing });

const FONT: Record<Fonte, React.CSSProperties> = {
  leve: { fontFamily: "Suica", fontWeight: 300, letterSpacing: "-0.08em" }, media: { fontFamily: "Suica", fontWeight: 500, letterSpacing: "-0.05em" },
  negrito: { fontFamily: "SuicaForte", fontWeight: 700, letterSpacing: "-0.06em" }, serifa: { fontFamily: "SerifaCinetica", letterSpacing: 0 },   // o canvas herda o letterSpacing do CSS: o tracking é aplicado letra a letra em <Serifa>
};

// Serifa desenhada em baixa resolução, sem suavização, e ampliada: a borda em degrau da referência.
const Serifa: React.FC<{ t: string; tam: number; cor: string; pixel?: number }> = ({ t, tam, cor, pixel = 0 }) => {
  const ref = React.useRef<HTMLCanvasElement>(null); const p = pixel || 0.5, s = tam / p, tr = -0.08 * s;
  const larg = React.useMemo(() => {
    const c = document.createElement("canvas").getContext("2d")!; c.font = `${s}px SerifaCinetica`; return c.measureText(t).width + tr * (t.length - 1);
  }, [t, s, tr]);
  const mx = Math.ceil(s * 0.22), w = Math.ceil(larg) + mx * 2, h = Math.ceil(s * 1.3);
  React.useLayoutEffect(() => {
    const c = ref.current!.getContext("2d", { willReadFrequently: true })!; c.clearRect(0, 0, w, h); c.save(); c.font = `${s}px SerifaCinetica`; c.fillStyle = cor;
    c.transform(1, 0, -0.06, 1, 0.06 * s, 0); let x = mx;
    for (let i = 0; i < t.length; i++) { c.fillText(t[i], x, s); x += c.measureText(t.slice(i, i + 2)).width - (t[i + 1] ? c.measureText(t[i + 1]).width : 0) + tr; }
    c.restore();
    if (pixel) { const d = c.getImageData(0, 0, w, h); for (let i = 3; i < d.data.length; i += 4) d.data[i] = d.data[i] > 120 ? 255 : 0; c.putImageData(d, 0, 0); }
  }, [t, s, cor, w, h, mx, pixel, tr]);
  return <canvas ref={ref} width={w} height={h} style={{ width: w * p, height: h * p, margin: `${-tam * 0.12}px ${-mx * p}px ${-tam * 0.1}px`, imageRendering: pixel ? "pixelated" : "auto", display: "block" }} />;
};

const Txt: React.FC<{ o: Texto; desl?: number; esc?: number; origem?: [number, number]; sombra?: boolean; padrao: string }> = ({ o, desl = 0, esc = 1, origem, sombra, padrao }) => {
  const { q, fps, cor } = useC(); const at = Math.round(o.de * fps), k = q - at + (at % 2);
  if (q < at - 1 || (o.ate !== undefined && q >= Math.round(o.ate * fps) - 1)) return null;
  const f = o.f ?? "leve", c = o.cor === "verm" ? cor : o.cor ?? (f === "serifa" ? cor : padrao), en = o.entra ?? "seco"; let x = 0, y = 0, op = 1, bl = 0;
  if (en === "sobe") { op = ip(k, [0, 6], [0.5, 1]); y = ip(k, [0, 6], [o.tam * 0.12, 0], expo); }
  if (en === "desfoca") { op = ip(k, [0, 6], [0.65, 1]); bl = ip(k, [0, 6], [o.tam * 0.09, 0]); x = ip(k, [0, 6], [o.tam * 0.8, 0], expo); }
  const [ox, oy] = origem ?? [o.x, o.y], px = ox + (o.x - ox) * esc + desl * (o.prof ?? 1), py = oy + (o.y - oy) * esc;
  const dentro = f === "serifa" ? <Serifa t={o.t} tam={o.tam} cor={c} pixel={o.pixel ?? 0} />
    : en === "varre" ? [...o.t].map((l, i) => <span key={i} style={{ opacity: ip(k - i * 1.2, [-2, 12], [0.12, 1]) }}>{l}</span>) : o.t;
  return (
    <div style={{ position: "absolute", left: px + x, top: py + y, transform: `translate(-50%,-50%) scale(${esc})`, whiteSpace: "pre", lineHeight: 1, fontSize: o.tam, color: c, opacity: op,
      filter: bl ? `blur(${bl}px)` : undefined, textShadow: sombra && f !== "serifa" ? "0 2px 14px rgba(0,0,0,.35)" : undefined, ...FONT[f],
      ...(o.caixa ? { background: "#fff", padding: `${o.tam * 0.03}px ${o.tam * 0.07}px` } : {}) }}>{dentro}</div>
  );
};

const Video: React.FC<{ src: string; ini?: number; foco?: string; style?: React.CSSProperties; alfa?: boolean }> = ({ src, ini = 0, foco, style, alfa }) => {
  const { fps } = useC(); return <OffthreadVideo muted transparent={alfa} src={url(src)} startFrom={Math.round(ini * fps)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: foco, ...style }} />;
};

// Raios de pontinhos em perspectiva, saindo de trás do texto (só no 1º segundo).
const Pontos: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => {
  const { U, W, H } = useC(); const op = ip(k, [0, 10, 28], [0.95, 0.6, 0]); if (!op) return null; const giro = k * 0.6, achata = ip(k, [0, 22], [0.55, 0.12], expo), it = [];
  for (let r = 0; r < 14; r++) { const a = ((r * 360) / 14 + giro) * Math.PI / 180;
    for (let n = 0; n < 26; n++) { const d = (90 + 9 * n + n * n * 1.5) * U; it.push(<circle key={`${r}-${n}`} cx={x + Math.cos(a) * d * 1.3} cy={y + Math.sin(a) * d * achata} r={(0.7 + n * 0.085 * Math.max(0, Math.sin(a) + 0.35)) * U} fill="#fff" />); } }
  return <svg width={W} height={H} style={{ position: "absolute", opacity: op }}>{it}</svg>;
};

const Cartao: React.FC<{ c: Extract<Cena, { tipo: "cartao" }> }> = ({ c }) => {
  const { q, fps, W, H, U } = useC(); const a = Math.round(c.de * fps), k = q - a, zf = c.escala ?? 0.736, s = fps / 25;
  const z = ip(k, [5 * s, 53 * s], [1, zf], expo), p = (z - 1) / (zf - 1 || 1), dx = (c.dx ?? 0.058 * W) * p, dy = (c.dy ?? 0) * p;
  const fim = Math.round(c.ate * fps), sd = c.sai === false ? 0 : ip(q, [fim - 12 * s, fim], [0, -1.15 * W], Easing.in(Easing.cubic));
  const ez = (z / zf) ** 1.9;                                                        // o texto está mais perto da câmera: encolhe mais que o cartão
  return (<AbsoluteFill style={{ background: "#fff" }}>
    <div style={{ position: "absolute", inset: 0, transform: `translate(${dx + sd}px,${dy}px) scale(${z})`, borderRadius: (10 * U * p) / z, overflow: "hidden" }}>
      <Video src={c.src} ini={c.ini} foco={c.foco} /></div>
    {c.pontos && <Pontos {...c.pontos} k={k / s} />}
    {c.textos?.map((o, i) => <Txt key={i} o={o} esc={ez} origem={[W / 2 + dx, H / 2 + dy]} desl={sd} padrao="#fff" />)}
  </AbsoluteFill>);
};

const Grade: React.FC<{ op: number; vx: number; cx: number }> = ({ op, vx, cx }) => {
  const { U, W, H } = useC(); const hy = 72 * U, l = []; if (op <= 0) return null;
  for (let y = (H / 2) % hy; y < H; y += hy) l.push(<rect key={`h${y}`} x={0} y={y} width={W} height={1.6 * U} />);
  for (let n = -12; n <= 12; n++) { const x = cx + n * vx; if (x > -4 && x < W) l.push(<rect key={`v${n}`} x={x} y={0} width={1.6 * U} height={H} />); }
  return <svg width={W} height={H} style={{ position: "absolute", opacity: op }} fill="#DADADA">{l}</svg>;
};
const Linha: React.FC<{ x0: number; x1: number; y: number; traco?: number }> = ({ x0, x1, y, traco = 0 }) => {
  const { U, cor, W, H } = useC(); return <svg width={W} height={H} style={{ position: "absolute" }}><line x1={x1} x2={x0} y1={y} y2={y} stroke={cor} strokeWidth={1.7 * U} strokeOpacity={0.75} strokeDasharray={traco ? `${traco * U} ${Math.min(5, traco / 4) * U}` : undefined} /></svg>;
};

const Numero: React.FC<{ c: Extract<Cena, { tipo: "numero" }> }> = ({ c }) => {
  const { q, fps, W, H, U, cor } = useC(); const a = Math.round(c.de * fps), k = q - a, s = fps / 25, fimC = Math.round(c.para * fps), D = fimC - a, fim = Math.round(c.ate * fps), y = c.y ?? H / 2;
  const pr = Math.min(1, k / D), v = k >= D ? c.fim : c.fim - (c.fim - c.inicio) * Math.exp(-5.2 * pr) * (1 - pr ** 6), cs = c.casas ?? 0;
  const txt = (c.antes ?? "") + v.toLocaleString("pt-BR", { minimumFractionDigits: cs, maximumFractionDigits: cs });
  const entra = ip(k, [0, 12 * s], [W * 0.75, 0], expo), sai = c.sai === false ? 0 : ip(q, [fim - 18 * s, fim], [0, -1.1 * W], Easing.in(Easing.cubic));
  const zm = ip(pr, [0, 0.45, 0.6, 0.92], [0.5, 0.45, 0.46, 1], Easing.inOut(Easing.sin)), op = ip(pr, [0.35, 0.6], [0, 1]) * ip(q, [fim - 10 * s, fim - 2 * s], [1, 0]);
  const vx = ip(q, [a + D * 0.4, a + D * 0.95, fimC + 6 * s, fim], [325 * U, 142 * U, 200 * U, 560 * U], Easing.inOut(Easing.quad)), cx = W / 2 + entra + sai, meia = c.tam * zm * txt.length * 0.21;
  const tu = Math.round((c.tUnidade ?? c.para) * fps), ku = q - tu;
  return (<AbsoluteFill style={{ background: "#fff" }}>
    <Grade op={op} vx={vx} cx={W * 0.44} />
    {pr > 0.4 && <Linha x0={cx + meia + 26 * U + ip(pr, [0.4, 1], [W * 0.2, 0], expo)} x1={W + 10} y={y + 6 * U} traco={ip(q, [fim - 18 * s, fim], [4, 22])} />}
    <div style={{ position: "absolute", left: cx, top: y, transform: `translate(-50%,-50%) scale(${zm})` }}><Serifa t={txt} tam={c.tam} cor={cor} pixel={2.2 * U / zm} /></div>
    {c.unidade && ku >= 0 && <div style={{ position: "absolute", left: cx + meia, top: y + c.tam * zm * 0.42, transform: "translateX(-100%)", fontSize: c.tam * 0.33, lineHeight: 1, color: PRETO, whiteSpace: "pre", ...FONT.leve }}>
      {[...c.unidade].map((l, i) => <span key={i} style={{ opacity: ip(ku - i * 0.8, [-2, 9], [0.15, 1]) }}>{l}</span>)}</div>}
    {c.textos?.map((o, i) => <Txt key={i} o={o} desl={sai} padrao={PRETO} />)}
  </AbsoluteFill>);
};

const Palavras: React.FC<{ c: Extract<Cena, { tipo: "palavras" }> }> = ({ c }) => {
  const { q, fps, W, H } = useC(); const k = q - Math.round(c.de * fps), D = (c.ate - c.de) * fps, s = fps / 25, [z0, z1] = c.zoom ?? [1.5, 1];
  const pilha = c.textos?.find((o) => !o.ate), kp = Math.min(D - 2, ((pilha?.de ?? c.de) - c.de) * fps);   // o zoom só começa quando a pilha começa
  const z = ip(k, [kp, D], [z0, z1], Easing.out(Easing.quad)), deriva = ip(k, [0, 12 * s], [W * 0.16, 0], expo);
  const t1 = Math.max(4, ((c.textos?.[0]?.de ?? c.de + 0.4) - c.de) * fps);           // a linha recua antes de a 1ª palavra entrar
  const x1 = ip(k, [0, t1, D * 0.4, D], [W, W * 0.2, W * 0.06, W * (c.linhaFim ?? (W > H ? 0.235 : 0.12))], Easing.out(Easing.quad));
  return (<AbsoluteFill style={{ background: "#fff" }}>
    <Linha x0={-W * 0.02 - ((k * 3) % 40)} x1={x1} y={(c.linhaY ?? H / 2) + 6} traco={ip(k, [0, D * 0.6, D * 0.61], [30, 90, 0])} />
    {c.textos?.map((o, i) => <Txt key={i} o={o} esc={o.ate ? 1 : z} origem={[W / 2, H / 2]} desl={o.ate ? deriva : 0} padrao={CINZA} />)}
  </AbsoluteFill>);
};

const Recorte: React.FC<{ c: Extract<Cena, { tipo: "recorte" }> }> = ({ c }) => {
  const { q, fps, H, U, cor } = useC(); const k = q - Math.round(c.de * fps), s = fps / 25, z = ip(k, [0, 38 * s], [c.zoom ?? 1.6, 1], Easing.out(Easing.poly(4))) * ip(k, [38 * s, 200 * s], [1, 0.96]);
  const { video: v, painel: p, gigante: g } = c, caixa: React.CSSProperties = { position: "absolute", left: v.x, top: v.y, width: v.w, height: v.h }, r = (c.reticula ?? 4) * U;
  return (<AbsoluteFill style={{ background: PAPEL }}><AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `50% ${((p.y + p.h / 2) / H) * 100}%` }}>
    {g && <div style={{ position: "absolute", left: g.x, top: g.y, transform: "translate(-50%,-50%)", opacity: ip(k, [4 * s, 22 * s], [0.45, 1]) }}><Serifa t={g.t} tam={g.tam} cor={cor} /></div>}
    <div style={{ position: "absolute", left: p.x, top: p.y, width: p.w, height: p.h, borderRadius: p.r ?? 52 * U, overflow: "hidden", ...({ cornerShape: "squircle" } as object) }}>
      <div style={{ position: "absolute", inset: 0, isolation: "isolate", filter: "grayscale(1) contrast(3.2) brightness(.62)" }}>
        <div style={{ ...caixa, left: v.x - p.x, top: v.y - p.y, filter: "brightness(1.15) contrast(.75)" }}><Video src={c.src} ini={c.ini} /></div>
        <div style={{ position: "absolute", inset: 0, mixBlendMode: "hard-light", opacity: 0.55, backgroundImage: "radial-gradient(circle at 50% 50%, #fff 0%, #808080 45%, #000 100%), radial-gradient(circle at 50% 50%, #fff 0%, #808080 45%, #000 100%)", backgroundSize: `${r}px ${r}px`, backgroundPosition: `0 0, ${r / 2}px ${r / 2}px`, backgroundBlendMode: "lighten" }} />
      </div></div>
    <div style={{ ...caixa, filter: "grayscale(1) contrast(1.25) brightness(.74)" }}><Video src={c.rec} ini={c.ini} alfa /></div>
    {c.textos?.map((o, i) => { const g = o.f !== "serifa" && !o.cor ? Math.round(ip(q - o.de * fps, [0, 20 * s], [150, 20])) : 0; return <Txt key={i} o={g ? { ...o, cor: `rgb(${g},${g},${g})` } : o} padrao={PRETO} />; })}
  </AbsoluteFill></AbsoluteFill>);
};

const Fala: React.FC<{ c: Extract<Cena, { tipo: "fala" }> }> = ({ c }) => {
  const f = useCurrentFrame(), { fps } = useC(), k = f, [a, b] = c.zoom ?? [1, 1.06];
  return (<AbsoluteFill><AbsoluteFill style={{ transform: `scale(${ip(k, [0, (c.ate - c.de) * fps], [a, b])})` }}><Video src={c.src} ini={c.ini} foco={c.foco} /></AbsoluteFill>
    <AbsoluteFill style={{ background: `rgba(0,0,0,${c.escuro ?? 0.12})` }} />
    {c.textos?.map((o, i) => <Txt key={i} o={{ f: "media", ...o }} sombra padrao="#fff" />)}</AbsoluteFill>);
};

const NEG = ["invert(1) brightness(.5)", "brightness(1.7) contrast(.6)", "invert(1)"];                        // 3 quadros medidos em 0,04–0,12 s e 8,32–8,40 s
const CenaV: React.FC<{ c: Cena }> = ({ c }) => {
  const f = useCurrentFrame();
  const corpo = c.tipo === "cartao" ? <Cartao c={c} /> : c.tipo === "numero" ? <Numero c={c} /> : c.tipo === "palavras" ? <Palavras c={c} /> : c.tipo === "recorte" ? <Recorte c={c} /> : c.tipo === "fala" ? <Fala c={c} /> : null;
  return <AbsoluteFill style={{ background: "#000", filter: c.entra === "negativo" ? NEG[f] : undefined }}>{corpo}</AbsoluteFill>;
};

const sons = (r: RoteiroCinetica, fps: number) => {                                    // o som sai do próprio roteiro: nunca desencontra
  const l: { t: number; src: string; vol: number }[] = [], p = (t: number, src: string, vol: number) => l.push({ t, src: `sons/${src}.mp3`, vol });
  for (const c of r.cenas) {
    if (c.entra === "negativo") p(c.de, "impacto", 0.75);
    if (c.tipo === "cartao" && c.sai !== false) p(c.ate - 0.45, "whoosh", 0.55);
    if (c.tipo === "numero") { const n = Math.floor((c.para - c.de) * fps * 0.85 / 3); for (let i = 1; i < n; i++) p(c.de + (i * 3) / fps, "click", 0.22); p(c.para, "click", 0.7); if (c.sai !== false) p(c.ate - 0.6, "whoosh", 0.55); }
    if (c.tipo === "palavras") c.textos?.forEach((o) => p(o.de, "click", 0.5));
    if (c.tipo === "preto") p(c.de, "click", 0.8);
  } return l;
};

export const Cinetica: React.FC<{ roteiro: RoteiroCinetica }> = ({ roteiro: r }) => {
  const f = useCurrentFrame(), { fps, width: W, height: H } = useVideoConfig(), passo = r.passo ?? 2, q = Math.floor(f / passo) * passo;
  const val = { q, fps, W, H, U: Math.min(W, H) / 720, cor: r.cor ?? VERM }, g = r.sfxVol ?? 1;
  return (<Ctx.Provider value={val}><AbsoluteFill style={{ background: "#000" }}>
    {r.cenas.map((c, i) => <Sequence key={i} from={Math.round(c.de * fps)} durationInFrames={Math.round(c.ate * fps) - Math.round(c.de * fps)}><CenaV c={c} /></Sequence>)}
    {r.voz && <Audio src={url(r.voz)} volume={r.vozVol ?? 1} />}
    {r.musica && <Audio src={url(r.musica)} startFrom={Math.round((r.musicaIni ?? 0) * fps)} volume={r.musicaVol ?? 0.5} />}
    {[...(r.somAuto === false ? [] : sons(r, fps)), ...(r.sfx ?? [])].map((s, i) => <Sequence key={i} from={Math.max(0, Math.round(s.t * fps))}><Audio src={url(s.src)} volume={(s.vol ?? 0.6) * g} /></Sequence>)}
  </AbsoluteFill></Ctx.Provider>);
};
