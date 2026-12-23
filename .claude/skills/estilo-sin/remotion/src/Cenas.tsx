import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Fundo, Globo, Icone, Kicker, Nome, Risco, TemaP, Titulo, caber, clamp, prog, useMola, useTema } from "./Base";
import { TEMAS, Y, font } from "./tokens";

// Motions de tela cheia. Os tempos (at) chegam em quadros relativos ao começo do motion.
const Tela: React.FC<{ tema?: string; dur: number; seca?: boolean; children: React.ReactNode }> = ({ tema = "escuro", dur, seca, children }) => {
  const f = useCurrentFrame(); const s = useMola(3, 16, 120);
  const z = seca ? 1 : interpolate(f, [0, dur], [1, 1.035], clamp);
  return (
    <TemaP value={TEMAS[tema]}>
      <Fundo />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ width: 960, textAlign: "center", transform: `translateY(${(1 - s) * 90}px) scale(${z * (0.92 + 0.08 * s)})` }}>{children}</div>
      </AbsoluteFill>
    </TemaP>
  );
};

type Item = { txt: string; at: number; icone?: string };

// LISTA — itens com ícone, um por palavra falada
const Linha: React.FC<Item & { ativo: boolean }> = ({ txt, at, icone, ativo }) => {
  const f = useCurrentFrame(); const t = useTema(); const p = prog(f, at, 13); const s = useMola(at + 2, 10, 220);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 30, width: 860, margin: "22px auto 0", padding: "24px 34px 24px 24px", borderRadius: 30, boxSizing: "border-box",
      background: t.cartao, border: `3px solid ${ativo ? t.destaque : t.borda}`, opacity: p, transform: `translateX(${(1 - p) * 120}px) scale(${ativo ? 1.02 : 1})` }}>
      <div style={{ width: 88, height: 88, borderRadius: 24, background: t.destaque, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${s}) rotate(${(1 - s) * -30}deg)`, flexShrink: 0 }}>
        <Icone nome={icone ?? "escudo"} tam={56} at={at + 3} cor={t.noDestaque} esp={7} />
      </div>
      <div style={{ fontFamily: font.small, fontWeight: 700, fontSize: caber(txt, 50, 680, font.small, 700), color: t.texto, whiteSpace: "nowrap" }}>{txt}</div>
    </div>
  );
};
export const Lista: React.FC<any> = ({ dur, tema, kicker, titulo, itens }) => {
  const f = useCurrentFrame(); const k = itens.filter((i: Item) => i.at <= f).length - 1;
  return (
    <Tela dur={dur} tema={tema}><Kicker txt={kicker} /><Titulo txt={titulo} /><Risco /><div style={{ height: 26 }} />
      {itens.map((i: Item, n: number) => <Linha key={n} {...i} ativo={n === k} />)}</Tela>
  );
};

// PREDIO — hospital que acende um andar (de baixo para cima) para cada estrutura citada; até 4 itens
export const Predio: React.FC<any> = ({ dur, tema, kicker, titulo, itens }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"]; const alt = itens.length > 3 ? 160 : 196;
  const Andar = ({ i, n }: { i: Item; n: number }) => {
    const sobe = prog(f, 6 + n * 4, 14), luz = prog(f, i.at, 14), s = useMola(i.at + 3, 10, 220);
    return (
      <div style={{ position: "relative", height: alt, borderTop: `4px solid ${t.linha}`, overflow: "hidden", opacity: sobe, transform: `translateY(${(1 - sobe) * 60}px)`, background: t.cartao }}>
        <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "space-evenly", alignItems: "center", opacity: 1 - luz }}>
          {[0, 1, 2, 3, 4].map((k) => <div key={k} style={{ width: 92, height: alt * 0.5, borderRadius: 12, border: `4px solid ${t.linha}` }} />)}
        </div>
        <div style={{ position: "absolute", inset: 0, background: t.destaque, clipPath: `inset(0 ${(1 - luz) * 100}% 0 0)`, display: "flex", alignItems: "center", gap: 30, padding: "0 40px" }}>
          <div style={{ width: 112, height: 112, borderRadius: 28, background: t.noDestaque, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, transform: `scale(${s})` }}><Icone nome={i.icone ?? "saude"} tam={70} at={i.at + 4} cor={t.destaque} esp={7} /></div>
          <div style={{ fontFamily: font.title, fontSize: caber(i.txt.toUpperCase(), 92, 560), lineHeight: 1, color: t.noDestaque, whiteSpace: "nowrap", paddingTop: 8 }}>{i.txt.toUpperCase()}</div>
        </div>
      </div>
    );
  };
  const topo = useMola(6 + itens.length * 4, 11, 200), chao = prog(f, 4, 16);
  return (
    <Tela dur={dur} tema={tema}>
      <Kicker txt={kicker} /><Titulo txt={titulo} max={150} />
      <div style={{ width: 800, margin: "44px auto 0" }}>
        <div style={{ display: "flex", justifyContent: "center", transform: `translateY(${(1 - topo) * 70}px) scale(${topo})`, transformOrigin: "50% 100%" }}>
          <div style={{ width: 230, height: 150, borderRadius: "34px 34px 0 0", background: t.destaque, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg viewBox="0 0 24 24" width={96}><path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z" fill={t.noDestaque} /></svg>
          </div>
        </div>
        <div style={{ borderRadius: "30px 30px 0 0", border: `4px solid ${t.destaque}`, borderBottom: "none", overflow: "hidden", display: "flex", flexDirection: "column-reverse" }}>
          {itens.map((i: Item, n: number) => <Andar key={n} i={i} n={n} />)}
        </div>
        <div style={{ height: 8, borderRadius: 8, background: t.destaque, margin: "0 -60px", transform: `scaleX(${chao})` }} />
      </div>
    </Tela>
  );
};

// CELULAR — conversa em que cada pedido do cliente é resolvido (balão entra em `at`, ✓ logo depois); até 4 itens
export const Celular: React.FC<any> = ({ dur, tema, kicker, titulo, nome = "Sin Seguros", itens }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"]; const s = useMola(4, 13, 130);
  const Pedido = ({ i }: { i: Item }) => {
    const p = useMola(i.at, 12, 210), ok = useMola(i.at + 11, 9, 240), luz = prog(f, i.at + 9, 8);
    return (
      <div style={{ display: "flex", alignItems: "center", gap: 22, margin: "0 0 28px", padding: "22px 24px", borderRadius: "34px 34px 34px 10px", background: luz > 0.5 ? t.destaque : "#2A2922", opacity: Math.min(1, p),
        transform: `translateY(${(1 - p) * 90}px) scale(${0.85 + 0.15 * p})`, transformOrigin: "0 100%" }}>
        <Icone nome={i.icone ?? "conversa"} tam={64} at={i.at + 2} cor={luz > 0.5 ? t.noDestaque : t.destaque} esp={7} />
        <div style={{ flex: 1, textAlign: "left", fontFamily: font.small, fontWeight: 700, fontSize: caber(i.txt, 42, 330, font.small, 700), color: luz > 0.5 ? t.noDestaque : "#FFFFFF", whiteSpace: "nowrap" }}>{i.txt}</div>
        <div style={{ width: 62, height: 62, borderRadius: 31, background: t.noDestaque, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${f > i.at + 10 ? ok : 0})`, flexShrink: 0 }}>
          <svg viewBox="0 0 24 24" width={38} fill="none" stroke={t.destaque} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round"><path d="M4 13l5 5L20 6" /></svg>
        </div>
      </div>
    );
  };
  return (
    <Tela dur={dur} tema={tema}>
      <Kicker txt={kicker} /><Titulo txt={titulo} max={140} />
      <div style={{ width: 660, height: 860, margin: "44px auto 0", borderRadius: 84, background: "#12110C", border: `10px solid ${t.destaque}`, boxSizing: "border-box", overflow: "hidden", transform: `translateY(${(1 - s) * 300}px) rotate(${(1 - s) * 10 - 2 + 2 * prog(f, 10, 30)}deg)`, boxShadow: "0 50px 120px rgba(0,0,0,0.55)" }}>
        <div style={{ width: 190, height: 34, borderRadius: 20, background: "#000", margin: "22px auto 0" }} />
        <div style={{ display: "flex", alignItems: "center", gap: 22, padding: "24px 36px 26px", borderBottom: "3px solid #2A2922" }}>
          <div style={{ width: 84, height: 84, borderRadius: 42, background: "#2A2922", display: "flex", alignItems: "center", justifyContent: "center" }}><Icone nome="conversa" tam={50} at={8} cor={t.destaque} esp={7} /></div>
          <div style={{ fontFamily: font.small, fontWeight: 700, fontSize: 42, color: "#FFFFFF" }}>{nome}</div>
        </div>
        <div style={{ padding: "38px 34px 0" }}>{itens.map((i: Item, n: number) => <Pedido key={n} i={i} />)}</div>
      </div>
    </Tela>
  );
};

