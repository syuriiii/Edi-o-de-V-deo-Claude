import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
// ============================================================
// Estilo "arquivo-ensaio" — medido no Reel DhDnRoxxzit (ver styles/arquivo-ensaio/STYLE.md)
// Ensaio narrado: arquivo cortado a cada ~0,6 s, legenda minúscula no centro, motion na palavra-chave.
// Tudo vem de um roteiro JSON. Serve em 16:9 e 9:16: medidas em px de um quadro com lado menor = 1080.
// ============================================================
const F = (family: string, file: string, weight: string) => loadFont({ family, url: staticFile(`fonts/${file}`), weight });
export const arquivoFonts = Promise.all([
  F("Heros", "TeXGyreHeros-400.otf", "400"), F("Heros", "TeXGyreHeros-700.otf", "700"), F("HerosCn", "TeXGyreHerosCn-700.otf", "700"),
  F("JetBrains Mono", "JetBrainsMono-700.ttf", "700"), F("Manuscrita", "NothingYouCouldDo-400.ttf", "400"), F("Garamond", "EBGaramond-400.ttf", "400"),
]);
export const COR = { vermelho: "#EB0406", ciano: "#12F5E6", tinta: "#1B1B1E", branco: "#FFFDFF", papel: "#E6E0D3", azul: "#1B56AB", marca: "#A99A1C" };

export type Midia = { src: string; ini?: number; vel?: number; x?: number; y?: number; zoom?: number; anda?: number; pb?: boolean; giro?: number };
export type Texto = {
  t: string; at: number; ate?: number; estilo: "legenda" | "numero" | "cond" | "caixa" | "serif" | "mono" | "espacado" | "manuscrita";
  x?: number; y?: number; size?: number; cor?: string; ancora?: "meio" | "esq"; modo?: "seco" | "letras" | "digitado" | "embaralha" | "foco"; atras?: boolean;
};
export type Fundo =
  | ({ tipo: "midia" } & Midia)
  | { tipo: "rajada"; srcs: Midia[]; cada?: number }
  | { tipo: "liso"; cor?: string }
  | { tipo: "digita"; t: string; at: number; ate: number; cor?: "branco" | "vermelho"; size?: number }
  | { tipo: "tiras"; fundo: Midia; tiras: (Midia & { at: number; px: number; py: number; w: number; h: number })[] }
  | { tipo: "jornal"; foto: Midia; manchete: string; sub?: string; colunas?: string; olho?: string; jornal?: string }
  | { tipo: "mural"; itens: { src?: string; nome: string; px: number; py: number; giro?: number; at: number; nota?: string; recorte?: boolean }[] }
  | { tipo: "trio"; itens: { src: string; nome: string; px: number; py: number; h: number; cor?: string }[]; foco: { i: number; at: number; zoom?: number }[]; nomes?: number[] }
  | { tipo: "manchete"; veiculo: string; linhas: { t: string; marca?: boolean }[]; at: number; ate: number; corpo?: string }
  | { tipo: "colagem"; centro: Midia; lados: (Midia & { px: number; py: number; w: number; h: number })[]; claro?: boolean }
  | { tipo: "recortes"; cor?: string; planta?: string; pessoas: { src: string; nome?: string; px: number; h: number; at: number; tras?: boolean }[] }
  | { tipo: "retrato"; src: string; h?: number; cor?: string }
  | { tipo: "tv"; midia: Midia }
  | { tipo: "terminal"; linhas: { t: string; at: number; size?: number }[] };
export type Cena = {
  de: number; ate: number; fundo: Fundo; textos?: Texto[];
  entra?: "corte" | "mosaico" | "mosaico-centro" | "foco" | "ciano" | "faixas"; sai?: "corte" | "foco";
  neg?: { at: number; q?: number }[];                                                   // quadro(s) em negativo
  ret?: { at: number; q?: number; x: number; y: number; w: number; h: number }[];       // retângulo que inverte só um pedaço
  acabamento?: "foto" | "claro" | "nenhum";
};
export type Legenda = { t: string; at: number; ate: number; cor?: string };
export type Roteiro = {
  dur: number; formato?: "16:9" | "9:16"; fps?: number; audio?: string; audioVol?: number; musica?: string; musicaIni?: number; musicaVol?: number;
  paleta?: Partial<typeof COR>;      // troca a cor de destaque (hex de 6 dígitos); vermelho/ciano = destaque e o negativo dele
  direcao?: { tema: string; tom: string; ideia: string };   // não aparece no vídeo: conferir_arquivo.py cobra
  sfx?: { src: string; at: number; vol?: number }[]; cenas: Cena[]; legendas?: Legenda[]; legendaY?: number;
};

const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const out3 = (v: number) => 1 - Math.pow(1 - cl(v), 3);
const Ctx = React.createContext({ t: 0, k: 0, de: 0, dur: 1, W: 1920, H: 1080, fps: 25 }); // t = tempo do vídeo; k = quadro da cena
const useC = () => React.useContext(Ctx);
const ehVideo = (s: string) => /\.(mp4|mov|webm)$/i.test(s);

