import React from "react";
// ============================================================
// Desenhos do estilo "rabisco-papel": tudo em SVG, personagem configurável.
// `p` = passo da animação (12,5 por segundo): braço, boca e piscada andam em passos.
// ============================================================
export const COR = { papel: "#F4F1D7", tinta: "#050304", amarelo: "#FBD600", azul: "#1F4BF7", oliva: "#949A30", pele: "#FCD2A3", cabelo: "#A07448", camisa: "#6488F5", creme: "#F5F1DA", cinza: "#9A9A9E", madeira: "#8A5A3C", laranja: "#D99248" };
export type Pessoa = { pele?: string; cabelo?: string; estilo?: "curto" | "longo" | "cacheado" | "careca" | "black" | "militar"; oculos?: boolean; barba?: boolean; bigode?: boolean; bone?: string; camisa?: string; manga?: string; listras?: string; gola?: string; calca?: string; longa?: boolean; tenis?: string; luvas?: boolean };
export type Expr = { boca?: "fala" | "o" | "sorriso" | "seria"; olhos?: "abertos" | "arregalados"; olhar?: [number, number] };
const L = { fill: "none", stroke: COR.tinta, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
export const escura = (h: string, k: number) => "#" + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(h.slice(i, i + 2), 16) * k))).toString(16).padStart(2, "0")).join("");

