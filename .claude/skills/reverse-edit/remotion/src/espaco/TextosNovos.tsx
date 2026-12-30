// Textos da 2ª referência (Zache, "How I write them"): pula, palavra, mini, chao, parede, rabisco, trilha, serifa, emojis.
import React from "react";
import { Easing, interpolate } from "remotion";
import { AM, AM_BARRA, BR, FPS, Letras, Pal, W, brilho, cl, larg, prog, resto, rnd, sans, tinta, useT } from "./base";

export type TextoNovo =
  | { tipo: "pula"; texto: string; t: number; am?: boolean }                                        // x,y = centro; letras gordas dançando no peito
  | { tipo: "palavra"; palavras: Pal[]; ate?: number }                                              // uma palavra por vez, no centro do peito
  | { tipo: "mini"; palavras: Pal[]; ate?: number }                                                 // legenda pequena dentro das cenas; "novo" recomeça o grupo
  | { tipo: "chao"; texto: string; t: number; larg: number; alt: number; topo?: number; antes?: Pal[] }  // palavra pintada na mesa ou no chão; topo = quanto estreita (0,75)
  | { tipo: "parede"; texto: string; t: number; alt?: number; larg?: number }                       // letras altíssimas; use com "atras": true
  | { tipo: "rabisco"; linhas: Pal[] }                                                              // título com barra amarela e rabiscos; x,y = centro do topo
  | { tipo: "trilha"; palavras: Pal[]; passo?: number; zig?: number }                               // uma palavra acima da outra; a câmera sobe junto
  | { tipo: "serifa"; palavras: Pal[]; cor?: string; corAm?: string; sombra?: boolean; entre?: number }  // pilha serifada: gorda + itálica fina
  | { tipo: "emojis"; itens: { e: string; t: number; x: number; y: number; tam?: number; rot?: number }[] };
export const TIPOS_NOVOS = ["pula", "palavra", "mini", "chao", "parede", "rabisco", "trilha", "serifa", "emojis"];

const Emoji: React.FC<{ e: string; tam: number }> = ({ e, tam }) => <span style={{ fontFamily: "'Apple Color Emoji','Noto Color Emoji'", fontSize: tam, lineHeight: 1, filter: "drop-shadow(0 6px 10px rgba(0,0,0,.45))" }}>{e}</span>;

const Pula: React.FC<{ b: Extract<TextoNovo, { tipo: "pula" }>; tam: number }> = ({ b, tam }) => {
  const t = useT(), ls = [...b.texto], n = ls.length, meio = (n - 1) / 2;
  const est = ls.map((_, i) => { const u = n > 1 ? (i - meio) / Math.max(1, meio) : 0, ponta = Math.abs(u) > 0.99; return { u, s: ponta ? 1.12 : i % 2 ? 0.8 : 0.96, r: u * 17 - 6 + (i % 2 ? 5 : -5) * (ponta ? 1 : 0.7) }; });
  const wd = est.map((e, i) => larg(ls[i], tam * e.s) + tam * 0.16), tot = wd.reduce((a, v) => a + v, 0); let x = -tot / 2;
  return <>{ls.map((c, i) => { const e = est[i], cx = x + wd[i] / 2; x += wd[i]; const q = resto(t, b.t, i, 1.4, 0.3); if (q == null) return null;
    const bal = Math.sin((t - b.t) * 5 + i * 1.3) * 2.2;
    return <span key={i} style={{ position: "absolute", left: cx, top: e.u * e.u * tam * 0.16 - e.u * tam * 0.1, ...sans, fontSize: tam * e.s, transform: `translate(-50%,-50%) translateY(${q * tam * 1.1}px) rotate(${e.r + bal + q * 40}deg) scale(${1 - q * 0.75})`, filter: q > 0.03 ? `blur(${q * 12}px)` : undefined, ...tinta(t, b.t, b.am) }}>{c}</span>; })}</>;
};