// ---------- mídia: zoom que nunca para (entra rápido, assenta, segue devagar)
const M: React.FC<{ m: Midia; w?: number | string; h?: number | string; sem?: boolean; desde?: number }> = ({ m, w = "100%", h = "100%", sem, desde }) => {
  const { t, de, fps } = useC(); const u = Math.max(0, t - (desde ?? de));
  const esc = (m.zoom ?? 1) * (sem ? 1 : 1 + 0.05 * Math.exp(-u / 0.12) + (m.anda ?? 0.045) * u);
  const est: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(m.x ?? 0.5) * 100}% ${(m.y ?? 0.5) * 100}%`, display: "block",
    transform: `scale(${esc}) rotate(${m.giro ?? 0}deg)`, transformOrigin: `${(m.x ?? 0.5) * 100}% ${(m.y ?? 0.5) * 100}%`, filter: m.pb ? "grayscale(1) contrast(1.12)" : undefined };
  return <div style={{ width: w, height: h, overflow: "hidden", position: "relative" }}>
    {ehVideo(m.src) ? <OffthreadVideo muted src={staticFile(m.src)} startFrom={Math.round((m.ini ?? 0) * fps)} playbackRate={m.vel ?? 1} style={est} /> : <Img src={staticFile(m.src)} style={est} />}
  </div>;
};

let cv: CanvasRenderingContext2D | null = null;
const mede = (s: string, size: number, fam = "400 Heros") => { cv ??= document.createElement("canvas").getContext("2d")!; const [w, f] = fam.split(" "); cv.font = `${w} ${size}px ${f}`; return cv.measureText(s).width; };
// ---------- textos
const GL = "ABCDEFGHKMNPRSTUVXYZ0123456789";
const T: React.FC<{ x: Texto }> = ({ x }) => {
  const { t, W, H, fps } = useC(); const q = Math.round((t - x.at) * fps);
  if (q < 0 || (x.ate != null && t >= x.ate - 1e-6)) return null;
  const e = {
    legenda: { fontFamily: "Heros", tr: -0.09, size: 74, cor: COR.branco, traco: 0.024 }, numero: { fontFamily: "Heros", tr: -0.075, size: 311, cor: COR.branco, traco: 0.03 },
    cond: { fontFamily: "HerosCn", tr: -0.065, size: 262, get cor() { return COR.vermelho; }, traco: 0 }, caixa: { fontFamily: "HerosCn", tr: -0.045, size: 128, cor: "#FFF3F0", traco: 0 },
    serif: { fontFamily: "Garamond", tr: -0.055, size: 236, cor: COR.branco, traco: 0.006 }, mono: { fontFamily: "JetBrains Mono", tr: -0.1, size: 96, cor: "#F2F0DF", traco: 0 },
    espacado: { fontFamily: "HerosCn", tr: 0, size: 150, cor: COR.tinta, traco: 0 }, manuscrita: { fontFamily: "Manuscrita", tr: -0.03, size: 120, cor: COR.branco, traco: 0.02 },
  }[x.estilo];
  // cabe sempre no quadro (margem de 4%): encolhe se for largo e puxa para dentro se encostar na borda
  const fam = `${e.fontFamily === "HerosCn" || x.estilo === "mono" ? 700 : 400} ${e.fontFamily === "JetBrains Mono" ? "monospace" : e.fontFamily}`;
  const larg = W ? (mede(x.t, 1000, fam) / 1000 + (x.estilo === "espacado" ? 0.44 : e.tr) * x.t.length) * (x.estilo === "serif" ? 0.8 : 1) + (x.estilo === "caixa" ? 0.17 : 0) : 0;
  const size = W ? Math.min(x.size ?? e.size, (W * 0.92) / Math.max(0.1, larg)) : x.size ?? e.size, px = larg * size, mg = W * 0.04;
  const cx = !W ? (x.x ?? 0.5) * W : x.ancora === "esq" ? cl((x.x ?? 0.5) * W, mg, W - mg - px) : cl((x.x ?? 0.5) * W, mg + px / 2, W - mg - px / 2), cor = x.cor ?? e.cor, modo = x.modo ?? (x.estilo === "mono" ? "embaralha" : x.estilo === "cond" ? "foco" : "seco");
  const tr = x.estilo === "espacado" ? 0.02 + 0.42 * out3(q / 9) : e.tr;                 // "WORTH": abre o espaço entre letras em ~9 quadros
  const n = x.t.length;
  let s = x.t;
  if (modo === "letras") s = x.t.slice(0, Math.min(n, 1 + q * 2));                        // 2 letras por quadro
  if (modo === "digitado") s = x.t.slice(0, Math.min(n, 1 + q)) + "_";                     // 1 letra por quadro, cursor "_"
  if (modo === "embaralha") s = [...x.t].slice(0, Math.min(n, 1 + q)).map((c, i) => (c === " " || q - i > 4 ? c : GL[Math.floor(random(`${x.t}${i}${q}`) * GL.length)])).join("");
  const borr = modo === "foco" ? 16 * Math.pow(1 - cl(q / 4), 1.5) : 0;
  const claro = x.estilo === "legenda" || x.estilo === "numero";
  return <div style={{ position: "absolute", left: cx, top: (x.y ?? 0.5) * H, transform: `translate(${x.ancora === "esq" ? "0" : "-50%"},-50%) ${x.estilo === "serif" ? "scaleX(.8)" : ""}`, whiteSpace: "pre", lineHeight: 0.86, textAlign: x.ancora === "esq" ? "left" : "center",
    fontFamily: e.fontFamily, fontWeight: e.fontFamily.startsWith("Heros") && e.fontFamily !== "Heros" || x.estilo === "mono" ? 700 : 400, fontSize: size, letterSpacing: `${tr}em`, marginRight: `${tr}em`, color: cor,
    WebkitTextStroke: e.traco ? `${e.traco * size}px ${cor}` : undefined, filter: borr > 0.3 ? `url(#borra-x) blur(${borr * 0.25}px)` : undefined,
    textShadow: x.estilo === "cond" && !x.cor ? `0 0 ${size * 0.07}px ${COR.vermelho}8C` : x.estilo === "mono" ? `0 0 ${size * 0.12}px ${cor}, 0 0 ${size * 0.4}px ${cor}` : claro && cor === COR.branco ? "0 1px 6px rgba(0,0,0,.55), 0 0 26px rgba(0,0,0,.45)" : undefined }}>
    {x.estilo === "caixa" ? <span style={{ background: COR.vermelho, padding: "0.03em 0.09em 0.0em 0.08em", display: "inline-block", lineHeight: 0.98, boxShadow: `0 0 26px ${COR.vermelho}59` }}>{s}</span> : s}</div>;
};

