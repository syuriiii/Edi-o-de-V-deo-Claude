import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, random, staticFile, useVideoConfig } from "remotion";
import { escura, estrelaPath } from "./Desenho";
// ============================================================
// "Mural": várias telas em molduras tortas sobre fundo colorido (STYLE.md, seção 10).
// Tudo anda em poses de 0,08 s; a filmagem dentro da moldura continua lisa.
// ============================================================
export const TOM = { verde: "#3F8252", vermelho: "#EF4239", vinho: "#6F221E", noite: "#24326E", ouro: "#E3B341", rosa: "#B34A4F", amarelo: "#F9DE74", creme: "#F3EFE0", preto: "#0B0708", azul: "#35A7E0" };
export type Tom = keyof typeof TOM;
export type TakeM = { src: string; in: number; zoom?: number; x?: number; y?: number };
type B = { at: number; x: number; y: number; rot?: number; ate?: number };
export type CamadaMural = B & (
  | { tipo: "moldura"; w: number; h: number; take?: TakeM; src?: string; cor?: Tom; nome?: string; x_?: boolean; de?: "pop" | "cima" | "lado" }  // tela torta com sombra dura; nome = plaquinha
  | { tipo: "letreiro"; w: string; size: number; cor?: Tom; pula?: boolean; max?: number }        // letras recortadas; pula = saltam uma a uma de baixo
  | { tipo: "etiqueta"; w: string; size?: number; seta?: [number, number] }                          // plaquinha à mão; seta = ponto (x,y) que ela aponta
  | { tipo: "estouro"; w: number; cor?: Tom }
  | { tipo: "brilhos"; w: number; h: number; n?: number }                                            // estrelinhas em volta de uma área w x h
  | { tipo: "circulo"; w: number; h: number; cor?: Tom }                                             // volta à mão, desenhada
  | { tipo: "barbante"; cor?: Tom });
export type Fundo = "grade" | "pintado" | "chuva";
const P = 0.08, ps = (t: number, at: number) => Math.floor((t - at) / P + 1e-4), POP = [0.6, 1, 1.08, 1.04], pop = (k: number) => (k < 0 ? 0 : POP[k] ?? 1);
const T = { fill: "none", stroke: TOM.preto, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
const j = (id: string, a: number) => (random(id) - 0.5) * 2 * a;
const pol = (p: number[][]) => "M" + p.map((a) => a.map((v) => v.toFixed(1)).join(",")).join("L") + "Z";

// retângulo torto: cantos fora do lugar + borda ondulada. `s` = semente da linha viva
const torto = (id: string, w: number, h: number, s: number, fora = 0) => {
  const c = [[0, 0], [w, 0], [w, h], [0, h]].map(([x, y], i) => [x + j(`${id}cx${i}`, 9), y + j(`${id}cy${i}`, 9)]), o: number[][] = [];
  c.forEach((a, i) => { const b = c[(i + 1) % 4], n = Math.max(3, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 110)), dx = (b[1] - a[1]) / 1000, dy = -(b[0] - a[0]) / 1000;
    for (let q = 0; q < n; q++) { const u = q / n, e = q ? j(`${id}${i}${q}`, 5) + j(`${id}${i}${q}s${s}`, 1.6) : 0, f = (v: number) => Math.sign(v) * Math.min(1, Math.abs(v) * 1000);
      const px = a[0] + (b[0] - a[0]) * u + f(dx) * e, py = a[1] + (b[1] - a[1]) * u + f(dy) * e; o.push([px + (px > w / 2 ? fora : -fora), py + (py > h / 2 ? fora : -fora)]); } });
  return o; };

const Grao: React.FC<{ id: string; s: number; forte?: number }> = ({ id, s, forte = 1 }) => <filter id={id} x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves={2} seed={3 + s} result="n" /><feDisplacementMap in="SourceGraphic" in2="n" scale={6} xChannelSelector="R" yChannelSelector="G" result="d" />
  <feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves={2} seed={9 + s} /><feColorMatrix type="matrix" values={`0 0 0 0 1 0 0 0 0 .97 0 0 0 0 .88 ${1.5 * forte} 0 0 0 ${-0.72 * forte}`} result="g" />
  <feColorMatrix in="d" type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 .5 .4 .3 0 -.05" result="l" /><feComposite in="l" in2="d" operator="in" result="ld" /><feComposite in="g" in2="ld" operator="in" result="gg" />
  <feMerge><feMergeNode in="d" /><feMergeNode in="gg" /></feMerge></filter>;

