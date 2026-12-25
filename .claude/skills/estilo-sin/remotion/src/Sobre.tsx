import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Icone, Kicker, TemaP, Titulo, caber, clamp, prog, useMola } from "./Base";
import { FPS, H, TEMAS, W, Y, font } from "./tokens";

// Peças que entram POR CIMA da fala.
type L = { txt: string; cor?: "branco" | "amarelo" | "caixa"; at: number };
const PRETO = "#0A0A09";
const ESCALA = 0.68, TETO = 132;   // pedido da cliente: letras de destaque menores (nunca acima de 132 px)

// SOMBRA atrás do destaque (quem desenha é o Edit, para não piscar entre dois destaques seguidos)
// entra e sai devagar (0,5 s, curva macia) e o degradê não tem linha marcada
export const Sombra: React.FC<{ dur: number; y: number }> = ({ dur, y }) => {
  const f = useCurrentFrame(); const n = Math.max(2, Math.min(Math.round(FPS * 0.5), Math.floor(dur / 2) - 1)), s = (x: number) => x * x * (3 - 2 * x);
  const o = s(interpolate(f, [0, n], [0, 1], clamp)) * s(interpolate(f, [dur - n, dur - 1], [1, 0], clamp)); const h = (d: number) => ((y - d) / H) * 100;
  return <AbsoluteFill style={{ opacity: o, background: `linear-gradient(180deg, rgba(0,0,0,0) ${h(620)}%, rgba(0,0,0,0.05) ${h(500)}%, rgba(0,0,0,0.2) ${h(350)}%, rgba(0,0,0,0.42) ${h(200)}%, rgba(0,0,0,0.56) ${h(80)}%, rgba(0,0,0,0.62) ${h(-60)}%, rgba(0,0,0,0.62) 100%)` }} />;
};

// DESTAQUE — frase forte, 1 a 3 linhas coladas. anim: sobe | carimbo | onda | varre
export const Destaque: React.FC<{ dur: number; linhas: L[]; anim: string; y?: number; max?: number }> = ({ dur, linhas, anim, y = 1330, max = 200 }) => {
  const f = useCurrentFrame(); const sai = interpolate(f, [dur - 6, dur], [0, 1], clamp);
  return (
    <AbsoluteFill>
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
  if (cx && anim !== "carimbo") fora = { clipPath: `inset(-15% ${(1 - p) * 104 - 4}% -25% -4%)`, opacity: p > 0 ? 1 : 0 };   // caixa e texto abrem JUNTOS (caixa amarela vazia parece erro)
  else if (anim === "carimbo") fora = { transform: `scale(${2.1 - 1.1 * Math.min(1.04, m)}) rotate(${(1 - m) * -5}deg)`, opacity: prog(f, l.at, 4) };
  else if (anim === "varre") fora = { clipPath: `inset(-15% ${(1 - p) * 104 - 4}% -25% -4%)`, opacity: p > 0 ? 1 : 0 };
  else if (anim === "onda") corpo = [...T].map((c, i) => {
    const q = prog(f, l.at + i * 0.7, 11);
    return <span key={i} style={{ display: "inline-block", opacity: q, transform: `translateY(${(1 - q) * 70 * (i % 2 ? 1 : -1)}px) rotate(${(1 - q) * 14}deg)` }}>{c}</span>;
  });
  else corpo = T.split(" ").map((w, i) => {
    const q = prog(f, l.at + i * 2, 12);
    return <span key={i} style={{ display: "inline-block", opacity: q, transform: `translateY(${(1 - q) * 90}px)`, filter: q < 1 ? `blur(${(1 - q) * 8}px)` : undefined }}>{(i ? " " : "") + w}</span>;
  });
  return (
    <div style={{ position: "relative", padding: cx ? `${size * 0.11}px 26px ${size * 0.02}px` : `${size * 0.06}px 0 0`, ...fora }}>
      {cx && <div style={{ position: "absolute", inset: 0, background: Y, borderRadius: 14, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }} />}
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

// FILME — film burn do pack de transições da TAC, recolorido no amarelo da Sin; o pico cobre a tela no quadro do corte
export const FILME: any = { dur: 0.8, 1: { pico: 0.45, antes: 0.2 }, 2: { pico: 0.47, antes: 0.22 }, 3: { pico: 0.35, antes: 0.17 }, 4: { pico: 0.4, antes: 0.2 } };
export const Filme: React.FC<{ n: number }> = ({ n }) => (
  <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.94 }}><OffthreadVideo muted startFrom={Math.round((FILME[n].pico - FILME[n].antes) * FPS)} src={staticFile(`filme/f${n}.mp4`)} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>
);

// SPLIT — tela dividida: foto real em cima, a pessoa embaixo (a foto sobe e sai no fim). corta = quanto do topo do vídeo fica escondido
export const Split: React.FC<any> = ({ f, dur, foto, fx = 0.5, fy = 0.5, alt = 860, corta = 330, credito, entra, children }) => {
  const sai = interpolate(f, [dur - 12, dur], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) }); const ent = entra ? prog(f, 0, 12) : 1; const p = ent * (1 - sai); const y = alt * p;
  return (
    <AbsoluteFill style={{ background: PRETO, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: y, width: W, height: H - y, overflow: "hidden" }}><div style={{ position: "absolute", left: 0, top: -corta * p, width: W, height: H }}>{children}</div></div>
      <div style={{ position: "absolute", left: 0, top: y - alt, width: W, height: alt, overflow: "hidden" }}>
        <Img src={staticFile(`fotos/${foto}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${fx * 100}% ${fy * 100}%`, transform: `scale(${1.02 + 0.07 * (f / dur)})` }} />
        {credito && <div style={{ position: "absolute", right: 22, bottom: 18, fontFamily: font.small, fontWeight: 600, fontSize: 19, color: "rgba(255,255,255,0.85)", textShadow: "0 1px 4px rgba(0,0,0,0.9)" }}>{credito}</div>}
      </div>
      <div style={{ position: "absolute", left: 0, top: y - 5, width: W, height: 10, background: Y, opacity: p > 0.02 ? 1 : 0 }} />
    </AbsoluteFill>
  );
};