const atual = (ps: Pal[], t: number) => { let k = -1; ps.forEach((p, i) => { if (t >= p.t - 1 / FPS) k = i; }); return k; };
const Palavra: React.FC<{ b: Extract<TextoNovo, { tipo: "palavra" }>; tam: number }> = ({ b, tam }) => {
  const t = useT(), k = atual(b.palavras, t); if (k < 0 || (b.ate != null && t >= b.ate)) return null; const w = b.palavras[k], p = prog(t, w.t + 2 / FPS, 4), s = tam * (w.tam ? w.tam / tam : 1);
  return <div style={{ ...sans, fontSize: s, letterSpacing: "-0.03em", transform: `translate(-50%,-50%) scale(${1.1 - 0.1 * p})`, filter: p < 0.9 ? `blur(${(1 - p) * 5}px)` : undefined, ...tinta(t, w.t, w.am) }}>{w.p}</div>;
};
const Mini: React.FC<{ b: Extract<TextoNovo, { tipo: "mini" }>; tam: number }> = ({ b, tam }) => {
  const t = useT(), k = atual(b.palavras, t); if (k < 0 || (b.ate != null && t >= b.ate)) return null; let i0 = k; while (i0 > 0 && !b.palavras[i0].novo) i0--;
  return <div style={{ ...sans, fontWeight: 500, letterSpacing: "-0.01em", fontSize: tam, transform: "translate(-50%,-50%)", display: "flex", gap: tam * 0.26, textShadow: "0 0 14px rgba(0,0,0,.9)" }}>
    {b.palavras.slice(i0, k + 1).map((w, i) => { const p = prog(t, w.t + 1 / FPS, 5); return <span key={i} style={{ color: w.am ? AM : BR, opacity: p, filter: p < 0.95 ? `blur(${(1 - p) * 5}px)` : undefined, textShadow: `0 0 12px rgba(0,0,0,.8)${w.am ? ", 0 0 18px rgba(250,255,20,.45)" : ""}` }}>{w.p}</span>; })}</div>;
};

// Projeção de verdade (homografia): a letra estica para perto da câmera, como tinta na mesa.
const Chao: React.FC<{ b: Extract<TextoNovo, { tipo: "chao" }> }> = ({ b }) => {
  const t = useT(), n = (t - b.t) * FPS + LEAD_CHAO; if (n < 0) return null;
  const cres = interpolate(n, [0, 16], [0.42, 1], { ...cl, easing: Easing.out(Easing.cubic) }), desce = interpolate(n, [0, 7], [1, 0], { ...cl, easing: Easing.out(Easing.cubic) });
  const tam = 300, w = larg(b.texto, tam, "400 1px Anton"), capa = tam * 0.88, hh = 1000, wt = b.larg * (b.topo ?? 0.75), H2 = b.alt * cres;
  const a = wt / w, bb = b.larg / w, c = (a / bb - 1) / hh, e = (H2 * (1 + c * hh)) / hh, luz = interpolate(n, [0, 20], [1, 0], cl);
  const m = `matrix3d(${a},0,0,0, 0,${e},0,${c}, 0,0,1,0, 0,${desce * b.alt * 0.75},0,1)`;
  return <>
    <div style={{ position: "absolute", left: 0, top: 0, width: 0, height: 0, transformOrigin: "0 0", transform: m, filter: desce > 0.1 ? "url(#mby2)" : undefined }}>
      <div style={{ position: "absolute", left: -w / 2, top: 0, width: w, height: hh, WebkitMaskImage: `linear-gradient(#000 ${50 + luz * 45}%,rgba(0,0,0,${luz * 0.8}) 99%)` }}>
        <svg width={w} height={hh} style={{ overflow: "visible", filter: `url(#tosco) drop-shadow(0 0 ${14 + luz * 26}px rgba(255,230,0,${0.25 + luz * 0.5}))` }}>
          <defs><linearGradient id="chaog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={`color-mix(in srgb,#FFFF10 ${luz * 100}%,#E2D20C)`} /><stop offset=".5" stopColor={`color-mix(in srgb,#FFFF10 ${luz * 100}%,#F3E20C)`} /><stop offset="1" stopColor="#E9B90A" /></linearGradient></defs>
          <g transform={`scale(1 ${hh / capa})`}><text x={0} y={capa} fontFamily="Anton" fontSize={tam} fill="url(#chaog)" opacity={0.95}>{b.texto}</text></g></svg></div></div>
    {b.antes && <div style={{ position: "absolute", left: -wt / 2, top: -b.larg * 0.115, ...sans, fontWeight: 500, fontSize: b.larg * 0.088, display: "flex", gap: b.larg * 0.024, color: BR, textShadow: "0 0 12px rgba(0,0,0,.6)" }}>{b.antes.map((p, i) => <span key={i} style={{ opacity: prog(t, p.t, 6), filter: `blur(${(1 - prog(t, p.t, 6)) * 6}px)` }}>{p.p}</span>)}</div>}
  </>;
};
const LEAD_CHAO = 4;