const FundoM: React.FC<{ f: Fundo; cor: string; s: number; k: number }> = ({ f, cor, s, k }) => {
  const linhas = f === "grade" ? [...Array.from({ length: 13 }, (_, i) => [0, i]), ...Array.from({ length: 22 }, (_, i) => [1, i])] : [];
  return <svg width={1080} height={1920} style={{ position: "absolute" }}><defs><Grao id="gf" s={0} forte={0.55} />
    <filter id="mancha" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.011" numOctaves={3} seed={7} /><feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.6 0 0 0 -.72" /></filter></defs>
    <g filter="url(#gf)"><rect x={-60} y={-60} width={1200} height={2040} fill={cor} /></g><rect width={1080} height={1920} filter="url(#mancha)" opacity={0.2} />
    <g opacity={0.62}>{linhas.map(([v, i]) => { const c = i * 90 + 24, p = Array.from({ length: 10 }, (_, q) => { const u = q * (v ? 122 : 216) - 10, e = c + j(`g${v}${i}${q}`, 5) + j(`g${v}${i}${q}${s}`, 1.5); return v ? `${u},${e}` : `${e},${u}`; }); return <polyline key={`${v}${i}`} points={p.join(" ")} fill="none" stroke={escura(cor, 1.55)} strokeWidth={2.4} />; })}</g>
    {f === "chuva" && Array.from({ length: 70 }, (_, i) => { const y = ((random(`r${i}`) * 2100 + k * 74) % 2100) - 90, x = random(`q${i}`) * 1180 - 40 - y * 0.12; return <path key={i} d={`M${x},${y} l-9,${44 + random(`l${i}`) * 34}`} stroke="#9FC0FF" strokeWidth={4.5} strokeLinecap="round" opacity={0.75} />; })}
  </svg>; };

const Filme: React.FC<{ k: TakeM }> = ({ k }) => { const { fps } = useVideoConfig(), o = `${(k.x ?? 0.5) * 100}% ${(k.y ?? 0.4) * 100}%`;
  return <OffthreadVideo muted src={staticFile(k.src)} startFrom={Math.round(k.in * fps)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: o, transform: `scale(${k.zoom ?? 1})`, transformOrigin: o }} />; };