// ---------- texto digitado na "lente": letras do centro normais, as da borda esticam
const Digita: React.FC<{ f: Extract<Fundo, { tipo: "digita" }> }> = ({ f }) => {
  const { t, W, H, fps } = useC(); const verm = f.cor === "vermelho", R = W / 2, tr = -0.06;
  const passo = Math.max(0.5 / fps, (f.ate - f.at) / f.t.length);
  const larg = (s: string, z: number) => [...s].reduce((a, c) => a + mede(c, z) + tr * z, 0);
  const alvo = R * 0.74;                                                                  // meia largura máxima antes da lente
  const size = Math.min(f.size ?? 215, (f.size ?? 215) * (2 * alvo) / Math.max(1, larg(f.t, f.size ?? 215) + 40));
  const linha = (tt: number, op: number) => {
    const n = cl(Math.floor((tt - f.at) / passo) + 1, 0, f.t.length); const s = f.t.slice(0, n);
    const total = larg(s, size) + size * 0.12; let x = -total / 2;
    const g = (u: number) => u + 0.5 * Math.pow(Math.abs(u) / R, 3) * R * Math.sign(u);
    const les = [...s, "|"].map((c, i) => { const w = c === "|" ? size * 0.09 : mede(c, size); const a = g(x), b = g(x + w), m = (x + w / 2) / R; x += w + tr * size;
      if (c === " ") return null;
      const sx = (b - a) / w, sy = 1 + 0.55 * m * m;
      return c === "|" ? <div key={i} style={{ position: "absolute", left: R + a + size * 0.09, top: H / 2, width: Math.max(5, size * 0.055 * sx), height: size * 1.16 * sy, background: COR.tinta, transform: `translateY(-54%) skewX(${-9 * m}deg)`, borderRadius: size * 0.2 * m * m }} />
        : <span key={i} style={{ position: "absolute", left: R + a, top: H / 2, transformOrigin: "0 50%", transform: `translateY(-50%) scale(${sx},${sy}) skewY(${-3.2 * m}deg)`, fontFamily: "Heros", fontSize: size, lineHeight: 1, color: COR.tinta, WebkitTextStroke: `${size * 0.022}px ${COR.tinta}`, whiteSpace: "pre" }}>{c}</span>; });
    return <AbsoluteFill style={{ opacity: op }}>{les}</AbsoluteFill>;
  };
  const digitando = t < f.ate + 0.04;
  return <AbsoluteFill style={{ background: verm ? COR.vermelho : "#F3F1F4" }}>
    {verm && <AbsoluteFill style={{ background: "radial-gradient(60% 40% at 50% 0%, rgba(255,235,235,.85), rgba(255,120,130,.35) 55%, transparent 75%)" }} />}
    {digitando && linha(t - 1 / fps, 0.3)}{linha(t, digitando ? 0.82 : 0.96)}
    {/* cantos pretos redondos da lente + queda de luz: 250 no centro, 105 na borda */}
    <AbsoluteFill style={{ background: verm ? "radial-gradient(75% 90% at 50% 50%, transparent 40%, rgba(60,0,0,.55) 100%)" : "radial-gradient(circle farthest-side at 50% 50%, transparent 22%, rgba(15,13,18,.30) 58%, rgba(15,13,18,.57) 100%)" }} />
    <AbsoluteFill style={{ background: W > H ? "radial-gradient(54% 104% at 50% 50%, transparent 91%, #000 104%)" : "radial-gradient(104% 54% at 50% 50%, transparent 91%, #000 104%)" }} />
  </AbsoluteFill>;
};

