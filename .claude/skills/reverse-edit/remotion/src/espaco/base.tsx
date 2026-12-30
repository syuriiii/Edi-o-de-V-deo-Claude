// Base comum do estilo palavra-no-espaco: medidas, cores, fontes, câmera virtual e a entrada letra a letra.
import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";

export const W = 1080, H = 1920, FPS = 30, LEAD = 3;
export const AM = "#F7EE0D", AM_NEON = "#FBFF0C", AM_TIT = "#FCCC04", AM_BARRA = "#EFC92B", BR = "#FFFFFF";      // medidas nas 2 referências
const ff = (family: string, file: string, weight = "400", style = "normal") => loadFont({ family, url: staticFile(`fonts/${file}`), weight, style });
export const espacoFonts = Promise.all([
  ff("InterTight", "InterTight-700.ttf", "700"), ff("InterTight", "InterTight-600.ttf", "500"), ff("Anton", "Anton-400.ttf"), ff("Mao", "ReenieBeanie-400.ttf"),
  ff("Script", "MeieScript-400.ttf"), ff("Marcador", "PermanentMarker-400.ttf"), ff("Prata", "Prata-400.ttf"), ff("Tinos", "Tinos-400.ttf"),
  ff("Mona", "MonaSansExp-900i.ttf", "900", "italic"), ff("Playfair", "PlayfairDisplay-900.ttf", "900"), ff("Playfair", "PlayfairDisplay-500i.ttf", "500", "italic"),
]);

export type Cam = { t: number; x: number; y: number; z: number; r?: number; dur?: number };
/** cola = fica na mesma linha da anterior; tam = altura própria (px); novo = começa outro grupo (tipo mini); dir = de onde vem: 0 direita, 1 baixo, 2 esquerda, 3 cima */
export type Pal = { p: string; t: number; am?: boolean; dx?: number; tam?: number; cola?: boolean; novo?: boolean; italico?: boolean; dir?: number };
export type Fonte = { src?: string; ini?: number; img?: string; foco?: string };

export const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const eo = Easing.bezier(0.16, 1, 0.3, 1);
export const rnd = (i: number, s = 1) => { const x = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return x - Math.floor(x); };
export const url = (s: string) => (/^https?:/.test(s) ? s : staticFile(s));
export const useT = () => React.useContext(Tempo);
export const Tempo = React.createContext(0);                                              // tempo absoluto (s)
export const prog = (t: number, at: number, q: number, e = eo) => interpolate((t - at) * FPS + LEAD, [0, q], [0, 1], { ...cl, easing: e });