const Peca: React.FC<{ c: CamadaMural; t: number; id: string }> = ({ c, t, id }) => {
  const k = ps(t, c.at), fora = k < 0 || (c.ate != null && t >= c.ate), s = Math.floor(Math.max(0, k) / 2) % 3, tinta = `url(#gm)`;
  if (fora && c.tipo !== "moldura") return null; // a moldura fica montada (escondida): o vídeo já está no ponto quando ela entra
  const em = (z: number, f: React.ReactNode, r = c.rot ?? 0, dx = 0, dy = 0) => <div style={{ position: "absolute", left: c.x + dx, top: c.y + dy, transform: `rotate(${r}deg) scale(${z})` }}>{f}</div>;
  const svg = (w: number, h: number, f: React.ReactNode, filtro = true) => <svg width={w} height={h} viewBox={`${-w / 2} ${-h / 2} ${w} ${h}`} style={{ position: "absolute", left: -w / 2, top: -h / 2, overflow: "visible" }}><g filter={filtro ? tinta : undefined}>{f}</g></svg>;
  if (c.tipo === "moldura") { const { w, h } = c, cor = TOM[c.cor ?? "rosa"], esp = Math.max(15, Math.min(24, w * 0.032)), so = Math.max(12, w * 0.024), dentro = torto(id, w, h, s), borda = torto(id, w, h, s, esp), q = Math.max(0, k);
    const [dx, dy, z] = c.de === "cima" ? [0, [-1300, -700, -180, 50, 26, -8][q] ?? 0, 1] : c.de === "lado" ? [[1000, 420, 60, -26, 8][q] ?? 0, 0, 1] : [0, 0, pop(q)], pl = Math.min(34, w * 0.07);
    return <div style={{ opacity: fora ? 0 : 1 }}>{em(z, <div style={{ position: "absolute", left: -w / 2, top: -h / 2, width: w, height: h }}>
      <svg width={w} height={h} style={{ position: "absolute", overflow: "visible" }}><g filter={tinta}><path d={pol(borda)} transform={`translate(${so},${so})`} fill={TOM.preto} stroke={TOM.preto} strokeWidth={5} /><path d={pol(borda)} fill={cor} stroke={TOM.preto} strokeWidth={5} strokeLinejoin="round" /></g></svg>
      <div style={{ position: "absolute", left: -20, top: -20, width: w + 40, height: h + 40, clipPath: `polygon(${dentro.map(([x, y]) => `${x + 20}px ${y + 20}px`).join(",")})`, background: "#000" }}>{c.take ? <Filme k={c.take} /> : c.src && <Img src={staticFile(c.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}</div>
      <svg width={w} height={h} style={{ position: "absolute", overflow: "visible" }}><path d={pol(dentro)} {...T} strokeWidth={5} />
        {c.nome && <g><circle cx={pl * 1.45} cy={pl * 1.5} r={pl * 0.72} fill={cor} stroke={TOM.preto} strokeWidth={4} /></g>}
        {(c.x_ ?? !!c.nome) && <g transform={`translate(${w - pl * 1.5},${pl * 1.5})`}><path d={`M${-pl * 0.5},${-pl * 0.55} L${pl * 0.5},${pl * 0.5} M${pl * 0.55},${-pl * 0.5} L${-pl * 0.5},${pl * 0.55}`} {...T} strokeWidth={16} /><path d={`M${-pl * 0.5},${-pl * 0.55} L${pl * 0.5},${pl * 0.5} M${pl * 0.55},${-pl * 0.5} L${-pl * 0.5},${pl * 0.55}`} {...T} stroke={TOM.ouro} strokeWidth={8} /></g>}</svg>
      {c.nome && <div style={{ position: "absolute", left: pl * 2.6, top: pl * 0.72, height: pl * 1.56, lineHeight: `${pl * 1.42}px`, padding: `0 ${pl * 0.45}px`, boxSizing: "border-box", background: cor, border: `4px solid ${TOM.preto}`, fontFamily: "Simonetta", fontWeight: 900, fontSize: pl * 1.12, color: TOM.preto, whiteSpace: "pre", transform: "rotate(-.6deg)" }}>{c.nome}</div>}
    </div>, c.rot ?? 0, dx, dy)}</div>; }
  if (c.tipo === "letreiro") { const cor = TOM[c.cor ?? "amarelo"], L = [...c.w.toLocaleUpperCase("pt-BR")];
    return em(1, <div style={{ position: "absolute", transform: "translate(-50%,-50%)", display: "flex", filter: tinta, whiteSpace: "pre", fontFamily: "Grandstander", fontWeight: 900, fontSize: c.size, lineHeight: 1 }}>{L.map((l, i) => { const kl = k - (c.pula === false ? 0 : Math.floor(i / 2)); // de baixo para cima, duas letras por pose
      const y = c.pula === false ? 0 : [1.5, 0.25, -0.22, 0.05][kl] ?? 0, st: React.CSSProperties = { display: "inline-block", opacity: kl < 0 ? 0 : 1, transform: `translateY(${(y + j(`${id}y${i}`, 0.045)) * c.size}px) rotate(${j(`${id}r${i}`, 5) + (y ? j(`${id}v${i}`, 22) : 0)}deg) scale(${1 + j(`${id}z${i}`, 0.07)})`, width: l === " " ? c.size * 0.3 : undefined, marginLeft: i ? c.size * 0.012 : 0, position: "relative" };
      const m: React.CSSProperties = { WebkitTextStroke: `${c.size * 0.12}px ${TOM.preto}`, position: "absolute", left: 0, top: 0 };
      return <span key={i} style={st}><span style={{ ...m, transform: `translate(${c.size * 0.035}px,${c.size * 0.05}px)` }}>{l}</span><span style={m}>{l}</span><span style={{ position: "relative", color: cor }}>{l}</span></span>; })}</div>); }
  if (c.tipo === "etiqueta") { const z = c.size ?? 54, w = c.w.length * z * 0.5 + z * 0.9, h = z * 1.42, a = c.seta && [c.seta[0] - c.x, c.seta[1] - c.y], n = a && Math.hypot(a[0], a[1]);
    const u = a && n ? [a[0] / n, a[1] / n] : [0, 0], ini = a ? Math.min(w / 2 / Math.max(0.01, Math.abs(u[0])), h / 2 / Math.max(0.01, Math.abs(u[1]))) - 6 : 0;
    return em(pop(k), <>{svg(w + 60, h + 60, <>{a && n && <g transform={`rotate(${Math.atan2(a[1], a[0]) * 57.3 - (c.rot ?? 0)})`}><path d={`M${ini},-7 L${n - 34},-7 L${n - 38},-24 L${n},0 L${n - 38},24 L${n - 34},7 L${ini},7 Z`} fill={TOM.creme} stroke={TOM.preto} strokeWidth={5} strokeLinejoin="round" /></g>}
      <path d={pol(torto(id, w, h, s).map(([x, y]) => [x - w / 2, y - h / 2]))} fill={TOM.creme} stroke={TOM.preto} strokeWidth={5} strokeLinejoin="round" /></>)}
      <div style={{ position: "absolute", transform: "translate(-50%,-50%)", whiteSpace: "pre", fontFamily: "Patrick Hand", fontSize: z, lineHeight: 1, color: TOM.preto, WebkitTextStroke: `${z * 0.035}px ${TOM.preto}` }}>{c.w}</div></>); }
  if (c.tipo === "estouro") return em([0.25, 0.75, 1.12, 1.05][k] ?? 1, svg(c.w, c.w, <path d={estrelaPath(c.w / 2)} fill={TOM[c.cor ?? "creme"]} stroke={TOM.preto} strokeWidth={5} strokeLinejoin="round" />), (c.rot ?? 0) + (Math.floor(k / 5) % 2 ? 4 : 0));
  if (c.tipo === "brilhos") return em(1, svg(c.w, c.h, Array.from({ length: c.n ?? 6 }, (_, i) => { const f = [1, 1.14, 0.8, 0.45, 0.7, 0.92][(Math.floor(k / 2) + i * 2) % 6], r = (26 + random(`${id}b${i}`) * 22) * f, lado = i % 2 ? 1 : -1, x = lado * (c.w / 2 - 10 - random(`${id}x${i}`) * 50), y = (random(`${id}y${i}`) - 0.5) * c.h; return <path key={i} transform={`translate(${x},${y})`} d={`M0,${-r * 1.25} L${r * 0.17},${-r * 0.17} L${r},0 L${r * 0.17},${r * 0.17} L0,${r * 1.25} L${-r * 0.17},${r * 0.17} L${-r},0 L${-r * 0.17},${-r * 0.17} Z`} fill={TOM.creme} stroke={TOM.preto} strokeWidth={3.5} strokeLinejoin="round" />; }), false));
  if (c.tipo === "circulo") { const q = [0.35, 0.75, 1][k] ?? 1, d = `M${-c.w * 0.32},${-c.h * 0.44} C${c.w * 0.3},${-c.h * 0.62} ${c.w * 0.62},${-c.h * 0.1} ${c.w * 0.42},${c.h * 0.26} C${c.w * 0.2},${c.h * 0.6} ${-c.w * 0.5},${c.h * 0.52} ${-c.w * 0.5},${c.h * 0.02} C${-c.w * 0.5},${-c.h * 0.4} ${-c.w * 0.1},${-c.h * 0.52} ${c.w * 0.22},${-c.h * 0.42}`;
    return em(1, svg(c.w, c.h, <path d={d} pathLength={1} strokeDasharray={`${q} 2`} {...T} stroke={TOM[c.cor ?? "ouro"]} strokeWidth={11} />)); }
  // barbante solto entrando pelos cantos
  const cor = TOM[c.tipo === "barbante" ? c.cor ?? "amarelo" : "amarelo"], fios = ["M470,-20 C440,90 460,200 380,262 C300,280 220,270 150,330 C60,350 -30,320 -20,230 C0,160 90,150 140,210 C190,290 150,360 120,440 C130,540 100,640 -30,740", "M1100,1090 C980,1130 960,1250 990,1330 C960,1440 860,1440 800,1470 C700,1440 640,1480 560,1560 C440,1660 380,1770 220,1800 C110,1820 40,1850 -30,1940", "M300,1950 C340,1840 440,1770 500,1750 C620,1740 640,1790 640,1840 C620,1900 560,1930 540,1960"];
  const tr = [0, 5, -4][s];
  return <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}><g filter={tinta} transform={`translate(${tr},${-tr})`}>{fios.map((d, i) => <g key={i}><path d={d} {...T} strokeWidth={27} /><path d={d} {...T} stroke={cor} strokeWidth={16} /></g>)}</g></svg>;
};

// cortina de teatro: fechada 1 pose, aperta na cintura, sai pelos lados (medido: 0,75 s)
const Cortina: React.FC<{ k: number }> = ({ k }) => { if (k > 11) return null;
  const o = [0, 0.04, 0.14, 0.28, 0.46, 0.64, 0.74, 0.8, 0.82, 0.84, 0.85, 0.85][Math.max(0, k)], sai = [0, 0, 0, 0, 0, 0, 20, 90, 200, 340, 500, 620][Math.max(0, k)], N = 13, X = (i: number, z: number) => (i / N) * 556 * (1 - o * z);
  const tira = (a: number, b: number, cor: string, key: string) => <path key={key} d={`M${X(a, 0.05)},-20 C${X(a, 0.25)},420 ${X(a, 1)},620 ${X(a, 1)},860 C${X(a, 1)},1100 ${X(a, 0.72)},1500 ${X(a, 0.68)},1940 L${X(b, 0.68)},1940 C${X(b, 0.72)},1500 ${X(b, 1)},1100 ${X(b, 1)},860 C${X(b, 1)},620 ${X(b, 0.25)},420 ${X(b, 0.05)},-20 Z`} fill={cor} />;
  const lado = <g transform={`translate(${-sai},0)`}>{tira(0, N, "#F0533F", "f")}{Array.from({ length: N }, (_, i) => [tira(i + 0.62, i + 0.8 + random(`cz${i}`) * 0.12, "#C2342F", `m${i}`), tira(i + 0.06, i + 0.24 + random(`cp${i}`) * 0.24, TOM.preto, `p${i}`)])}</g>;
  return <svg width={1080} height={1920} style={{ position: "absolute" }}><g filter="url(#gm)">{lado}<g transform="translate(1080,0) scale(-1,1)">{lado}</g></g></svg>; };

export const Mural: React.FC<{ camadas: any[]; fundo?: Fundo; cor?: Tom; cortina?: boolean; nu?: boolean; de: number; t: number; outra: (c: any, i: number) => React.ReactNode }> = ({ camadas, fundo = "grade", cor = "verde", cortina, nu, de, t, outra }) => {
  const k = Math.max(0, ps(t, de)), s = Math.floor(k / 2) % 3, novas = ["moldura", "letreiro", "etiqueta", "estouro", "brilhos", "circulo", "barbante"];
  return <AbsoluteFill style={{ background: nu ? undefined : TOM[cor], overflow: "hidden" }}>
    <svg width={0} height={0} style={{ position: "absolute" }}><Grao id="gm" s={s} /></svg>
    {!nu && <FundoM f={fundo} cor={TOM[cor]} s={s} k={k} />}
    {camadas.map((c, i) => novas.includes(c.tipo) ? <Peca key={i} c={c} t={t} id={`m${i}${c.x}${c.w}`} /> : <AbsoluteFill key={i} style={{ filter: "url(#gm)" }}>{outra(c, i)}</AbsoluteFill>)}
    {cortina && <Cortina k={k} />}
  </AbsoluteFill>; };
