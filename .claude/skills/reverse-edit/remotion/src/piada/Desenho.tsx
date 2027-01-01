import React from "react";
// Desenhos a traço do estilo piada-visual. Unidade: menor lado do quadro = 1000, origem no centro.
export type Pose = "parado" | "pensa" | "ombros" | "aponta" | "oferece" | "bebe" | "caido" | "costas" | "comemora";
export type Peca = { x?: number; y?: number; s?: number; giro?: number; espelha?: boolean; em?: number; ate?: number; cor?: string; esp?: number } & (
  | { p: "boneco"; pose: Pose; chapeu?: boolean; oculos?: boolean; gravata?: string; rosto?: string }
  | { p: "placa"; texto: string }                         // nome de jogador (Monocraft)
  | { p: "texto"; texto: string; tam?: number; tinta?: string }
  | { p: "balao"; texto: string; tam?: number }
  | { p: "papel"; linhas: string[]; tam?: number; estrela?: number }  // etiqueta de preço, conta, cartaz
  | { p: "xicara" | "porta" | "mesa" | "bateria" | "tv" | "raios" | "seta" | "estante" | "moita" | "sombra" | "maleta"; texto?: string; nivel?: number }
  | { p: "relogio"; hora: string }
  | { p: "traco"; d: string; preenche?: string }          // qualquer desenho em caminho SVG
  | { p: "img"; src: string; w: number; inverte?: boolean }           // ilustração pronta (traço preto, fundo branco ou transparente)
  | { p: "video"; src: string; w: number; h: number; ini?: number; vel?: number }   // recorte com transparência (.webm) dentro do desenho
);
type P2 = [number, number];
const L = (pts: P2[]) => "M" + pts.map((p) => p.join(",")).join("L");
// corpo em linhas-guia: [pontos, largura]. Contorno = tudo grosso na tinta e depois tudo fino no fundo.
const PERNAS: [P2[], number][] = [[[[-24, 285], [-30, 480], [-34, 560], [-70, 566]], 36], [[[24, 285], [30, 480], [34, 560], [70, 566]], 36]];
const TRONCO: [P2[], number][] = [[[[0, 45], [0, 110]], 30], [[[-22, 122], [-20, 285]], 52], [[[22, 122], [20, 285]], 52]];
const PARADO_E: [P2[], number] = [[[-44, 122], [-68, 205], [-74, 318]], 28], PARADO_D: [P2[], number] = [[[44, 122], [68, 205], [74, 318]], 28];
const POSES: Record<Exclude<Pose, "costas">, { c?: P2; m: [P2[], number][]; maos: P2[]; dedos?: P2[][]; pernas?: [P2[], number][] }> = {
  parado: { m: [PARADO_E, PARADO_D], maos: [[-75, 328], [75, 328]] },
  pensa: { m: [[[[-44, 122], [-74, 215], [22, 262]], 28], [[[44, 122], [104, 250], [58, 84]], 28]], maos: [[30, 262], [54, 72]] },
  ombros: { m: [[[[-44, 122], [-102, 236], [-172, 128]], 28], [[[44, 122], [102, 236], [172, 128]], 28]], maos: [[-180, 120], [180, 120]], dedos: [[[-180, 120], [-188, 82]], [[-184, 118], [-232, 92]], [[-184, 122], [-240, 112]], [[-184, 126], [-234, 132]], [[180, 120], [188, 82]], [[184, 118], [232, 92]], [[184, 122], [240, 112]], [[184, 126], [234, 132]]] },
  aponta: { m: [PARADO_E, [[[44, 122], [92, 222], [146, 118]], 28]], maos: [[-75, 328], [150, 106]], dedos: [[[146, 106], [152, 52]], [[142, 110], [124, 92]]] },
  oferece: { m: [PARADO_E, [[[44, 122], [100, 214], [196, 176]], 28]], maos: [[-75, 328], [208, 172]], dedos: [[[208, 172], [222, 138]], [[212, 172], [264, 160]], [[212, 176], [268, 178]], [[210, 180], [260, 194]]] },
  bebe: { m: [PARADO_E, [[[44, 122], [122, 178], [96, 60]], 28]], maos: [[-75, 328], [98, 50]] },
  comemora: { m: [[[[-44, 122], [-112, 40], [-98, -96]], 28], [[[44, 122], [112, 40], [98, -96]], 28]], maos: [[-98, -108], [98, -108]] },
  caido: { c: [26, 34], m: [[[[-44, 132], [-64, 232], [-52, 352]], 28], [[[44, 132], [74, 236], [66, 356]], 28]], maos: [[-52, 366], [68, 370]] },
};
export const Boneco: React.FC<Extract<Peca, { p: "boneco" }> & { tinta: string; fundo: string; e: number }> = ({ pose, tinta, fundo, e, chapeu, oculos, gravata }) => {
  if (pose === "costas") return <g stroke={tinta} strokeWidth={e} fill={fundo} strokeLinecap="round" strokeLinejoin="round">
    <path d="M-330,560 C-320,330 -210,250 -70,232 L-66,150 L66,150 L70,232 C210,250 320,330 330,560" /><path d="M-200,560 L-172,440 L-160,560 M200,560 L172,440 L160,560" /><circle r={190} cy={-10} /></g>;
  const q = POSES[pose], c = q.c ?? [0, 0], seg = [...(q.pernas ?? PERNAS), ...TRONCO, ...q.m, ...(q.dedos ?? []).map((d): [P2[], number] => [d, 11])];
  const passa = (cor: string, mais: number) => <g stroke={cor} fill="none" strokeLinecap="round" strokeLinejoin="round">
    {seg.map(([p, w], i) => <path key={i} d={L(p)} strokeWidth={w + mais} />)}{q.maos.map((m, i) => <circle key={"m" + i} cx={m[0]} cy={m[1]} r={(22 + mais / 2) / 1} fill={cor} stroke="none" />)}</g>;
  return <g>
    {passa(tinta, e * 2)}{passa(fundo, 0)}
    <circle cx={c[0]} cy={c[1] - 18} r={74} fill={fundo} stroke={tinta} strokeWidth={e} />
    {gravata && <path d="M-9,112 L9,112 L5,128 L15,205 L0,226 L-15,205 L-5,128 Z" fill={gravata} stroke={tinta} strokeWidth={e * 0.6} />}
    {oculos && <g fill={tinta} stroke={tinta} strokeWidth={e * 0.6}><path d={`M${c[0] - 66},${c[1] - 34} h132`} /><rect x={c[0] - 52} y={c[1] - 38} width={42} height={27} rx={8} /><rect x={c[0] + 8} y={c[1] - 38} width={42} height={27} rx={8} /></g>}
    {chapeu && <g fill={fundo} stroke={tinta} strokeWidth={e} strokeLinejoin="round"><path d={`M${c[0] - 56},${c[1] - 74} C${c[0] - 52},${c[1] - 158} ${c[0] + 52},${c[1] - 158} ${c[0] + 56},${c[1] - 74} Z`} /><ellipse cx={c[0]} cy={c[1] - 72} rx={104} ry={15} /></g>}
  </g>;
};
export const MAO = "Patrick Hand";
const Txt: React.FC<{ x?: number; y?: number; t: string; tam: number; cor: string; ancora?: "middle" | "start"; forte?: boolean }> = ({ x = 0, y = 0, t, tam, cor, ancora = "middle", forte }) =>
  <text x={x} y={y} fontFamily={MAO} fontSize={tam} fill={cor} stroke={cor} strokeWidth={tam * (forte ? 0.05 : 0.014)} textAnchor={ancora} dominantBaseline="central" letterSpacing={tam * 0.02}>{t}</text>;