// ---------- câmera: cada chave é alcançada rápido (~8 quadros) e depois a câmera deriva devagar ----------
export const camAt = (ks: Cam[], t: number) => {
  let c = { x: ks[0].x, y: ks[0].y, z: ks[0].z, r: ks[0].r ?? 0 }, ult = ks[0].t;
  for (const k of ks.slice(1)) {
    const p = interpolate(t, [k.t, k.t + (k.dur ?? 0.3)], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
    c = { x: c.x + (k.x - c.x) * p, y: c.y + (k.y - c.y) * p, z: c.z + (k.z - c.z) * p, r: c.r + ((k.r ?? 0) - c.r) * p };
    if (t >= k.t) ult = k.t;
  }
  void ult; return { ...c, z: c.z * (1 + 0.022 * Math.max(0, t - ks[0].t)) };
};
export const Mundo: React.FC<{ cam: Cam[]; prende?: boolean; children: React.ReactNode }> = ({ cam, prende, children }) => {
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

export const Vid: React.FC<{ src: string; de: number; ini?: number; transp?: boolean; style?: React.CSSProperties }> = ({ src, de, ini = 0, transp, style }) =>
  <Sequence from={Math.round(de * FPS)} layout="none"><OffthreadVideo muted transparent={transp} src={url(src)} trimBefore={Math.round(ini * FPS)} style={{ width: "100%", height: "100%", objectFit: "cover", ...style }} /></Sequence>;
export const Midia: React.FC<{ m: Fonte; de: number }> = ({ m, de }) => m.src ? <Vid src={m.src} de={de} ini={m.ini} style={{ objectPosition: m.foco }} />
  : m.img ? <Img src={url(m.img)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: m.foco }} /> : <div style={{ width: "100%", height: "100%", background: "linear-gradient(150deg,#2a2a2e,#0c0c0e)" }} />;

// ---------- letra a letra com rastro de movimento ----------
// Medido na 2ª referência ("wonder", 24,4 s): a distância até o lugar cai ~60% por quadro e cada letra sai 1 quadro depois da anterior.
const NIV = [3, 7, 13, 22, 36, 54];
export const DefsBorrao: React.FC = () => <svg width={0} height={0} style={{ position: "absolute" }}><defs>
  {NIV.flatMap((n, i) => [["x", `${n} 0.6`], ["y", `0.6 ${n}`]].map(([e, d]) => <filter key={e + i} id={`mb${e}${i}`} x="-400%" y="-400%" width="900%" height="900%"><feGaussianBlur stdDeviation={d} /></filter>))}
  <filter id="tosco" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035 0.012" numOctaves={2} seed={7} /><feDisplacementMap in="SourceGraphic" scale={11} xChannelSelector="R" yChannelSelector="G" /></filter>
</defs></svg>;
export const rastro = (px: number, eixo: "x" | "y") => { const v = Math.abs(px) * 0.34; let k = -1; NIV.forEach((n, i) => { if (v >= n * 0.8) k = i; }); return k < 0 ? undefined : `url(#mb${eixo}${k})`; };
/** resto do caminho: 1 = longe, 0 = no lugar; null = ainda não apareceu */
export const resto = (t: number, at: number, i = 0, passo = 1, k = 0.62) => { const n = (t - at) * FPS + LEAD - i * passo; return n < 0 ? null : n > 14 ? 0 : Math.exp(-k * n); };
export const Letras: React.FC<{ s: string; at: number; dir?: number; passo?: number; longe?: number }> = ({ s, at, dir = 0, passo, longe = 260 }) => {
  const t = useT(), d = [[1, 0], [0, 1], [-1, 0], [0, -1]][dir % 4], ps = Math.min(passo ?? 1, 8 / Math.max(1, s.length));   // palavra longa não pode atrasar
  return <>{[...s].map((c, i) => { const q = resto(t, at, dir === 2 ? s.length - 1 - i : i, ps), px = (q ?? 0) * longe;
    return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", marginRight: c === " " ? "0.07em" : undefined, opacity: q == null ? 0 : 1 - q * 0.35, filter: q ? rastro(px, d[0] ? "x" : "y") : undefined,
      transform: px > 0.4 ? `translate(${d[0] * px}px,${d[1] * px}px)` : undefined }}>{c}</span>; })}</>;
};
/** o amarelo nasce aceso (neon) e assenta em ~0,5 s; a sombra escura da palavra nova escurece a anterior (dá a profundidade da pilha) */
export const tinta = (t: number, at: number, am?: boolean): React.CSSProperties => { const p = interpolate(t, [at, at + 0.5], [1, 0], cl), g = (0.34 + p * 0.5).toFixed(2), c = am ? "250,255,20" : "255,255,255";
  return { color: am ? `color-mix(in srgb, ${AM_NEON} ${p * 100}%, ${AM})` : BR, textShadow: `0 0 .07em rgba(0,0,0,.35), 0 -.03em .2em rgba(0,0,0,.42), 0 0 ${am ? ".34em" : ".3em"} rgba(${c},${am ? g : (0.18 + p * 0.3).toFixed(2)}), 0 0 .8em rgba(${c},${(Number(g) * (am ? 0.55 : 0.3)).toFixed(2)})` }; };
export const brilho = (am?: boolean) => am ? "0 0 .3em rgba(250,255,20,.5), 0 0 .8em rgba(250,255,20,.28)" : "0 0 .3em rgba(255,255,255,.3), 0 0 .8em rgba(255,255,255,.18)";
export const sans: React.CSSProperties = { fontFamily: "InterTight", fontWeight: 700, letterSpacing: "-0.02em", whiteSpace: "pre", lineHeight: 1 };
export const larg = (s: string, tam: number, fonte = "700 1px InterTight") => { const c = document.createElement("canvas").getContext("2d")!; c.font = fonte.replace("1px", "200px"); return (c.measureText(s).width / 200) * tam; };
export const Vinheta: React.FC<{ f?: number }> = ({ f = 0.55 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 68% at 50% 46%,transparent 45%,rgba(0,0,0,${f}))` }} />;