const Jornal: React.FC<{ f: Extract<Fundo, { tipo: "jornal" }> }> = ({ f }) => {
  const { t, de, W, H } = useC(); const u = t - de, col = (f.colunas ?? "") + " ";
  const L = Math.max(W, 1500) * 1.12, fw = L * 0.56, e = 0.93 + 0.16 * Math.exp(-u / 0.13) - 0.02 * u;
  const P: React.CSSProperties = { fontFamily: "Garamond", color: "#2b2926", fontSize: 27, lineHeight: 1.08, textAlign: "justify", overflow: "hidden" };
  return <AbsoluteFill style={{ background: COR.papel, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: W / 2, top: H * (W > H ? 0.07 : 0.2), width: L, transformOrigin: "50% 30%", transform: `translate(-50%,0) scale(${e}) rotate(${-0.8 + 0.4 * u}deg) translate(${-22 * u}px,${14 * u}px)`, filter: `blur(${10 * Math.exp(-u / 0.07)}px)` }}>
      {f.jornal && <div style={{ fontFamily: "Garamond", fontSize: 40, textAlign: "center", borderBottom: "3px solid #2b2926", marginBottom: 12, color: "#2b2926" }}>{f.jornal}</div>}
      <div style={{ fontFamily: "HerosCn", fontWeight: 700, fontSize: Math.min(230, Math.min(L * 0.98, W * 0.96) / (mede(f.manchete, 1000, "700 HerosCn") / 1000)), lineHeight: 0.92, letterSpacing: "-.01em", color: "#2a2826", whiteSpace: "pre", transform: "scaleY(1.12)", textAlign: "center" }}>{f.manchete}</div>
      {f.sub && <div style={{ fontFamily: "HerosCn", fontWeight: 700, fontSize: 60, color: "#37342f", margin: "26px 0 20px", textAlign: "center", whiteSpace: "pre" }}>{f.sub}</div>}
      <div style={{ display: "flex", gap: 26 }}>
        <div style={{ width: (L - fw - 78) / 2, height: fw * 0.7 }}>{f.olho && <div style={{ fontFamily: "HerosCn", fontWeight: 700, fontSize: 46, lineHeight: 1, marginBottom: 14, color: "#33302b" }}>{f.olho}</div>}<div style={{ ...P, height: "100%" }}>{col.repeat(9)}</div></div>
        {/* foto em retícula: ponto multiplicado e contraste alto (período medido: 7 px) */}
        <div style={{ position: "relative", width: fw, height: fw * 0.7, border: "3px solid #2b2926", filter: "grayscale(1) contrast(2.6)", overflow: "hidden", mixBlendMode: "multiply" }}>
          <div style={{ filter: "grayscale(1) brightness(1.12) contrast(.78)", height: "100%" }}><M m={f.foto} sem /></div>
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 50%, #fff 0, #888 55%, #222 100%)", backgroundSize: "7px 7px", mixBlendMode: "hard-light", opacity: 0.42, transform: "rotate(45deg) scale(1.6)" }} />
        </div>
        <div style={{ ...P, width: (L - fw - 78) / 2, height: fw * 0.7 }}>{col.repeat(9)}</div>
      </div>
      <div style={{ ...P, height: 260, marginTop: 24, columnCount: 5, columnGap: 24 }}>{col.repeat(16)}</div>
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(90% 90% at 40% 40%, transparent 40%, rgba(60,50,35,.45))", mixBlendMode: "multiply" }} />
  </AbsoluteFill>;
};

const RUIDO = `url("data:image/svg+xml;utf8,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="4" seed="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .22  0 0 0 0 .11  0 0 0 0 .03  0 0 0 1.9 -.75"/></filter><rect width="600" height="600" filter="url(#n)"/></svg>')}")`;
const Mural: React.FC<{ f: Extract<Fundo, { tipo: "mural" }> }> = ({ f }) => {
  const { t, W, H, k } = useC(); const it = f.itens;
  let cx = it[0].px, cy = it[0].py, vel = 0;
  for (let i = 1; i < it.length; i++) { const p = cl((t - it[i].at) / 0.34), e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; cx += (it[i].px - it[i - 1].px) * e; cy += (it[i].py - it[i - 1].py) * e; if (p > 0 && p < 1) vel = Math.sin(p * Math.PI); }
  const z = (W > H ? 1 : 1.05) * (1 + 0.0012 * k), foco = Math.max(14 * Math.exp(-k / 2.2), vel * 11), w = 640;
  return <AbsoluteFill style={{ background: "#0d0703", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: W / 2, top: H / 2, transform: `scale(${z}) translate(${-cx}px,${-cy}px)`, filter: foco > 0.4 ? `blur(${foco}px)` : undefined }}>
      <div style={{ position: "absolute", left: -3000, top: -2400, width: 8000, height: 5600, background: `${RUIDO}, #A9713A` }} />
      {it.map((c, i) => <React.Fragment key={i}>
        {[0, 1, 2].map((j) => <div key={j} style={{ position: "absolute", left: c.px + [-760, 420, 520][j], top: c.py + [-330, -400, 160][j], width: [190, 250, 210][j], height: [560, 230, 330][j], background: ["#d9d2c4", "#D9C253", "#e8e2d6"][j], transform: `rotate(${[2, -4, 5][j]}deg)`, boxShadow: "0 12px 24px rgba(0,0,0,.5)", fontFamily: "Manuscrita", fontSize: 62, color: "#2a2520", padding: 30, boxSizing: "border-box", WebkitTextStroke: "1px #2a2520" }}>{j === 1 ? c.nota : ""}</div>)}
        <div style={{ position: "absolute", left: c.px, top: c.py, width: w, height: w * 1.24, transform: `translate(-50%,-50%) rotate(${c.giro ?? 4}deg)`, background: "#F1E9DD", boxShadow: "0 26px 50px rgba(0,0,0,.65)", padding: 34, boxSizing: "border-box" }}>
          <div style={{ height: w * 0.9, background: c.recorte ? "#e5dccd" : "#111", overflow: "hidden" }}>{c.src && <M m={{ src: c.src }} sem />}</div>
          <div style={{ fontFamily: "Manuscrita", fontSize: Math.min(112, 860 / c.nome.length * 1.15), lineHeight: 1.4, textAlign: "center", color: "#26221f", WebkitTextStroke: "3px #26221f", whiteSpace: "pre" }}>{c.nome}</div>
        </div></React.Fragment>)}
      <svg style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} width={1} height={1}>
        {it.map((c, i) => { const n = it[i + 1] ?? { px: c.px + 1500, py: c.py + 700 }, y = c.py - w * 0.6, x = c.px + 28; return <g key={i}><line x1={x} y1={y} x2={n.px + 28} y2={n.py - w * 0.6} stroke="#B3151A" strokeWidth={5} /><line x1={x} y1={y} x2={c.px - 1500} y2={c.py + 620} stroke="#B3151A" strokeWidth={4} /><circle cx={x + 6} cy={y + 12} r={18} fill="rgba(0,0,0,.4)" /><circle cx={x} cy={y} r={18} fill="#C41A22" /><circle cx={x - 6} cy={y - 7} r={5} fill="#ffb9b9" /></g>; })}
      </svg>
    </div>
    <AbsoluteFill style={{ background: `radial-gradient(circle ${Math.min(W, H) * 0.62}px at ${50 + Math.sin(k / 9) * 0.8}% 49%, rgba(255,214,170,.12) 0, rgba(20,9,2,.12) 55%, rgba(12,6,2,.86) 88%)` }} />
  </AbsoluteFill>;
};