const estrela = (rx: number, ry: number, n = 16) => "M" + Array.from({ length: n * 2 }, (_, i) => { const a = (i * Math.PI) / n, k = i % 2 ? 0.8 : 1; return `${Math.cos(a) * rx * k},${Math.sin(a) * ry * k}`; }).join("L") + "Z";
export const Objeto: React.FC<{ c: Peca; tinta: string; fundo: string }> = ({ c, tinta, fundo }) => {
  const e = c.esp ?? 7, b = { stroke: tinta, strokeWidth: e, fill: c.cor ?? fundo, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  switch (c.p) {
    case "boneco": return <Boneco {...c} tinta={tinta} fundo={fundo} e={e} />;
    case "traco": return <path d={c.d} {...b} fill={c.preenche ?? "none"} />;
    case "texto": return <Txt t={c.texto} tam={c.tam ?? 60} cor={c.tinta ?? tinta} />;
    case "xicara": return <g {...b}><path d="M52,-28 C112,-34 108,42 42,34" fill="none" /><path d="M-60,-46 L60,-46 C58,20 42,58 0,58 C-42,58 -58,20 -60,-46 Z" /><ellipse cy={-46} rx={60} ry={13} fill={tinta} /><path d="M-24,-78 C-40,-100 -8,-112 -24,-138 M18,-78 C2,-100 34,-112 18,-138" fill="none" strokeWidth={e * 0.7} /></g>;
    case "porta": return <g {...b}><rect x={-150} y={-320} width={300} height={640} /><rect x={-172} y={-344} width={344} height={664} fill="none" /><path d="M-1400,322 H1400" fill="none" /></g>;
    case "mesa": return <g {...b}><path d="M-260,-14 H260 V14 H-260 Z M-220,16 L-232,250 M220,16 L232,250" /></g>;
    case "bateria": { const n = c.nivel ?? 0.1; return <g {...b} fill={fundo}><rect x={-250} y={-125} width={480} height={250} rx={34} /><path d="M232,-44 h38 v88 h-38 Z" />{n > 0 && <rect x={-222} y={-97} width={424 * n} height={194} rx={12} fill={c.cor ?? tinta} />}{c.texto && <Txt t={c.texto} tam={120} x={10} y={2} cor={tinta} forte />}</g>; }
    case "tv": return <g {...b}><path d="M-250,-170 L250,-150 L250,150 L-250,170 Z" /><path d="M-222,-140 L222,-122 L222,122 L-222,140 Z" fill="none" strokeWidth={e * 0.5} /><path d="M-40,160 L-52,206 M40,156 L52,206 M-110,208 H110" fill="none" />{c.texto && <Txt t={c.texto} tam={92} cor={tinta} />}</g>;
    case "raios": return <g {...b} fill="none">{Array.from({ length: 12 }, (_, i) => { const a = (i / 12) * 2 * Math.PI + 0.13, r0 = 200, r1 = i % 2 ? 330 : 276; return <path key={i} d={`M${Math.cos(a) * r0},${Math.sin(a) * r0} L${Math.cos(a) * r1},${Math.sin(a) * r1}`} />; })}</g>;
    case "seta": return <path d="M0,-52 V46 M-32,16 L0,50 L32,16" {...b} fill="none" />;
    case "maleta": return <g {...b}><path d="M-26,-40 V-60 H26 V-40" fill="none" /><rect x={-70} y={-40} width={140} height={92} rx={8} /><path d="M-70,2 H70" fill="none" strokeWidth={e * 0.6} /></g>;
    case "estante": return <g {...b} fill="none" strokeWidth={e * 0.55}><path d="M-1000,-230 H1000 M-1000,-204 H1000 M-1000,210 H1000 M-1000,234 H1000" /><path d="M-560,208 v-86 h64 v86 M-470,208 v-120 l14,-26 h24 l14,26 v120 M350,208 v-96 h80 v96 M452,208 c0,-70 90,-70 90,0" /></g>;
    case "moita": return <g {...b}><path d="M-420,300 C-470,120 -360,70 -300,110 C-300,-20 -160,-60 -100,30 C-60,-90 110,-90 130,30 C200,-50 320,0 310,110 C390,70 470,140 420,300 Z" />{[[-260, 200], [-90, 120], [60, 210], [220, 160], [330, 230], [-350, 250]].map(([x, y], i) => <path key={i} d={`M${x},${y} q20,-34 40,0 q20,-34 40,0`} fill="none" strokeWidth={e * 0.6} />)}</g>;
    case "sombra": return <ellipse rx={110} ry={12} fill={tinta} opacity={0.16} />;
    case "relogio": return <g {...b}><rect x={-270} y={-130} width={540} height={250} rx={26} /><path d="M-190,122 l-22,34 M190,122 l22,34 M-60,-132 v-22 h120 v22" /><text y={2} fontFamily="Monocraft" fontSize={150} fill={tinta} stroke="none" textAnchor="middle" dominantBaseline="central" letterSpacing={-6}>{c.hora}</text></g>;
    case "balao": { const w = (c.tam ?? 60) * c.texto.length * 0.27 + 60, h = (c.tam ?? 60) * 0.9 + 24; return <g {...b}><path d={`M${-w * 0.5},${h * 0.7} L${-w * 0.72},${h * 1.5} L${-w * 0.2},${h * 0.92} Z`} /><ellipse rx={w} ry={h} /><path d={`M${-w * 0.49},${h * 0.72} L${-w * 0.2},${h * 0.92}`} stroke={fundo} strokeWidth={e * 1.8} /><Txt t={c.texto} tam={c.tam ?? 60} cor={tinta} forte /></g>; }
    case "papel": { const t = c.tam ?? 56, w = Math.max(...c.linhas.map((l, i) => l.length * (c.estrela === i ? 1.55 : 1))) * t * 0.46 + 60, h = c.linhas.length * t * 1.32 + 44;
      return <g {...b} strokeWidth={e * 0.8}><rect x={-w / 2} y={-h / 2} width={w} height={h} />{c.linhas.map((l, i) => { const y = -h / 2 + 22 + (i + 0.5) * t * 1.32, f = c.estrela === i; return <g key={i}>{f && <path d={estrela(Math.max(t * 1.2, l.length * t * 0.4), t * 0.92)} transform={`translate(0,${y})`} fill="none" strokeWidth={e * 0.45} />}<Txt t={l} y={y} tam={f ? t * 1.15 : t} cor={tinta} forte={f} /></g>; })}</g>; }
    default: return null;
  }
};