const Parede: React.FC<{ b: Extract<TextoNovo, { tipo: "parede" }> }> = ({ b }) => {
  const t = useT(), ls = [...b.texto], n = ls.length, L = b.larg ?? W * 1.06, A = b.alt ?? 900, tam = 300, wd = ls.map((c) => larg(c, tam, "400 1px Anton")), tot = wd.reduce((a, v) => a + v, 0), k = L / tot; let x = -L / 2;
  return <>{ls.map((c, i) => { const u = n > 1 ? (i / (n - 1)) * 2 - 1 : 0, w = wd[i] * k, x0 = x; x += w; const q = resto(t, b.t, i, 1.2, 0.34); if (q == null) return null; const h = A * (1 + 0.24 * u * u);
    return <svg key={i} width={w} height={h} style={{ position: "absolute", left: x0, top: -h, overflow: "visible", transformOrigin: "50% 100%", transform: `translateY(${q * A}px) skewX(${-u * 7}deg)`, filter: q > 0.02 ? `url(#mby${q > 0.3 ? 4 : q > 0.1 ? 2 : 0})` : undefined }}>
      <g transform={`scale(${k * 0.97} ${h / (tam * 0.88)})`}><text x={0} y={tam * 0.88} fontFamily="Anton" fontSize={tam} fill={`color-mix(in srgb,#FFFF14 ${q * 100}%,#F5E10A)`}>{c}</text></g></svg>; })}</>;
};

// Título da série: letra nasce amarela e achatada, passa pelo vermelho e fica branca (medido em 27,6 a 29,3 s)
const LetraTit: React.FC<{ c: string; at: number; fim: string }> = ({ c, at, fim }) => { const t = useT(), n = (t - at) * FPS + 2; if (n < 0) return <span style={{ opacity: 0, whiteSpace: "pre" }}>{c}</span>;
  const p = interpolate(n, [0, 7], [0, 1], { ...cl, easing: Easing.out(Easing.back(1.8)) }), cor = n < 2 ? "#F7D51D" : n < 5 ? "#E3122B" : fim;
  return <span style={{ display: "inline-block", whiteSpace: "pre", color: cor, transformOrigin: "50% 100%", transform: `translateY(${(1 - p) * 0.75}em) scale(${1 + (1 - p) * 0.7},${0.25 + 0.75 * p}) rotate(${(1 - p) * 14}deg)` }}>{c}</span>; };