// cabeça em 3/4 olhando para a esquerda; caixa ~ 0..120 x 0..120, pescoço em (62,108)
export const Cabeca: React.FC<{ pessoa: Pessoa; p: number; e?: Expr; t?: number }> = ({ pessoa, p, e = {}, t = 3.4 }) => {
  const pele = pessoa.pele ?? COR.pele, cab = pessoa.cabelo ?? COR.cabelo, est = pessoa.estilo ?? "curto", oc = pessoa.oculos ?? true;
  const pisca = p % 31 === 14 || p % 31 === 15;
  const [ox, oy] = e.olhar ?? [-2, 0], k = e.olhos === "arregalados" ? 1.22 : 1;
  const fala = [0, 2, 1, 3, 1, 0, 2][Math.floor(p / 2) % 7];
  const boca = e.boca ?? "fala";
  const olho = (x: number, y: number, rx: number, ry: number) => (
    <g>
      <ellipse cx={x} cy={y} rx={rx * k} ry={ry * k} fill="#fff" stroke={oc ? COR.cinza : COR.tinta} strokeWidth={oc ? 3.6 : 1.6} />
      {pisca ? <path d={`M${x - 6},${y} L${x + 6},${y + 0.6}`} {...L} strokeWidth={t} /> : <circle cx={x + ox} cy={y + oy} r={3.6 * k} fill={COR.tinta} />}
    </g>);
  return (
    <g>
      {est === "longo" && <path d="M30,20 C60,-6 112,6 112,52 C114,84 116,104 104,122 L72,122 L78,60 Z" fill={escura(cab, 0.88)} />}
      {/* orelha + rosto */}
      <ellipse cx={99} cy={62} rx={11} ry={13} fill={pele} /><path d="M97,56 C104,54 106,62 100,68 M100,61 L97,64" {...L} strokeWidth={t * 0.8} />
      <path d="M20,34 C15,58 16,82 34,97 C52,109 78,104 90,84 C97,70 97,48 94,28 Z" fill={pele} />
      <path d="M36,98 C52,108 76,104 88,87" {...L} strokeWidth={t * 0.9} />
      {pessoa.barba && <path d="M19,72 C20,90 32,103 50,105 C74,106 90,92 95,62 L86,62 C82,78 66,80 54,75 C42,71 30,72 19,72 Z" fill={cab} />}
      {/* cabelo */}
      {(est === "curto" || est === "longo") && <g>
        <path d="M15,40 C8,16 34,2 62,3 C92,3 108,20 102,50 L93,52 C92,44 90,38 86,33 L80,40 L74,31 L66,39 L58,30 L50,39 L43,31 L35,40 L29,33 L22,41 Z" fill={cab} />
        {[[26, 14, 20, 32], [44, 9, 38, 29], [60, 8, 57, 27], [76, 10, 78, 30], [90, 18, 94, 40]].map((a, i) => <path key={i} d={`M${a[0]},${a[1]} Q${(a[0] + a[2]) / 2 - 4},${(a[1] + a[3]) / 2} ${a[2]},${a[3]}`} fill="none" stroke={escura(cab, i % 2 ? 1.25 : 0.72)} strokeWidth={3} strokeLinecap="round" />)}
        {[[34,8,24,24],[52,6,46,22],[69,7,69,22],[84,14,87,28],[96,26,99,44]].map((a, i) => <path key={i} d={`M${a[0]},${a[1]} L${a[2]},${a[3]}`} fill="none" stroke={escura(cab, i % 2 ? 0.8 : 1.22)} strokeWidth={2} strokeLinecap="round" />)}
      </g>}
      {est === "cacheado" && [[22, 28, 13], [32, 14, 14], [50, 7, 15], [70, 7, 15], [88, 15, 14], [99, 32, 13], [40, 24, 12], [60, 20, 13], [80, 26, 13], [102, 46, 9]].map((c, i) => <circle key={i} cx={c[0]} cy={c[1]} r={c[2]} fill={i % 3 ? cab : escura(cab, 0.86)} />)}
      {est === "black" && <g>{Array.from({ length: 15 }, (_, i) => { const a = 2.95 + i * 0.268; return <circle key={i} cx={60 + Math.cos(a) * 52} cy={22 + Math.sin(a) * 40} r={17} fill={i % 3 ? cab : escura(cab, 0.8)} />; })}<path d="M12,40 C6,-14 114,-18 108,44 L96,48 C94,38 90,32 84,30 Q52,18 24,34 Z" fill={cab} />{[[28, 4], [48, -12], [70, -13], [90, 2], [38, 16], [60, 6], [80, 16]].map(([x, y], i) => <path key={i} d={`M${x},${y} q5,-7 9,0 q-3,6 -7,3`} fill="none" stroke={escura(cab, 1.9)} strokeWidth={2.2} strokeLinecap="round" />)}</g>}
      {est === "militar" && <g><path d="M20,36 C18,12 40,6 62,6 C90,6 104,22 100,50 L93,52 C93,42 90,34 85,30 Q52,20 24,34 Z" fill={cab} /><path d="M34,14 l4,9 M48,10 l2,10 M62,9 l0,10 M76,12 l-2,10 M89,20 l-4,8" fill="none" stroke={escura(cab, 1.7)} strokeWidth={2.2} strokeLinecap="round" /></g>}
      {pessoa.bone && <g><path d="M20,34 C16,2 44,-6 66,-4 C96,-2 108,18 102,42 Q62,24 20,34 Z" fill={pessoa.bone} /><path d="M24,28 C2,26 -18,34 -22,42 Q4,44 30,36 Q26,30 24,28 Z" fill={escura(pessoa.bone, 0.82)} /><path d="M20,34 C16,2 44,-6 66,-4 C96,-2 108,18 102,42 M20,34 Q62,24 102,42 M24,28 C2,26 -18,34 -22,42 Q4,44 30,36" {...L} strokeWidth={t * 0.85} /></g>}
      {pessoa.bigode && <path d="M32,82 Q40,77 46,81 Q54,77 61,82 Q54,84 46,83 Q38,85 32,82 Z" fill={cab} />}
      {/* sobrancelhas, olhos, nariz, boca */}
      <path d={k > 1 ? "M24,37 Q31,32 38,37 M56,37 Q66,31 74,38" : "M24,42 Q31,38 38,42 M56,42 Q66,38 74,43"} {...L} strokeWidth={t} />
      {oc && <path d="M80,56 L96,56" stroke={COR.cinza} strokeWidth={3.6} />}{oc && <path d="M42,55 Q46,51 50,55" fill="none" stroke={COR.cinza} strokeWidth={3.6} />}
      {olho(30, 56, 12, 10)}{olho(65, 57, 15, 11)}
      <path d="M46,63 L38,76 Q42,79 47,77" {...L} strokeWidth={t} />
      {boca === "sorriso" ? <path d="M34,86 Q46,97 58,85" {...L} strokeWidth={t} />
        : boca === "seria" ? <path d="M38,89 L54,88" {...L} strokeWidth={t} />
        : boca === "o" ? <ellipse cx={45} cy={90} rx={5} ry={6} fill={COR.tinta} />
        : fala === 0 ? <path d="M37,89 Q46,91 55,87" {...L} strokeWidth={t} />
        : <path d={`M36,86 Q46,${84} 56,85 Q${54},${90 + fala * 2.4} 45,${90 + fala * 2.6} Q38,${89 + fala * 2} 36,86 Z`} fill={fala > 1 ? COR.tinta : "#fff"} stroke={COR.tinta} strokeWidth={t} strokeLinejoin="round" />}
    </g>);
};