// FOTOS — fotos reais em tela cheia (câmera andando devagar), com título em cima e os itens entrando na hora da palavra
export const Fotos: React.FC<any> = ({ dur, kicker, titulo, fotos, itens, credito }) => {
  const f = useCurrentFrame();
  return (
    <TemaP value={TEMAS.escuro}>
      <AbsoluteFill style={{ background: PRETO, overflow: "hidden" }}>
        {fotos.map((p: any, k: number) => { const de = k ? p.at : 0, ate = k + 1 < fotos.length ? fotos[k + 1].at + 10 : dur; const q = (f - de) / (ate - de);
          return f < de || f > ate ? null : <AbsoluteFill key={k} style={{ clipPath: k ? `inset(0 0 0 ${(1 - prog(f, de, 10)) * 100}%)` : undefined }}>
            <Img src={staticFile(`fotos/${p.foto}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${(p.fx ?? 0.5) * 100 + (p.anda ?? 10) * (q - 0.5)}% 50%`, transform: `scale(${1.04 + 0.05 * q})` }} /></AbsoluteFill>; })}
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.45) 24%, rgba(0,0,0,0.05) 42%, rgba(0,0,0,0.15) 55%, rgba(0,0,0,0.80) 100%)" }} />
        <div style={{ position: "absolute", top: 200, left: 0, width: W, textAlign: "center" }}><Kicker txt={kicker} /><Titulo txt={titulo} max={170} /></div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 1020, display: "flex", flexDirection: "column", gap: 20 }}>{itens.map((i: any, n: number) => <ItemFoto key={n} i={i} />)}</div>
        {credito && <div style={{ position: "absolute", right: 60, bottom: 250, fontFamily: font.small, fontWeight: 600, fontSize: 20, color: "rgba(255,255,255,0.7)" }}>{credito}</div>}
      </AbsoluteFill>
    </TemaP>
  );
};
const ItemFoto: React.FC<{ i: any }> = ({ i }) => {
  const f = useCurrentFrame(); const s = useMola(i.at, 13, 200), p = prog(f, i.at, 10);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 24, padding: "14px 30px 14px 14px", borderRadius: 26, background: "rgba(10,10,9,0.86)", borderLeft: `10px solid ${Y}`, opacity: p, transform: `translateX(${(1 - s) * -160}px)` }}>
      <div style={{ width: 92, height: 92, borderRadius: 22, background: Y, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}><Icone nome={i.icone ?? "saude"} tam={58} at={i.at + 3} cor={PRETO} esp={7} /></div>
      <div style={{ fontFamily: font.title, fontSize: caber(i.txt.toUpperCase(), 78, 680), lineHeight: 1, color: "#FFF", whiteSpace: "nowrap", paddingTop: 8 }}>{i.txt.toUpperCase()}</div>
    </div>
  );
};