const Rabisco: React.FC<{ b: Extract<TextoNovo, { tipo: "rabisco" }>; tam: number }> = ({ b, tam: tam0 }) => {   // encolhe sozinho para caber
  const t = useT(), t0 = b.linhas[0].t, cabe = Math.min(1, 860 / Math.max(...b.linhas.map((l, i) => [...l.p.toUpperCase()].reduce((a, c) => a + larg(c, 1, "italic 900 1px Mona") + 0.02, 0) * (l.tam ?? tam0 * (i ? 1.16 : 0.84))))), tam = tam0 * cabe, wds = b.linhas.map((l, i) => { const s = l.tam ? l.tam * cabe : tam * (i ? 1.16 : 0.84); return { s, w: [...l.p.toUpperCase()].reduce((a, c) => a + larg(c, s, "italic 900 1px Mona") + s * 0.02, 0) }; }), LW = Math.max(...wds.map((x) => x.w)), alt = wds.reduce((a, x) => a + x.s * 1.32, 0);
  const tr = (at: number, d = 0.3) => interpolate(t, [at, at + d], [0, 1], { ...cl, easing: Easing.out(Easing.quad) });
  const Risco = ({ d, at, cor = "#F7C81D", l = 6 }: { d: string; at: number; cor?: string; l?: number }) => { const p = tr(at); return p > 0 ? <path d={d} fill="none" stroke={cor} strokeWidth={l} strokeLinecap="round" pathLength={1} strokeDasharray="1 2" strokeDashoffset={1 - p} /> : null; };
  const ast = prog(t, t0, 9), gira = (t - t0) * 40, ult = b.linhas.length - 1, tU = b.linhas[ult].t; let y = 0;
  return <div style={{ position: "relative", width: 0, height: 0 }}>
    {b.linhas.map((l, i) => { const { s, w } = wds[i], y0 = y; y += s * 1.32; const barra = i === 1 && b.linhas.length > 1, pb = prog(t, l.t, 8), ls = [...l.p.toUpperCase()], dur = Math.min(0.9, ((b.linhas[i + 1]?.t ?? l.t + 0.8) - l.t) * 0.9);
      return <div key={i} style={{ position: "absolute", left: -w / 2, top: y0, width: w, height: s * 1.14, whiteSpace: "pre" }}>
        {barra && <svg width={w + s * 0.7} height={s * 1.2} viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", left: -s * 0.35, top: -s * 0.04, clipPath: `inset(-5% ${(1 - pb) * 100}% -5% 0)` }}><path d="M0.6 5 L99 1 L100 93 L99.3 95 L0 99Z" fill={AM_BARRA} /></svg>}
        <div style={{ position: "absolute", left: 0, top: 0, fontFamily: "Mona", fontStyle: "italic", fontWeight: 900, fontSize: s, lineHeight: 1.14, letterSpacing: "0.02em", textShadow: barra ? undefined : "0 3px 12px rgba(0,0,0,.5)" }}>{ls.map((c, j) => <LetraTit key={j} c={c} at={l.t + (j / ls.length) * dur} fim={barra ? "#0b0b0b" : "#fff"} />)}</div></div>; })}
    <svg width={1} height={1} style={{ position: "absolute", overflow: "visible" }}>
      <g transform={`translate(${-wds[0].w / 2 - tam * 0.62} ${tam * 0.42}) rotate(${gira}) scale(${ast})`}>{Array.from({ length: 8 }, (_, i) => <ellipse key={i} rx={tam * 0.09} ry={tam * 0.24} cy={-tam * 0.24} transform={`rotate(${i * 45})`} fill="#F7C81D" />)}</g>
      {[-58, -32, -8].map((a, i) => { const r = (a - 90) * Math.PI / 180, cx = -wds[0].w / 2 + tam * 0.5; return <Risco key={i} at={t0 + 0.2 + i * 0.04} d={`M${cx + Math.cos(r) * tam * 0.3} ${Math.sin(r) * tam * 0.3} l${Math.cos(r) * tam * 0.26} ${Math.sin(r) * tam * 0.26}`} />; })}
      {[20, 48, 76].map((a, i) => { const r = (a - 90) * Math.PI / 180; return <Risco key={i} at={(b.linhas[1]?.t ?? t0) + 0.5 + i * 0.04} d={`M${LW / 2 + Math.cos(r) * tam * 0.34} ${tam * 0.7 + Math.sin(r) * tam * 0.34} l${Math.cos(r) * tam * 0.24} ${Math.sin(r) * tam * 0.24}`} />; })}
      <g opacity={tr(t0 + 0.3)}>{Array.from({ length: 9 }, (_, i) => <circle key={i} cx={(rnd(i, 4) - 0.5) * LW * 1.12} cy={i % 3 ? -tam * (0.35 + rnd(i, 9) * 0.5) : alt * rnd(i, 2)} r={4 + rnd(i) * 4} fill={i % 2 ? "#fff" : "#F7C81D"} />)}</g>
      {ult > 0 && (() => { const { s, w } = wds[ult], cy = alt - s * 0.78, rx = w / 2 + s * 0.5, ry = s * 0.8; return <><Risco at={tU + 0.35} l={7} d={`M${rx * 0.9} ${cy - ry * 0.6} C${rx * 0.2} ${cy - ry * 1.3},${-rx * 1.1} ${cy - ry},${-rx} ${cy} C${-rx * 0.9} ${cy + ry * 1.1},${rx * 0.7} ${cy + ry * 1.2},${rx} ${cy + ry * 0.1} C${rx * 1.02} ${cy - ry * 0.8},${rx * 0.4} ${cy - ry},${rx * 0.1} ${cy - ry * 0.95}`} /></>; })()}
    </svg></div>;
};

const Trilha: React.FC<{ b: Extract<TextoNovo, { tipo: "trilha" }>; tam: number }> = ({ b, tam }) => { const t = useT(), ps = b.passo ?? 200, z = b.zig ?? 60;
  return <>{b.palavras.map((w, i) => { const prox = b.palavras[i + 1]?.t, v = prox == null ? 0 : interpolate(t, [prox + 0.05, prox + 0.5], [0, 1], cl);
    return <div key={i} style={{ position: "absolute", left: (w.dx ?? (i % 2 ? -z : z)), top: -i * ps, ...sans, fontSize: w.tam ?? tam, transform: `translate(-50%,-50%) rotate(${i % 2 ? -9 : -5}deg)`, opacity: 1 - v * 0.45, filter: v > 0.03 ? `blur(${v * 9}px)` : undefined, ...tinta(t, w.t, w.am) }}><Letras s={w.p} at={w.t} dir={3} longe={120} /></div>; })}</>; };

const Serifa: React.FC<{ b: Extract<TextoNovo, { tipo: "serifa" }>; tam: number }> = ({ b, tam }) => { const t = useT(), cor = b.cor ?? "#DDF4F0"; const lin: Pal[][] = []; b.palavras.forEach((p) => p.cola && lin.length ? lin[lin.length - 1].push(p) : lin.push([p]));
  const som = b.sombra === false ? undefined : Array.from({ length: 9 }, (_, i) => `${i * 2.2}px ${i * 3.2}px ${i * 2.4}px rgba(4,40,70,${(0.2 - i * 0.018).toFixed(3)})`).join(",");
  return <>{lin.map((l, k) => { const alto = Math.max(...l.map((p) => p.tam ?? (p.italico ? tam * 0.6 : tam)));
    return <div key={k} style={{ marginLeft: (l[0].dx ?? 0) * tam, height: alto * (b.entre ?? 0.7), transform: `translateY(${-alto * 0.3 + tam * 0.3}px)`, display: "flex", alignItems: "baseline", gap: alto * 0.2 }}>{l.map((w, i) => { const s = w.tam ?? (w.italico ? tam * 0.6 : tam);
      return <span key={i} style={{ fontFamily: "Playfair", fontWeight: w.italico ? 500 : 900, fontStyle: w.italico ? "italic" : "normal", fontSize: s, lineHeight: 1, letterSpacing: w.italico ? "-0.01em" : "-0.045em", whiteSpace: "pre", color: w.am ? b.corAm ?? AM : cor, textShadow: w.am && b.sombra === false ? brilho(true) : som }}>
        {[...w.p].map((c, j) => { const p = prog(t, w.t + (j * 0.9) / FPS, 11), q = 1 - p; return <span key={j} style={{ display: "inline-block", whiteSpace: "pre", opacity: p, transform: q > 0.01 ? `translateY(${q * 0.22}em)` : undefined, filter: q > 0.03 ? `blur(${q * 12}px)` : undefined }}>{c}</span>; })}</span>; })}</div>; })}</>; };

export const TextoNovoV: React.FC<{ b: TextoNovo & { tam?: number } }> = ({ b }) => { const t = useT();
  switch (b.tipo) {
    case "pula": return <Pula b={b} tam={b.tam ?? 210} />;
    case "palavra": return <Palavra b={b} tam={b.tam ?? 104} />;
    case "mini": return <Mini b={b} tam={b.tam ?? 40} />;
    case "chao": return <Chao b={b} />;
    case "parede": return <Parede b={b} />;
    case "rabisco": return <Rabisco b={b} tam={b.tam ?? 80} />;
    case "trilha": return <Trilha b={b} tam={b.tam ?? 118} />;
    case "serifa": return <Serifa b={b} tam={b.tam ?? 190} />;
    case "emojis": return <>{b.itens.map((it, i) => { const q = resto(t, it.t, 0, 1, 0.38); if (q == null) return null; const s = Math.sin((t + i) * 2.4);
      return <div key={i} style={{ position: "absolute", left: it.x, top: it.y + s * 10, transform: `translate(-50%,-50%) translateY(${q * 90}px) rotate(${(it.rot ?? 0) + s * 5}deg) scale(${1 - q * 0.6})`, opacity: 1 - q, filter: q > 0.04 ? `blur(${q * 10}px)` : undefined }}><Emoji e={it.e} tam={it.tam ?? 120} /></div>; })}</>;
  }
};