// NUMERO — conta até o valor, com anel que fecha
export const Numero: React.FC<any> = ({ dur, tema = "amarelo", kicker, prefixo = "", valor, sufixo = "", caixa, at, caixaAt, casas = 0 }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema];
  const v = interpolate(f, [at, at + 18], [0, valor], { ...clamp, easing: Easing.out(Easing.cubic) });
  const n = (x: number) => prefixo + x.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas }) + sufixo;
  const ap = prog(f, at - 2, 10), bx = prog(f, caixaAt, 11), bate = useMola(at + 16, 7, 240);
  return (
    <Tela dur={dur} tema={tema}>
      <Kicker txt={kicker} />
      <div style={{ position: "relative", height: 700, marginTop: 20 }}>
        <svg viewBox="0 0 700 700" width={700} height={700} style={{ position: "absolute", left: 130, top: 0 }}>
          <circle cx="350" cy="350" r="318" fill="none" stroke={t.linha} strokeWidth="26" />
          <circle cx="350" cy="350" r="318" fill="none" stroke={t.destaque} strokeWidth="26" strokeLinecap="round" pathLength={1} strokeDasharray={`${prog(f, at, 24) * 0.999} 1`} transform="rotate(-90 350 350)" opacity={f >= at ? 1 : 0} />
        </svg>
        <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: font.title, fontSize: caber(n(valor), 380, 540), lineHeight: 1, color: t.titulo,
          opacity: ap, whiteSpace: "nowrap", transform: `translateY(14px) scale(${0.8 + 0.12 * ap + 0.08 * bate})` }}>{n(v)}</div>
      </div>
      <div style={{ display: "inline-block", marginTop: 30, clipPath: `inset(0 ${(1 - bx) * 100}% 0 0 round 20px)`, background: t.destaque, padding: "20px 46px 8px", fontFamily: font.title,
        fontSize: caber(caixa.toUpperCase(), 124, 840), lineHeight: 1, color: t.noDestaque, whiteSpace: "nowrap" }}>{caixa.toUpperCase()}</div>
    </Tela>
  );
};