const TONS = ["#E8E5A6", "#EBC6C2", "#C6D2F2"];
const Trio: React.FC<{ f: Extract<Fundo, { tipo: "trio" }> }> = ({ f }) => {
  const { t, k, W, H, de } = useC(); let z = 1, cx = 0, cy = 0, at = de, v = 0; const alvo = (o: { i: number; zoom?: number }) => ({ z: o.zoom ?? 1, x: o.i < 0 ? 0 : f.itens[o.i].px, y: o.i < 0 ? 0 : f.itens[o.i].py });
  let ativo = -1;
  f.foco.forEach((o, j) => { const a = alvo(o); if (j === 0) { z = a.z; cx = a.x; cy = a.y; ativo = o.i; return; } const p = cl((t - o.at) / 0.42), e = 1 - Math.pow(1 - p, 4); z += (a.z - z) * e; cx += (a.x - cx) * e; cy += (a.y - cy) * e; if (p > 0) { ativo = o.i; at = o.at; } if (p > 0 && p < 1) v = 1 - p; });
  if (ativo === f.foco[0].i && at === de) at = f.foco[0].at;
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: W / 2, top: H / 2, transform: `scale(${z}) translate(${-cx}px,${-cy}px)` }}>
      {f.itens.map((c, i) => { const cor = c.cor ?? TONS[i % 3], longe = ativo >= 0 && i !== ativo; const nome = i === ativo || (f.nomes ?? []).includes(i);
        return <div key={i} style={{ position: "absolute", left: c.px, top: c.py, transform: `translate(-50%,-50%)`, filter: `blur(${(longe ? 9 : 0) + v * 9}px)`, opacity: longe ? 0.75 : 1 }}>
          {/* objeto em P&B tingido, com halo da própria cor */}
          <div style={{ position: "relative", height: c.h, filter: `drop-shadow(0 0 ${c.h * 0.02}px ${cor}) drop-shadow(0 0 ${c.h * 0.06}px ${cor}88)`, transform: `perspective(1400px) rotateY(${Math.sin(k / 17 + i * 2) * 14}deg) rotate(${Math.sin(k / 26 + i) * 5}deg)` }}>
            <Img src={staticFile(c.src)} style={{ height: c.h, display: "block", filter: "grayscale(1) brightness(1.25) contrast(1.05)" }} />
            <div style={{ position: "absolute", inset: 0, background: cor, mixBlendMode: "multiply", WebkitMaskImage: `url(${staticFile(c.src)})`, WebkitMaskSize: "100% 100%" }} /></div>
          <Ctx.Provider value={{ t, k, de, dur: 1, W: 0, H: 0, fps: useC().fps }}><div style={{ position: "absolute", left: "104%", top: "18%" }}>
            <T x={{ t: String(i + 1), at: de, estilo: "mono", ancora: "esq", size: 84 / Math.max(1, z * 0.8), cor, modo: "seco" }} />
            {nome && <div style={{ position: "absolute", top: 88 / Math.max(1, z * 0.8) }}><T x={{ t: c.nome, at: i === ativo ? at : de - 9, estilo: "mono", ancora: "esq", size: 84 / Math.max(1, z * 0.8), cor }} /></div>}</div></Ctx.Provider>
        </div>; })}
    </div>
  </AbsoluteFill>;
};

const Manchete: React.FC<{ f: Extract<Fundo, { tipo: "manchete" }> }> = ({ f }) => {
  const { t, de, W, H } = useC(); const u = t - de, marc = f.linhas.filter((l) => l.marca).length, p = cl((t - f.at) / (f.ate - f.at)); let im = -1;
  const s = Math.min(W > H ? 150 : 128, ...f.linhas.map((l) => (W * 0.84) / (mede(l.t, 1000, "700 HerosCn") / 1000 - 0.035 * l.t.length)));
  return <AbsoluteFill style={{ background: "#060607", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: W * 0.07 - 26 * u, top: H * (W > H ? 0.2 : 0.3), transform: `scale(${1.04 + 0.02 * u}) rotate(-.4deg)`, transformOrigin: "0 40%" }}>
      <div style={{ fontFamily: "Heros", fontWeight: 700, fontSize: 104, color: "#e8e8ea", position: "absolute", top: -190, whiteSpace: "pre", filter: "blur(1.5px)" }}>{f.veiculo}</div>
      {f.linhas.map((l, i) => { if (l.marca) im++; const q = l.marca ? cl(p * marc - im) : 0; return <div key={i} style={{ position: "relative", width: "max-content", fontFamily: "HerosCn", fontWeight: 700, fontSize: s, lineHeight: 1.16, letterSpacing: "-.035em", color: "#F7F6F8", whiteSpace: "pre", padding: "0 .08em" }}>
        <div style={{ position: "absolute", left: 0, top: "3%", height: "93%", width: `${q * 100}%`, background: COR.marca }} /><span style={{ position: "relative" }}>{l.t}</span></div>; })}
      <div style={{ width: W * 1.05, marginTop: 60, fontFamily: "Heros", fontSize: 33, letterSpacing: "-.05em", lineHeight: 1.45, color: "#b9b9bf", filter: "blur(1.2px)", opacity: 0.8 }}>{((f.corpo ?? "") + " ").repeat(5)}</div>
    </div>
  </AbsoluteFill>;
};

