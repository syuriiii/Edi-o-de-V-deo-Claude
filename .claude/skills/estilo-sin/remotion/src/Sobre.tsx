import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Icone, caber, clamp, prog, useMola } from "./Base";
import { H, W, Y, font } from "./tokens";

// Peças que entram POR CIMA da fala.
type L = { txt: string; cor?: "branco" | "amarelo" | "caixa"; at: number };
const PRETO = "#0A0A09";
const ESCALA = 0.68, TETO = 132;   // pedido da cliente: letras de destaque menores (nunca acima de 132 px)

// DESTAQUE — frase forte, 1 a 3 linhas coladas. anim: sobe | carimbo | onda | varre
export const Destaque: React.FC<{ dur: number; linhas: L[]; anim: string; y?: number; max?: number }> = ({ dur, linhas, anim, y = 1330, max = 200 }) => {
  const f = useCurrentFrame(); const sai = interpolate(f, [dur - 6, dur], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: prog(f, 0, 8) * (1 - sai), background: `linear-gradient(180deg, rgba(0,0,0,0) ${((y - 520) / H) * 100}%, rgba(0,0,0,0.62) ${(y / H) * 100}%, rgba(0,0,0,0.62) 100%)` }} />
      <div style={{ position: "absolute", left: 0, width: W, top: y, transform: `translateY(-50%) scale(${1 + 0.03 * (f / dur) - 0.06 * sai})`, opacity: 1 - sai, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
        {linhas.map((l, i) => <LinhaD key={i} l={l} anim={anim} max={max} />)}
      </div>
    </AbsoluteFill>
  );
};
const LinhaD: React.FC<{ l: L; anim: string; max: number }> = ({ l, anim, max }) => {
  const f = useCurrentFrame(); const T = l.txt.toUpperCase(); const cx = l.cor === "caixa";
  const size = Math.min(caber(T, max, cx ? 850 : 930) * ESCALA, TETO); const p = prog(f, l.at, 12); const m = useMola(l.at, 11, 260);
  const cor = cx ? PRETO : l.cor === "amarelo" ? Y : "#FFFFFF";
  const sombra = cx ? undefined : "0 4px 6px rgba(0,0,0,0.55), 0 14px 40px rgba(0,0,0,0.55)";
  const est: React.CSSProperties = { fontFamily: font.title, fontSize: size, lineHeight: 0.92, color: cor, whiteSpace: "pre", textShadow: sombra };
  let corpo: React.ReactNode = T, fora: React.CSSProperties = {};
  if (anim === "carimbo") fora = { transform: `scale(${2.1 - 1.1 * Math.min(1.04, m)}) rotate(${(1 - m) * -5}deg)`, opacity: prog(f, l.at, 4) };
  else if (anim === "varre") fora = { clipPath: `inset(-15% ${(1 - p) * 104 - 4}% -25% -4%)` };
  else if (anim === "onda") corpo = [...T].map((c, i) => {
    const q = prog(f, l.at + i * 0.7, 11);
    return <span key={i} style={{ display: "inline-block", opacity: q, transform: `translateY(${(1 - q) * 70 * (i % 2 ? 1 : -1)}px) rotate(${(1 - q) * 14}deg)` }}>{c}</span>;
  });
  else corpo = T.split(" ").map((w, i) => {
    const q = prog(f, l.at + i * 2, 12);
    return <span key={i} style={{ display: "inline-block", opacity: q, transform: `translateY(${(1 - q) * 90}px)`, filter: q < 1 ? `blur(${(1 - q) * 8}px)` : undefined }}>{(i ? " " : "") + w}</span>;
  });
  const abre = anim === "carimbo" || anim === "varre" ? 1 : prog(f, l.at - 1, 10);
  return (
    <div style={{ position: "relative", padding: cx ? `${size * 0.11}px 26px ${size * 0.02}px` : `${size * 0.06}px 0 0`, ...fora }}>
      {cx && <div style={{ position: "absolute", inset: 0, background: Y, borderRadius: 14, transform: `scaleX(${abre})`, transformOrigin: "left", boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }} />}
      <div style={{ ...est, position: "relative" }}>{corpo}</div>
    </div>
  );
};

// PILL — etiqueta com ícone; convive com a legenda de fala
export const Pill: React.FC<{ dur: number; txt: string; icone?: string; y?: number; lado?: string; tema?: string }> = ({ dur, txt, icone = "escudo", y = 1300, lado = "centro", tema = "amarelo" }) => {
  const f = useCurrentFrame(); const s = useMola(0, 12, 210), abre = prog(f, 5, 14); const sai = interpolate(f, [dur - 7, dur], [0, 1], clamp);
  const fundo = tema === "amarelo" ? Y : PRETO, cor = tema === "amarelo" ? PRETO : "#FFFFFF", bola = tema === "amarelo" ? PRETO : Y, ic = tema === "amarelo" ? Y : PRETO;
  return (
    <div style={{ position: "absolute", top: y, left: 56, right: 56, display: "flex", justifyContent: lado === "esq" ? "flex-start" : lado === "dir" ? "flex-end" : "center" }}>
      <div style={{ display: "flex", alignItems: "center", background: fundo, borderRadius: 999, padding: 12, transform: `scale(${s * (1 - sai)}) rotate(${(1 - s) * -8}deg) translateY(${Math.sin(f / 12) * 5}px)`, boxShadow: "0 18px 44px rgba(0,0,0,0.38)" }}>
        <div style={{ width: 92, height: 92, borderRadius: 46, background: bola, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}><Icone nome={icone} tam={56} at={5} cor={ic} esp={7} /></div>
        <div style={{ display: "grid", gridTemplateColumns: `${abre}fr`, overflow: "hidden" }}>
          <div style={{ minWidth: 0, overflow: "hidden", fontFamily: font.small, fontWeight: 700, fontSize: caber(txt, 50, 760, font.small, 700), color: cor, whiteSpace: "nowrap" }}><span style={{ padding: "0 34px 0 24px" }}>{txt}</span></div>
        </div>
      </div>
    </div>
  );
};

// B-ROLL — tela cheia ou janela (clipe horizontal sobre ele mesmo desfocado)
export const BRoll: React.FC<{ src: string; dur: number; fx?: number; fy?: number; janela?: boolean }> = ({ src, dur, fx = 0.5, fy = 0.5, janela }) => {
  const f = useCurrentFrame(); const s = useMola(0, 16, 130); const v = staticFile(`broll/${src}`);
  const z = interpolate(f, [0, 10, dur], [1.14, 1.06, 1], clamp); const o = `${fx * 100}% ${fy * 100}%`;
  const cheio: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: o, transformOrigin: o };
  if (!janela) return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}><OffthreadVideo src={v} muted style={{ ...cheio, transform: `scale(${z})` }} /></AbsoluteFill>;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden", alignItems: "center", justifyContent: "center" }}>
      <OffthreadVideo src={v} muted style={{ ...cheio, position: "absolute", filter: "blur(40px) brightness(0.55)", transform: "scale(1.2)" }} />
      <div style={{ width: 1000, height: 562, borderRadius: 40, overflow: "hidden", transform: `scale(${0.88 + 0.12 * s})`, boxShadow: `0 0 0 6px ${Y}, 0 40px 100px rgba(0,0,0,0.5)` }}><OffthreadVideo src={v} muted style={{ ...cheio, transform: `scale(${2 - z})` }} /></div>
    </AbsoluteFill>
  );
};