// COMPARAR — SEM x COM
export const Comparar: React.FC<any> = ({ dur, tema, kicker, titulo, esq, dir }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"];
  const Col = ({ c, bom }: any) => {
    const p = prog(f, c.at, 14); const cor = bom ? t.noDestaque : t.texto;
    return (
      <div style={{ flex: 1, borderRadius: 40, padding: "42px 26px 46px", background: bom ? t.destaque : t.cartao, border: `3px solid ${bom ? t.destaque : t.borda}`, opacity: p,
        transform: `translateX(${(1 - p) * (bom ? 160 : -160)}px)` }}>
        <div style={{ display: "flex", justifyContent: "center" }}><Icone nome={c.icone} tam={170} at={c.at + 3} cor={bom ? cor : t.suave} /></div>
        <div style={{ fontFamily: font.title, fontSize: caber(c.titulo.toUpperCase(), 92, 380), color: cor, lineHeight: 1, margin: "30px 0 10px", whiteSpace: "nowrap" }}>{c.titulo.toUpperCase()}</div>
        {c.itens.map((i: Item, n: number) => {
          const q = prog(f, i.at, 12);
          return (
            <div key={n} style={{ display: "flex", gap: 16, alignItems: "center", textAlign: "left", marginTop: 24, minHeight: 84, fontFamily: font.small, fontWeight: 600, fontSize: 36, lineHeight: 1.15, color: cor, opacity: q, transform: `translateY(${(1 - q) * 24}px)` }}>
              <svg viewBox="0 0 24 24" width={44} style={{ flexShrink: 0 }} fill="none" stroke={cor} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round"><path d={((i as any).ok ?? bom) ? "M4 13l5 5L20 6" : "M6 6l12 12M18 6L6 18"} /></svg>{i.txt}
            </div>
          );
        })}
      </div>
    );
  };
  return <Tela dur={dur} tema={tema}><Kicker txt={kicker} /><Titulo txt={titulo} /><Risco /><div style={{ display: "flex", gap: 26, marginTop: 44 }}><Col c={esq} /><Col c={dir} bom /></div></Tela>;
};