const Fundo_: React.FC<{ f: Fundo }> = ({ f }) => {
  const c = useC(); const { t, k, de, W, H, fps } = c; const u = t - de;
  switch (f.tipo) {
    case "midia": return <M m={f} />;
    case "liso": return <AbsoluteFill style={{ background: f.cor ?? "#F9F7FA" }}><AbsoluteFill style={{ background: `radial-gradient(circle ${Math.max(W, H) * 0.58}px, transparent 18%, rgba(15,10,18,.30) 100%)` }} /></AbsoluteFill>;
    case "rajada": { const i = Math.min(f.srcs.length - 1, Math.floor(k / (f.cada ?? 2))); return <>{f.srcs.map((m, j) => <AbsoluteFill key={j} style={{ opacity: j === i ? 1 : 0 }}><M m={m} desde={de + (j * (f.cada ?? 2)) / fps} /></AbsoluteFill>)}</>; }
    case "digita": return <Digita f={f} />;
    case "tiras": return <AbsoluteFill style={{ transform: `scale(${1.03 - 0.028 * u})` }}><AbsoluteFill style={{ filter: "blur(14px)", transform: "scale(1.08)" }}><M m={f.fundo} /></AbsoluteFill>
      {f.tiras.map((s, i) => { const q = Math.round((t - s.at) * fps); if (q < 0) return null; const b = 9 * Math.pow(1 - cl(q / 4), 1.3); return <div key={i} style={{ position: "absolute", left: s.px * W, top: s.py * H, width: s.w * W, height: s.h * H, transform: `translate(-50%,-50%) translateX(${(i % 2 ? 26 : -26) * Math.exp(-q / 5) - (i % 2 ? 9 : -9) * u}px)`, boxShadow: "0 10px 22px rgba(0,0,0,.45)", filter: `blur(${b}px) brightness(${1 + 0.9 * Math.pow(1 - cl(q / 5), 2)})`, overflow: "hidden" }}><M m={s} desde={s.at} /></div>; })}</AbsoluteFill>;
    case "jornal": return <Jornal f={f} />;
    case "mural": return <Mural f={f} />;
    case "trio": return <Trio f={f} />;
    case "manchete": return <Manchete f={f} />;
    case "colagem": { const z = 1 + 0.55 * Math.exp(-u / 0.13) + 0.03 - 0.03 * u; const mol: React.CSSProperties = { position: "absolute", border: "7px solid #fff", boxShadow: "0 0 30px rgba(255,255,255,.35), 0 18px 40px rgba(0,0,0,.5)", transform: "translate(-50%,-50%)", overflow: "hidden", boxSizing: "border-box" };
      return <AbsoluteFill style={{ background: f.claro ? "#dcdbdd" : "#030303", overflow: "hidden" }}><AbsoluteFill style={{ transform: `scale(${z})`, filter: `blur(${9 * Math.exp(-k / 2)}px)` }}>
        <div style={{ ...mol, left: W / 2, top: H / 2, width: W > H ? W * 0.68 : W * 0.86, height: W > H ? H * 0.98 : H * 0.42 }}><M m={f.centro} sem /></div>
        {f.lados.map((s, i) => { const e = 1 + 0.5 * Math.exp(-u / 0.17); return <div key={i} style={{ ...mol, left: W / 2 + s.px * W * e, top: H / 2 + s.py * H * e, width: s.w * W, height: s.h * H }}><M m={s} sem /></div>; })}</AbsoluteFill></AbsoluteFill>; }
    case "recortes": return <AbsoluteFill style={{ background: f.cor ?? COR.azul, overflow: "hidden" }}>{f.planta && <Img src={staticFile(f.planta)} style={{ position: "absolute", left: "50%", top: "46%", height: "84%", transform: `translate(-50%,-50%) scale(${1 + 0.03 * u})`, opacity: 0.55, filter: "grayscale(1) invert(1) contrast(1.5)", mixBlendMode: "screen" }} />}
      {[...f.pessoas].sort((a, b) => Number(b.tras ?? false) - Number(a.tras ?? false)).map((p, i) => { const q = (t - p.at) * fps; if (q < 0) return null; const e = Math.exp(-q / 2.6); return <div key={i} style={{ position: "absolute", left: p.px * W, bottom: -0.03 * H, transform: `translate(-50%,${e * 55}%) scale(${1 + 0.012 * u})`, transformOrigin: "50% 100%", filter: `blur(${e * 14 + (p.tras ? 2.5 : 0)}px)` }}>
        <Img src={staticFile(p.src)} style={{ height: p.h * H, display: "block", filter: "grayscale(1) contrast(1.15) drop-shadow(0 0 16px rgba(0,0,0,.45))" }} />{p.nome && <div style={{ position: "absolute", left: "50%", top: "66%", background: "rgba(40,40,42,.92)", color: "#e9e9ea", fontFamily: "HerosCn", fontWeight: 700, fontSize: 54, padding: "4px 14px", transform: "rotate(-2deg)", whiteSpace: "pre" }}>{p.nome}</div>}</div>; })}</AbsoluteFill>;
    case "retrato": return <AbsoluteFill style={{ background: f.cor ?? "#000", overflow: "hidden" }}><Img src={staticFile(f.src)} style={{ position: "absolute", left: "50%", bottom: -0.02 * H, height: (f.h ?? 0.96) * H, transform: `translateX(-50%) scale(${1 + 0.05 * u})`, transformOrigin: "50% 60%", filter: "contrast(1.1)" }} /></AbsoluteFill>;
    case "tv": { const e = 1 + 0.02 * u; return <AbsoluteFill style={{ background: "#0b080c" }}><AbsoluteFill style={{ transform: `scale(${e})` }}><div style={{ position: "absolute", left: "14%", top: "12%", width: W > H ? "68%" : "80%", height: "78%", borderRadius: "26px / 34px", overflow: "hidden", boxShadow: "0 0 0 9px #241d28, 0 0 26px 12px rgba(225,205,235,.22), 0 0 130px 46px rgba(150,115,155,.22)" }}><M m={f.midia} sem />
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,.14) 0 2px, transparent 2px 5px)", boxShadow: "inset 0 0 90px rgba(20,5,20,.6)" }} /></div></AbsoluteFill></AbsoluteFill>; }
    case "terminal": { const pisca = Math.floor(k / 6) % 2 === 0; const vis = f.linhas.filter((l) => t >= l.at); return <AbsoluteFill style={{ background: "#0b0b0a" }}><div style={{ position: "absolute", inset: W > H ? "7% 17%" : "25% 6%", background: "radial-gradient(90% 90% at 50% 30%, #3c6a58, #1e3f33 60%, #10241d)", borderRadius: "46px / 54px", boxShadow: "0 0 0 46px #CFC4AE, 0 0 0 52px #a39a86, 0 40px 90px 50px rgba(0,0,0,.7), inset 0 0 120px rgba(0,0,0,.55)", padding: "7%", boxSizing: "border-box", transform: `scale(${1 + 0.02 * u})` }}>
      {f.linhas.map((l, i) => t < l.at ? null : <div key={i} style={{ fontFamily: "JetBrains Mono", fontWeight: 700, fontSize: l.size ?? 80, lineHeight: 1.25, color: "#D8F7E4", textShadow: "0 0 14px #9af0c4", letterSpacing: "-.03em", whiteSpace: "pre-wrap" }}>{l.t.slice(0, Math.floor((t - l.at) * fps * 1.6) + 1)}{l === vis[vis.length - 1] && pisca ? "█" : ""}</div>)}
      <AbsoluteFill style={{ borderRadius: 46, background: "radial-gradient(circle 150px at 44% 12%, rgba(255,255,255,.55), transparent 70%), repeating-linear-gradient(0deg, rgba(0,0,0,.16) 0 2px, transparent 2px 5px)" }} /></div></AbsoluteFill>; }
  }
};

