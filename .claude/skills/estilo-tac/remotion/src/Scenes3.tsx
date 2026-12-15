import React from "react";
import { AbsoluteFill, Easing, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, font } from "./tokens";
import { Backdrop, CheckRow, Kicker, LightFlash, MaskTitle, Underline, clamp, eo } from "./Scenes";
import { Card } from "./Scenes2";

// checklist longo (até 5 itens), sem ícone grande para caber
export const AnalyzeCard: React.FC<{ dur: number; kicker: string; title: string; rows: { label: string; at: number }[] }> = ({ dur, kicker, title, rows }) => (
  <Card dur={dur}>
    <Kicker text={kicker} delay={4} />
    <div style={{ marginTop: 30 }}><MaskTitle text={title} delay={7} size={160} /></div>
    <Underline delay={16} />
    <div style={{ marginTop: 40 }}>{rows.map((r, i) => <CheckRow key={i} {...r} />)}</div>
  </Card>
);

// CTA curto: entra rápido e corta direto para a assinatura TAC (sem saída)
// pill/arrow: "LINK NA BIO" + seta para cima (padrão) ou, p.ex., "CLIQUE NO BOTÃO" + seta para baixo (anúncio com botão)
export const CTACard: React.FC<{ linkAt: number; kicker?: string; pill?: string; arrow?: "up" | "down" }> =
  ({ linkAt, kicker = "QUER ANALISAR AS CONDIÇÕES?", pill: pillText = "LINK NA BIO", arrow = "up" }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 15, stiffness: 160, mass: 0.7 } });
  const pill = spring({ frame: f - linkAt, fps, config: { damping: 9, stiffness: 200 } });
  const bob = Math.sin(Math.max(0, f - linkAt) / 3.5) * 8;
  const draw = (d0: number, len: number, dur = 14) => len * (1 - interpolate(f, [d0, d0 + dur], [0, 1], { ...clamp, easing: eo }));
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ transform: `translateY(${(1 - s) * 70}px) scale(${0.9 + 0.1 * s})`, opacity: Math.min(1, s * 1.5), filter: `blur(${(1 - s) * 12}px)`,
          width: 940, padding: "80px 0 90px", borderRadius: 56, background: "rgba(255,255,255,0.72)", border: "2px solid rgba(80,35,130,0.08)",
          boxShadow: "0 50px 120px rgba(80,35,130,0.16)", textAlign: "center" }}>
          <Kicker text={kicker} delay={1} />
          <div style={{ marginTop: 30 }}><MaskTitle text="FALE COM A TAC" delay={2} size={170} /></div>
          <Underline delay={8} />
          {/* balão de conversa desenhado no traço (mesma linguagem do card da referência) */}
          <div style={{ position: "relative", width: 260, height: 260, margin: "40px auto 0" }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: `radial-gradient(circle at 35% 30%, #FFFFFF, ${C.lavender} 70%)`, boxShadow: "0 20px 50px rgba(80,35,130,0.18)" }} />
            <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: 52 }} fill="none" stroke={C.purple} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round">
              <path d="M14 18 H86 V66 H44 L28 82 V66 H14 Z" strokeDasharray={300} strokeDashoffset={draw(4, 300, 18)} />
              <path d="M28 36 H70" strokeDasharray={45} strokeDashoffset={draw(14, 45, 8)} />
              <path d="M28 50 H58" strokeDasharray={35} strokeDashoffset={draw(18, 35, 8)} />
            </svg>
          </div>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 18, marginTop: 44, padding: "16px 44px 10px", borderRadius: 999, background: C.purple,
            transform: `scale(${pill}) translateY(${bob * 0.3}px)`, boxShadow: "0 16px 40px rgba(80,35,130,0.35)" }}>
            <svg viewBox="0 0 24 24" width="54" height="54" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" style={{ transform: `translateY(${arrow === "up" ? -Math.abs(bob) : Math.abs(bob)}px)`, marginTop: -6 }}>
              <path d={arrow === "up" ? "M12 20V5M5 11l7-7 7 7" : "M12 4v15M5 13l7 7 7-7"} />
            </svg>
            <span style={{ fontFamily: font.title, fontSize: 96, lineHeight: 1, color: C.white }}>{pillText}</span>
          </div>
        </div>
      </AbsoluteFill>
      <LightFlash at={0} dur={10} />
    </AbsoluteFill>
  );
};

// B-roll em janela (quando o recorte vertical cortaria as pessoas): clipe 16:9 num cartão sobre fundo desfocado do próprio clipe
export const BRollWindow: React.FC<{ src: string; dur: number }> = ({ src, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 16, stiffness: 130 } });
  const push = interpolate(f, [0, dur], [1.0, 1.06], clamp);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile(`broll/${src}`)} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(40px) brightness(0.75) saturate(1.1)", transform: "scale(1.2)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ width: 1000, height: 562, borderRadius: 40, overflow: "hidden", transform: `scale(${0.9 + 0.1 * s})`, opacity: Math.min(1, s * 1.6),
          boxShadow: "0 40px 100px rgba(0,0,0,0.45), 0 0 0 4px rgba(255,255,255,0.85)" }}>
          <OffthreadVideo src={staticFile(`broll/${src}`)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${push})` }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