// PASSOS — caminho em S (curva do globo) que se desenha de um passo ao outro
export const Passos: React.FC<any> = ({ dur, tema, kicker, titulo, itens }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"]; const n = itens.length, dy = 270;
  const X = (i: number) => (i % 2 ? 760 : 200);
  const seg = (i: number) => `M${X(i)} ${110 + i * dy} C${X(i)} ${110 + i * dy + 170} ${X(i + 1)} ${110 + (i + 1) * dy - 170} ${X(i + 1)} ${110 + (i + 1) * dy}`;
  return (
    <Tela dur={dur} tema={tema}><Kicker txt={kicker} /><Titulo txt={titulo} /><Risco />
      <div style={{ position: "relative", height: 220 + (n - 1) * dy, marginTop: 30 }}>
        <svg width={960} height={220 + (n - 1) * dy} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} fill="none" strokeLinecap="round">
          {itens.slice(1).map((it: Item, i: number) => {
            const p = interpolate(f, [itens[i].at + 6, Math.max(itens[i].at + 12, it.at + 2)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
            return <g key={i}><path d={seg(i)} stroke={t.linha} strokeWidth={14} /><path d={seg(i)} stroke={t.destaque} strokeWidth={14} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} opacity={p > 0 ? 1 : 0} /></g>;
          })}
        </svg>
        {itens.map((it: Item, i: number) => <Passo key={i} it={it} i={i} x={X(i)} y={110 + i * dy} />)}
      </div>
    </Tela>
  );
};
const Passo: React.FC<{ it: Item; i: number; x: number; y: number }> = ({ it, i, x, y }) => {
  const f = useCurrentFrame(); const t = useTema(); const s = useMola(it.at, 10, 200), p = prog(f, it.at + 4, 12); const dir = i % 2;
  return (
    <>
      <div style={{ position: "absolute", left: x - 90, top: y - 90, width: 180, height: 180, borderRadius: 90, background: t.destaque, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${s})`, boxShadow: `0 0 0 14px ${t.bg}` }}>
        <Icone nome={it.icone ?? "escudo"} tam={100} at={it.at + 3} cor={t.noDestaque} esp={6} />
      </div>
      <div style={{ position: "absolute", top: y - 76, ...(dir ? { right: 960 - x + 125, textAlign: "right" } : { left: x + 125, textAlign: "left" }), opacity: p, transform: `translateX(${(1 - p) * (dir ? 40 : -40)}px)` }}>
        <div style={{ fontFamily: font.title, fontSize: 58, lineHeight: 1, color: t.destaque }}>{`PASSO ${i + 1}`}</div>
        <div style={{ fontFamily: font.title, fontSize: caber(it.txt.toUpperCase(), 100, 540), lineHeight: 1, color: t.titulo, whiteSpace: "nowrap" }}>{it.txt.toUpperCase()}</div>
      </div>
    </>
  );
};

// PROTECAO — o bem no centro, as faixas do globo se fecham em volta e os riscos batem e voltam
export const Protecao: React.FC<any> = ({ dur, tema, kicker, titulo, icone, fechaAt, riscos }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"]; const R = 285, cx = 480, cy = 480;
  return (
    <Tela dur={dur} tema={tema}><Kicker txt={kicker} /><Titulo txt={titulo} /><Risco />
      <div style={{ position: "relative", height: 960, marginTop: 6 }}>
        <svg width={960} height={960} style={{ position: "absolute", inset: 0, overflow: "visible" }} fill="none" strokeLinecap="round">
          {[0, 1, 2].map((i) => {
            const p = prog(f, fechaAt + i * 4, 22); const r = R - i * 34;
            const pulso = riscos.reduce((a: number, k: Item) => a + (f >= k.at + 8 ? Math.exp(-(f - k.at - 8) / 5) : 0), 0);
            return <circle key={i} cx={cx} cy={cy} r={r + pulso * 9} stroke={t.destaque} strokeWidth={18 - i * 5} opacity={(f >= fechaAt ? 1 : 0) * (1 - i * 0.28)} pathLength={1} strokeDasharray={`${p * (1 - i * 0.1)} 1`} transform={`rotate(${-90 + i * 120 + f * (i % 2 ? -0.5 : 0.5)} ${cx} ${cy})`} />;
          })}
        </svg>
        <div style={{ position: "absolute", left: cx - 125, top: cy - 125 }}><Icone nome={icone} tam={250} at={8} cor={t.titulo} esp={4.5} /></div>
        {riscos.map((k: Item, i: number) => {
          const ang = [-2.45, -0.7, 2.45, 0.7][i % 4]; const g = f - k.at;
          const d = g < 8 ? interpolate(g, [-6, 8], [900, R + 62], { ...clamp, easing: Easing.in(Easing.quad) }) : interpolate(g, [8, 22], [R + 62, R + 150], { ...clamp, easing: Easing.out(Easing.cubic) });
          const x = cx + Math.cos(ang) * d * 0.98, y = cy + Math.sin(ang) * d;
          return (
            <div key={i} style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${g > 8 ? Math.sin((g - 8) / 3) * 8 * Math.exp(-(g - 8) / 10) : 0}deg)`, opacity: prog(f, k.at - 6, 5),
              background: t.titulo, color: t.bg, fontFamily: font.title, fontSize: 62, lineHeight: 1, padding: "18px 28px 8px", borderRadius: 18, whiteSpace: "nowrap" }}>{k.txt.toUpperCase()}</div>
          );
        })}
      </div>
    </Tela>
  );
};