// mão aberta (dedos riscados), centro 0,0
export const Mao: React.FC<{ x: number; y: number; r?: number; s?: number; pele: string; aponta?: boolean }> = ({ x, y, r = 0, s = 1, pele, aponta }) => (
  <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}>
    {aponta ? <><path d="M-10,14 C-16,2 -10,-6 -3,-7 L-3,-26 Q1,-32 5,-26 L6,-7 C14,-6 17,6 11,15 Z" fill={pele} /><path d="M-3,-7 L-3,-26 Q1,-32 5,-26 L6,-6 M-9,-2 Q-3,1 -2,6 M6,-4 Q12,0 10,8 M-3,2 Q4,-1 6,6" {...L} strokeWidth={2.2} /></>
      : <><path d="M-16,8 C-20,-6 -14,-18 -8,-17 C-5,-23 1,-22 2,-18 C7,-22 12,-18 12,-12 C18,-12 19,-4 16,4 C12,14 -10,18 -16,8 Z" fill={pele} /><path d="M-8,-15 Q-10,-6 -7,1 M1,-17 Q-1,-7 1,0 M10,-12 Q7,-4 8,2 M16,-3 Q12,2 13,7" {...L} strokeWidth={2.2} /></>}
  </g>);

const Planta: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`}>
  {[-62, -30, 4, 36].map((a, i) => <g key={i} transform={`rotate(${a})`}><path d="M0,0 C-13,-18 -12,-40 0,-56 C12,-40 13,-18 0,0 Z" fill={i % 2 ? "#7F8628" : COR.oliva} /><path d="M0,-4 L0,-46 M0,-18 L-6,-27 M0,-18 L6,-27 M0,-30 L-5,-38 M0,-30 L5,-38" {...L} strokeWidth={2} /></g>)}</g>;
const Quadros = () => <path d="M0,42 L52,44 L52,0 M0,50 L60,52 L60,0 M86,0 L87,34 L132,34 L131,0" {...L} strokeWidth={2.4} />;
const Mic: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 0 }) => <g transform={`translate(${x},${y}) rotate(${r})`}><rect x={-5} y={8} width={11} height={46} rx={4} fill={COR.tinta} /><circle r={13} fill={COR.cinza} /><path d="M-11,4 L11,4" {...L} strokeWidth={2.2} /></g>;

export type Desenho = "notebook" | "close" | "microfone" | "sofa" | "celular";
// quadrinho 360x250; `fundo` troca o azul
export const Cena: React.FC<{ d: Desenho; pessoa: Pessoa; p: number; e?: Expr; fundo?: string }> = ({ d, pessoa, p, e, fundo = COR.azul }) => {
  const pele = pessoa.pele ?? COR.pele, cam = COR.creme, ps = Math.floor(p / 2), bal = [0, -3, 2, -2, 3, 0][ps % 6];
  const tronco = (x: number, y: number, s = 1) => <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-52,92 C-58,40 -48,10 -18,2 L22,2 C52,8 60,44 58,92 Z" fill={cam} /><path d="M-30,92 L-31,48 M36,92 L38,46" {...L} strokeWidth={2.4} /></g>;
  return (
    <g>
      <rect width={360} height={250} fill={fundo} />
      {d === "notebook" && <g>
        <Quadros /><Planta x={16} y={214} s={1.25} />
        {tronco(228, 132, 1.12)}<g transform="translate(158,14) scale(1.12)"><Cabeca pessoa={pessoa} p={p} e={e} /></g>
        {p < 3 ? <><path d="M268,212 C246,196 226,176 214,156" fill="none" stroke={pele} strokeWidth={24} strokeLinecap="round" /><Mao x={212} y={136} r={-20} pele={pele} /></>
          : <><path d="M268,206 C292,212 300,196 306,180" fill="none" stroke={pele} strokeWidth={36} strokeLinecap="round" /><Mao x={306} y={152 + bal} r={24 + bal * 3} s={1.6} pele={pele} /></>}
        <path d="M14,132 L128,136 L168,226 L44,226 Z" fill={COR.cinza} stroke={escura(COR.cinza, 0.8)} strokeWidth={2} />
        <Flor x={92} y={186} r={17} n={10} cor={COR.creme} /><path d="M164,224 L212,226" {...L} strokeWidth={4} />
        <path d="M0,226 L360,228 L360,250 L0,250 Z" fill={COR.madeira} /><path d="M0,227 L360,229" {...L} strokeWidth={3} />
      </g>}
      {d === "close" && <g><path d="M-10,250 C40,190 250,200 300,250 Z" fill={cam} /><path d="M286,250 L350,170 L360,250 Z" fill={cam} opacity={0} />
        <g transform="translate(356,-66) scale(-3.05,3.05)"><Cabeca pessoa={pessoa} p={p} e={e} t={1.7} /></g></g>}
      {d === "microfone" && <g>
        <path d="M0,118 L140,122 M0,132 L140,136 M146,0 L148,120 M158,0 L160,136 M286,0 L288,90 L360,92" {...L} strokeWidth={2.4} />
        {tronco(206, 130, 1.25)}<g transform="translate(138,2) scale(1.18)"><Cabeca pessoa={pessoa} p={p} e={e} /></g>
        <path d="M150,232 C126,222 108,206 106,190" fill="none" stroke={pele} strokeWidth={36} strokeLinecap="round" /><g transform="translate(122,118) rotate(24) scale(1.45)"><Mic x={0} y={0} /></g><Mao x={104} y={172} r={-14} pele={pele} s={1.6} />
        <path d="M296,232 C312,214 300,196 292,184" fill="none" stroke={pele} strokeWidth={38} strokeLinecap="round" /><Mao x={284} y={160 + bal} r={bal * 4} pele={pele} s={1.8} />
        <path d="M0,226 L360,228 L360,250 L0,250 Z" fill={COR.madeira} /></g>}
      {d === "sofa" && <g>
        <Quadros /><rect x={246} y={8} width={74} height={92} fill="#fff" stroke={COR.tinta} strokeWidth={2.4} /><path d="M283,8 L283,100 M246,54 L320,54" {...L} strokeWidth={2.4} />
        <Planta x={318} y={196} s={1.7} /><rect x={296} y={192} width={44} height={42} fill={COR.madeira} />
        <path d="M24,120 C24,96 120,92 130,116 L134,200 L24,214 Z" fill={escura(COR.laranja, 0.9)} />
        {tronco(146, 124, 1.15)}<g transform="translate(86,14) scale(1.02)"><Cabeca pessoa={pessoa} p={p} e={e} /></g>
        <path d="M0,176 C40,160 160,160 176,184 L180,250 L0,250 Z" fill={COR.laranja} /><path d="M0,177 C40,161 160,161 176,185 L180,250" {...L} strokeWidth={2.6} />
        <path d="M184,232 C214,228 220,214 222,200" fill="none" stroke={pele} strokeWidth={30} strokeLinecap="round" /><g transform="translate(222,130) scale(1.35)"><Mic x={0} y={0} /></g><Mao x={222} y={186} pele={pele} s={1.35} />
        <rect x={0} y={238} width={360} height={12} fill={COR.madeira} /></g>}
      {d === "celular" && <g>
        <path d="M0,150 L360,152 M250,0 L252,60 L330,60 L330,0" {...L} strokeWidth={2.4} />
        {tronco(120, 168, 1.5)}<g transform="translate(18,2) scale(1.55)"><Cabeca pessoa={pessoa} p={p} e={{ ...e, olhar: [4, 2] }} /></g>
        <path d="M190,250 C240,240 262,214 270,190" fill="none" stroke={pele} strokeWidth={40} strokeLinecap="round" />
        <g transform={`rotate(${8 + bal * 0.5},276,120)`}><rect x={226} y={16} width={112} height={176} rx={12} fill={COR.tinta} /><rect x={237} y={30} width={90} height={146} rx={4} fill="#fff" /><Flor x={282} y={102} r={34} n={11} cor={COR.oliva} /></g>
        <Mao x={262} y={196} r={-10} s={1.7} pele={pele} /></g>}
    </g>);
};

export const florPath = (r: number, n: number) => { // pétalas redondas
  let d = ""; const q = r * 0.86;
  for (let i = 0; i < n; i++) { const a = (i / n) * 6.2832, b = ((i + 1) / n) * 6.2832; if (!i) d += `M${Math.cos(a) * q},${Math.sin(a) * q}`; const s = q * Math.sin(3.1416 / n) * 1.04; d += `A${s},${s} 0 0 1 ${Math.cos(b) * q},${Math.sin(b) * q}`; }
  return d + "Z"; };
export const Flor: React.FC<{ x: number; y: number; r: number; n?: number; cor: string }> = ({ x, y, r, n = 13, cor }) => <path transform={`translate(${x},${y})`} d={florPath(r, n)} fill={cor} />;
export const estrelaPath = (r: number) => { // estouro de 8 pontas irregulares
  const R = [1, 0.8, 0.98, 0.84, 1, 0.78, 0.95, 0.88], N = R.length; let d = "";
  for (let i = 0; i < N; i++) { const a = (i / N) * 6.2832 - 1.5, b = a + 3.1416 / N, c = b + 3.1416 / N; const P = (k: number, w: number) => `${(Math.cos(w) * k * r).toFixed(1)},${(Math.sin(w) * k * r).toFixed(1)}`;
    if (!i) d += `M${P(R[0], a)}`; d += `Q${P(0.5, a + 0.12)} ${P(0.47, b)}Q${P(0.5, c - 0.12)} ${P(R[(i + 1) % N], c)}`; }
  return d + "Z"; };

// personagem em pé, 300x470; braco 0 (na cintura/queixo) .. 1 (apontando para cima à esquerda)
export const EmPe: React.FC<{ pessoa: Pessoa; p: number; braco: number; e?: Expr }> = ({ pessoa, p, braco, e }) => {
  const pele = pessoa.pele ?? COR.pele, cam = pessoa.camisa ?? COR.camisa, cal = pessoa.calca ?? COR.azul;
  const mx = 72 - 52 * braco, my = 208 - 82 * braco;
  return (
    <g>
      <path d="M112,316 L104,432 L148,432 L160,346 L172,432 L216,432 L212,316 Z" fill={cal} /><path d="M158,344 L150,432 M118,330 Q126,344 114,352 M206,328 Q196,342 210,350" {...L} strokeWidth={3} />
      {[[104, 0], [168, 0]].map(([x], i) => <g key={i} transform={`translate(${x},432)`}><path d="M-22,26 C-24,8 -4,8 4,-2 L44,-2 L46,26 Z" fill="#fff" stroke={COR.tinta} strokeWidth={3.2} /><path d="M-24,28 L48,28" {...L} strokeWidth={8} /><path d="M4,6 L20,12 M10,0 L28,8 M18,14 L36,2" {...L} strokeWidth={2.6} /></g>)}
      {/* braço direito na cintura */}
      <path d="M210,206 C268,226 268,282 214,296" fill="none" stroke={pele} strokeWidth={42} strokeLinecap="round" strokeLinejoin="round" /><path d="M226,190 C294,212 296,296 222,317 M206,284 L194,288 M208,294 L196,298" {...L} strokeWidth={3} />
      <path d="M92,196 C114,176 206,174 236,196 L216,252 L214,324 L108,324 L110,246 Z" fill={cam} /><path d="M112,244 L108,322 L214,324 M212,248 L226,196" {...L} strokeWidth={3} />
      {/* braço que aponta */}
      <path d={`M116,214 Q${70 - 6 * braco},${268 - 54 * braco} ${mx},${my}`} fill="none" stroke={pele} strokeWidth={40} strokeLinecap="round" />
      <path d={`M124,212 L${108 - 6 * braco},${228 - 14 * braco}`} fill="none" stroke={cam} strokeWidth={60} strokeLinecap="round" />
      <Mao x={mx} y={my - 16} r={-4 - 6 * braco} s={1.95} pele={pele} aponta={braco > 0.4} />
      <g transform="translate(56,-14) scale(1.84)"><Cabeca pessoa={pessoa} p={p} e={e} t={2.4} /></g>
    </g>);
};

export type Risco = { linha: number; de?: number; ate?: number; cor: keyof typeof COR; at: number };
// folha escrita 330x500; riscos = marca-texto por linha (0..10)
export const Folha: React.FC<{ titulo: string; riscos: Risco[]; t: number }> = ({ titulo, riscos, t }) => (
  <g>
    <path d="M18,6 Q160,30 322,2 C300,170 330,330 350,476 Q200,462 92,520 C30,350 -8,180 18,6 Z" fill="#fff" stroke="#A9ABB5" strokeWidth={4} />
    <g transform="translate(182,92) rotate(-3)"><text textAnchor="middle" style={{ fontFamily: "Rabisco Mao", fontSize: 58, letterSpacing: 3 }} fill={COR.tinta}>{titulo}</text></g>
    {Array.from({ length: 11 }, (_, i) => { const y = 138 + i * 32, x0 = 48 + i * 4.6, w = 252; 
      return <g key={i} transform={`rotate(-8,${x0},${y})`}>
        {riscos.filter((r) => r.linha === i).map((r, k) => { const q = [0.35, 0.75, 1][Math.max(0, Math.min(2, Math.floor((t - r.at) / 0.08)))], a = r.de ?? 0, b = r.ate ?? 1;
          return t >= r.at ? <path key={k} d={`M${x0 + w * a},${y} L${x0 + w * (a + (b - a) * q)},${y}`} stroke={COR[r.cor]} strokeWidth={27} strokeLinecap="round" /> : null; })}
        {[[0, 0.3], [0.38, 0.62], [0.7, i % 4 === 3 ? 0.78 : 1]].map(([a, b], k) => { let d = `M${x0 + w * a},${y}`; const n = Math.round((b - a) * 16); for (let j = 1; j <= n; j++) d += `q3.6,${j % 2 ? -8 : 8} 7.4,0 q${2},1 ${w * (b - a) / n - 7.4},0`; return <path key={k} d={d} {...L} strokeWidth={4} />; })}
      </g>; })}
  </g>);