// ---------- cena + acabamento + transições
const COLS = [0, 0.326, 0.674, 1], ROWS = [0, 0.325, 0.675, 1];
const ORDEM = { mosaico: [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => i % 3 + Math.floor(i / 3) * 3), "mosaico-centro": [5, 1, 5, 2, 0, 3, 6, 4, 7] }; // em quadros
const CenaV: React.FC<{ c: Cena; prox?: Cena; pre: number }> = ({ c, prox, pre }) => {
  const f = useCurrentFrame() - pre, { width, height, fps } = useVideoConfig(); const t = c.de + f / fps, k = Math.max(0, f);
  const lado = Math.min(width, height) / 1080, W = width / lado, H = height / lado, D = Math.round((c.ate - c.de) * fps), r = D - f;
  const fim = f >= D;                                                                      // sobra da cena durante o mosaico da próxima
  const e = c.entra ?? "corte";
  const neg = (c.neg ?? []).some((n) => { const q = Math.round((t - n.at) * fps); return q >= 0 && q < (n.q ?? 2); }) || (e === "ciano" && f === 0);
  let b = 0; if (e === "foco") b = 20 * Math.pow(1 - cl(f / 6), 1.4); if (c.sai === "foco") b = Math.max(b, 12 * Math.pow(1 - cl((r - 1) / 4), 1.3));
  const ac = c.acabamento ?? (["liso", "digita", "retrato"].includes(c.fundo.tipo) ? "nenhum" : ["jornal"].includes(c.fundo.tipo) ? "claro" : "foto");
  const mos = e === "mosaico" || e === "mosaico-centro";
  const cel = mos ? ORDEM[e as "mosaico"].map((o, i) => ({ q: f - o, x: COLS[i % 3], y: ROWS[Math.floor(i / 3)], w: COLS[i % 3 + 1] - COLS[i % 3], h: ROWS[Math.floor(i / 3) + 1] - ROWS[Math.floor(i / 3)] })) : [];
  const faixa = e === "faixas" && f < 3;                                                   // tira do meio aparece antes do quadro inteiro
  const clip = mos && f < 14 ? `path('${cel.filter((x) => x.q >= 1).map((x) => `M${x.x * W} ${x.y * H}h${x.w * W}v${x.h * H}h${-x.w * W}z`).join("") || "M0 0h0v0z"}')` : faixa ? "inset(30% 0 32% 0)" : undefined;
  const miolo = <Ctx.Provider value={{ t: fim ? c.ate : t, k, de: c.de, dur: c.ate - c.de, W, H, fps }}>
    {(c.textos ?? []).filter((x) => x.atras).length > 0 && c.fundo.tipo === "retrato" ? <AbsoluteFill style={{ background: c.fundo.cor ?? "#000" }}>{c.textos!.filter((x) => x.atras).map((x, i) => <T key={i} x={x} />)}</AbsoluteFill> : null}
    <Fundo_ f={(c.textos ?? []).some((x) => x.atras) && c.fundo.tipo === "retrato" ? { ...c.fundo, cor: "transparent" } : c.fundo} />
    {ac !== "nenhum" && <Acab claro={ac === "claro"} W={W} H={H} f={c.fundo} />}
    {(c.textos ?? []).filter((x) => !x.atras).map((x, i) => <T key={i} x={x} />)}
  </Ctx.Provider>;
  if (f < 0) return null;
  return <div style={{ position: "absolute", width: W, height: H, transform: `scale(${lado})`, transformOrigin: "0 0", overflow: "hidden" }}>
    <AbsoluteFill style={{ clipPath: clip, filter: [neg ? "invert(1)" : "", b > 0.4 ? `blur(${b}px)` : ""].join(" ").trim() || undefined, background: "#000" }}>{miolo}</AbsoluteFill>
    {cel.map((x, i) => x.q >= 0 && x.q < 8 ? <div key={i} style={{ position: "absolute", left: x.x * W - 1, top: x.y * H - 1, width: x.w * W + 2, height: x.h * H + 2, background: "#F1EFF2", opacity: x.q < 2 ? 1 : Math.pow(1 - (x.q - 1) / 7, 1.4) }} /> : null)}
    {e === "ciano" && f === 0 && <AbsoluteFill style={{ background: `radial-gradient(circle ${W * 0.42}px, ${COR.ciano} 35%, ${COR.ciano}73 80%, ${COR.vermelho} 130%)`, mixBlendMode: "normal", opacity: 0.92 }} />}
    {prox?.entra === "ciano" && f === D - 1 && <AbsoluteFill style={{ background: COR.vermelho, mixBlendMode: "screen" }} />}
    {(c.ret ?? []).map((x, i) => { const q = Math.round((t - x.at) * fps); return q >= 0 && q < (x.q ?? 2) ? <div key={i} style={{ position: "absolute", left: x.x * W, top: x.y * H, width: x.w * W, height: x.h * H, backdropFilter: "invert(1)" }} /> : null; })}
  </div>;
};
// brilho difuso + borda desfocada (cópias do fundo; backdrop-filter espelhava a borda) + vinheta medida: 100% no centro, 91% em cima, 72% na lateral
const Acab: React.FC<{ claro?: boolean; W: number; H: number; f: Fundo }> = ({ claro, W, H, f }) => {
  const mask = `radial-gradient(${W > H ? "50% 66%" : "66% 50%"} at 50% 48%, transparent 60%, #000 112%)`;
  return <>
    {!claro && <AbsoluteFill style={{ filter: "blur(20px) brightness(1.1)", mixBlendMode: "screen", opacity: 0.18 }}><Fundo_ f={f} /></AbsoluteFill>}
    <AbsoluteFill style={{ WebkitMaskImage: mask, maskImage: mask }}><AbsoluteFill style={{ filter: "blur(7px)" }}><Fundo_ f={f} /></AbsoluteFill></AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(circle ${Math.max(W, H) * 0.58}px, transparent 25%, rgba(8,5,10,.42) 100%)` }} />
  </>;
};

export const Arquivo: React.FC<{ roteiro: Roteiro }> = (p) => {      // só desenha com as fontes prontas: a lente e a manchete medem o texto
  const [ok, setOk] = React.useState(false), [h] = React.useState(() => delayRender("fontes"));
  React.useEffect(() => { arquivoFonts.then(() => document.fonts.ready).then(() => { setOk(true); continueRender(h); }); }, [h]);
  return ok ? <Video {...p} /> : null;
};
const Video: React.FC<{ roteiro: Roteiro }> = ({ roteiro: R }) => {
  Object.assign(COR, R.paleta);
  const f = useCurrentFrame(), { fps, width, height } = useVideoConfig(), t = f / fps, lado = Math.min(width, height) / 1080, W = width / lado, H = height / lado;
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <svg width={0} height={0} style={{ position: "absolute" }}><filter id="borra-x" x="-20%" width="140%"><feGaussianBlur stdDeviation="14 1" /></filter></svg>
    {R.cenas.map((c, i) => { const p = R.cenas[i + 1], sobra = p?.entra?.startsWith("mosaico") ? 14 : p?.entra === "faixas" ? 3 : 0, a = Math.round(c.de * fps);
      return <Sequence key={i} from={a} durationInFrames={Math.max(1, Math.round(c.ate * fps) - a + sobra)} layout="none"><CenaV c={c} prox={p} pre={0} /></Sequence>; })}
    <div style={{ position: "absolute", width: W, height: H, transform: `scale(${lado})`, transformOrigin: "0 0" }}><Ctx.Provider value={{ t, k: f, de: 0, dur: R.dur, W, H, fps }}>
      {(R.legendas ?? []).map((l, i) => <T key={i} x={{ t: l.t, at: l.at, ate: l.ate, estilo: "legenda", cor: l.cor, y: R.legendaY ?? 0.497 }} />)}</Ctx.Provider></div>
    {R.audio && <Audio src={staticFile(R.audio)} volume={R.audioVol ?? 1} />}
    {R.musica && <Audio src={staticFile(R.musica)} startFrom={Math.round((R.musicaIni ?? 0) * fps)} volume={(q) => (R.musicaVol ?? 0.3) * cl((R.dur - q / fps) / 0.6)} />}
    {(R.sfx ?? []).map((x, i) => <Sequence key={i} from={Math.max(0, Math.round(x.at * fps))} layout="none"><Audio src={staticFile(x.src)} volume={x.vol ?? 0.5} /></Sequence>)}
  </AbsoluteFill>;
};