// BARRAS — comparação de grandeza (só com números que foram falados)
export const Barras: React.FC<any> = ({ dur, tema, kicker, titulo, itens }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema ?? "escuro"]; const mx = Math.max(...itens.map((i: any) => i.valor));
  return (
    <Tela dur={dur} tema={tema}><Kicker txt={kicker} /><Titulo txt={titulo} /><Risco />
      <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "center", gap: 50, height: 780, marginTop: 40, borderBottom: `6px solid ${t.linha}` }}>
        {itens.map((i: any, n: number) => {
          const p = prog(f, i.at, 22); const forte = i.forte ?? i.valor === mx;
          return (
            <div key={n} style={{ width: 240 }}>
              <div style={{ fontFamily: font.title, fontSize: caber(i.rotulo, 100, 250), color: t.titulo, opacity: p, lineHeight: 1, whiteSpace: "nowrap" }}>{i.rotulo}</div>
              <div style={{ height: 600 * (i.valor / mx) * p, borderRadius: "28px 28px 0 0", background: forte ? t.destaque : t.cartao, border: `3px solid ${forte ? t.destaque : t.borda}`, borderBottom: 0, boxSizing: "border-box" }} />
            </div>
          );
        })}
      </div>
      <div style={{ display: "flex", justifyContent: "center", gap: 50, marginTop: 20 }}>{itens.map((i: any, n: number) => <div key={n} style={{ width: 240, fontFamily: font.small, fontWeight: 700, fontSize: 36, color: t.texto, opacity: prog(f, i.at, 12) }}>{i.txt}</div>)}</div>
    </Tela>
  );
};

// CTA — corta direto para a assinatura (sem saída)
export const CTA: React.FC<any> = ({ dur, tema = "amarelo", kicker, titulo, icone = "conversa", botao, botaoAt }) => {
  const f = useCurrentFrame(); const t = TEMAS[tema]; const s = useMola(6, 11, 150), b = useMola(botaoAt, 9, 200);
  const pulso = f > botaoAt + 12 ? 1 + 0.025 * Math.sin((f - botaoAt) / 4) : 1; const anel = ((f + 20) % 40) / 40;
  return (
    <Tela dur={dur} tema={tema}><Kicker txt={kicker} at={1} /><Titulo txt={titulo} at={3} max={210} /><Risco at={9} />
      <div style={{ position: "relative", width: 330, height: 330, margin: "60px auto 0", transform: `scale(${s})` }}>
        <div style={{ position: "absolute", inset: -60 * anel, borderRadius: "50%", border: `6px solid ${t.destaque}`, opacity: 0.4 * (1 - anel) }} />
        <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: t.destaque, display: "flex", alignItems: "center", justifyContent: "center" }}><Icone nome={icone} tam={175} at={10} cor={t.noDestaque} /></div>
      </div>
      <div style={{ display: "inline-block", marginTop: 66, padding: "28px 60px 14px", borderRadius: 999, background: t.destaque, color: t.noDestaque, fontFamily: font.title, fontSize: caber(botao.toUpperCase(), 112, 760), lineHeight: 1, whiteSpace: "nowrap", transform: `scale(${b * pulso})` }}>{botao.toUpperCase()}</div>
    </Tela>
  );
};

// ASSINATURA — as 5 faixas entram dos lados e formam o globo; o nome abre embaixo
export const ASSINATURA_DUR = 100;
export const Assinatura: React.FC<{ frase?: string }> = ({ frase }) => {
  const f = useCurrentFrame(); const t = TEMAS.escuro;
  const n = prog(f, 26, 20), z = interpolate(f, [0, ASSINATURA_DUR], [1, 1.05], clamp), halo = prog(f, 22, 30);
  return (
    <TemaP value={t}><Fundo />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(10,10,9,0.92) 25%, rgba(10,10,9,0.35) 75%)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", transform: `scale(${z})`, opacity: interpolate(f, [ASSINATURA_DUR - 8, ASSINATURA_DUR - 1], [1, 0], clamp) }}>
        <div style={{ position: "relative" }}>
          <div style={{ position: "absolute", inset: -40 - 260 * halo, borderRadius: "50%", border: `5px solid ${Y}`, opacity: f > 22 ? 0.5 * (1 - halo) : 0 }} />
          <Globo tam={500} at={4} gira />
        </div>
        <div style={{ marginTop: 84, clipPath: `inset(-20% ${(1 - n) * 100}% -20% 0)` }}><Nome larg={560} cor="#FFFFFF" /></div>
        {frase && <div style={{ marginTop: 44, fontFamily: font.small, fontWeight: 600, fontSize: 38, color: t.suave, opacity: prog(f, 42, 14) }}>{frase}</div>}
      </AbsoluteFill>
    </TemaP>
  );
};
