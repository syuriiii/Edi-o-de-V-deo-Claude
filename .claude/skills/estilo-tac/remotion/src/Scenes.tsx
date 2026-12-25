import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { C, font } from "./tokens";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const eo = Easing.bezier(0.16, 1, 0.3, 1); // ease-out expo-ish

// ---------- fundo: creme da ref + grid fino + manchas roxas que respiram ----------
export const Backdrop: React.FC = () => {
  const f = useCurrentFrame();
  const a = Math.sin(f / 40) * 40, b = Math.cos(f / 55) * 50;
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{
        backgroundImage: `linear-gradient(rgba(80,35,130,0.045) 2px, transparent 2px), linear-gradient(90deg, rgba(80,35,130,0.045) 2px, transparent 2px)`,
        backgroundSize: "54px 54px", backgroundPosition: `${f * 0.4}px ${f * 0.4}px`,
      }} />
      <div style={{ position: "absolute", width: 900, height: 900, left: -300 + a, top: -250 + b, borderRadius: "50%",
        background: "radial-gradient(circle, rgba(138,92,201,0.28), rgba(138,92,201,0) 65%)", filter: "blur(20px)" }} />
      <div style={{ position: "absolute", width: 1000, height: 1000, right: -380 - a, bottom: -300 - b, borderRadius: "50%",
        background: "radial-gradient(circle, rgba(80,35,130,0.22), rgba(80,35,130,0) 65%)", filter: "blur(20px)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(80,35,130,0.10) 100%)" }} />
    </AbsoluteFill>
  );
};

// ---------- transição de luz (a ref usa flash/light-leak branco-lilás) ----------
export const LightFlash: React.FC<{ at: number; dur?: number }> = ({ at, dur = 12 }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at - dur / 2, at, at + dur / 2], [0, 1, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: o, pointerEvents: "none",
      background: "radial-gradient(circle at 50% 45%, #ffffff 0%, #F3ECFF 35%, rgba(190,160,240,0.85) 70%, rgba(150,110,220,0.6) 100%)" }} />
  );
};

// entrada/saída comum do cartão
export const useCardIO = (dur: number) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 16, stiffness: 120, mass: 0.8 } });
  const out = interpolate(f, [dur - 8, dur], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  return {
    transform: `translateY(${(1 - s) * 80}px) scale(${0.9 + 0.1 * s + out * 0.06})`,
    opacity: Math.min(1, s * 1.4) * (1 - out),
    filter: `blur(${(1 - s) * 14 + out * 16}px)`,
  };
};

export const Kicker: React.FC<{ text: string; delay: number }> = ({ text, delay }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [delay, delay + 12], [0, 1], { ...clamp, easing: eo });
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 14, padding: "14px 30px", borderRadius: 999,
      background: C.lavenderSoft, border: "2px solid rgba(80,35,130,0.10)", opacity: p, transform: `translateY(${(1 - p) * 18}px)`,
      fontFamily: font.small, fontWeight: 600, fontSize: 30, letterSpacing: "0.14em", color: C.purple }}>
      <span style={{ width: 12, height: 12, borderRadius: 6, background: C.purple, opacity: 0.8 + 0.2 * Math.sin(f / 4) }} />
      {text}
    </div>
  );
};

// título Bebas com revelação por máscara, palavra a palavra
export const MaskTitle: React.FC<{ text: string; delay: number; size: number; color?: string }> = ({ text, delay, size, color = C.purple }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: "flex", justifyContent: "center", gap: size * 0.22, fontFamily: font.title, fontSize: size, lineHeight: 1, color }}>
      {text.split(" ").map((w, i) => {
        const p = interpolate(f, [delay + i * 3, delay + i * 3 + 14], [0, 1], { ...clamp, easing: eo });
        return (
          <span key={i} style={{ display: "inline-block", overflow: "hidden", paddingTop: size * 0.08 }}>
            <span style={{ display: "inline-block", transform: `translateY(${(1 - p) * 105}%) rotate(${(1 - p) * 6}deg)` }}>{w}</span>
          </span>
        );
      })}
    </div>
  );
};

export const Underline: React.FC<{ delay: number; w?: number }> = ({ delay, w = 200 }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [delay, delay + 16], [0, 1], { ...clamp, easing: eo });
  return <div style={{ width: w * p, height: 7, borderRadius: 4, margin: "26px auto 0",
    background: `linear-gradient(90deg, ${C.purple}, ${C.purpleLight})` }} />;
};

// ícone prancheta desenhado no traço (a ref usa ícone de linha roxa em círculo lilás)
export const ClipboardIcon: React.FC<{ delay: number; checks: number[] }> = ({ delay, checks }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 140 } });
  const draw = (d0: number, len: number, dur = 14) => len * (1 - interpolate(f, [d0, d0 + dur], [0, 1], { ...clamp, easing: eo }));
  const ring = (f - delay) % 45 / 45;
  return (
    <div style={{ position: "relative", width: 300, height: 300, margin: "40px auto 0", transform: `scale(${s})` }}>
      <div style={{ position: "absolute", inset: -30 * ring, borderRadius: "50%", border: `3px solid rgba(80,35,130,${0.25 * (1 - ring)})` }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: `radial-gradient(circle at 35% 30%, #FFFFFF, ${C.lavender} 70%)`,
        boxShadow: "0 20px 50px rgba(80,35,130,0.18), inset 0 0 0 2px rgba(80,35,130,0.06)" }} />
      <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: 60 }} fill="none" stroke={C.purple} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
        <rect x="18" y="14" width="64" height="78" rx="8" strokeDasharray={290} strokeDashoffset={draw(delay + 4, 290, 20)} />
        <rect x="36" y="6" width="28" height="14" rx="4" strokeDasharray={90} strokeDashoffset={draw(delay + 10, 90)} />
        {[0, 1, 2].map((i) => {
          const y = 38 + i * 18; const t = checks[i] ?? 9999;
          return (
            <g key={i}>
              <path d={`M28 ${y} l5 5 l9 -10`} strokeDasharray={22} strokeDashoffset={draw(t, 22, 8)} />
              <path d={`M50 ${y} h22`} strokeDasharray={22} strokeDashoffset={draw(t + 3, 22, 10)} />
            </g>
          );
        })}
      </svg>
    </div>
  );
};

export const CheckRow: React.FC<{ label: string; at: number }> = ({ label, at }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = interpolate(f, [at, at + 12], [0, 1], { ...clamp, easing: eo });
  const pop = spring({ frame: f - at - 3, fps, config: { damping: 9, stiffness: 220 } });
  const sweep = interpolate(f, [at + 4, at + 22], [-30, 130], clamp);
  const chk = 30 * (1 - interpolate(f, [at + 5, at + 13], [0, 1], clamp));
  return (
    <div style={{ position: "relative", overflow: "hidden", display: "flex", alignItems: "center", gap: 26, width: 840, margin: "22px auto 0",
      padding: "24px 32px", borderRadius: 26, background: C.white, border: "2px solid rgba(80,35,130,0.10)",
      boxShadow: "0 14px 34px rgba(80,35,130,0.10)", opacity: p, transform: `translateX(${(1 - p) * 90}px)`, filter: `blur(${(1 - p) * 8}px)` }}>
      <div style={{ position: "absolute", top: 0, bottom: 0, left: `${sweep}%`, width: "30%",
        background: "linear-gradient(90deg, rgba(238,230,247,0), rgba(238,230,247,0.9), rgba(238,230,247,0))" }} />
      <div style={{ width: 56, height: 56, borderRadius: 28, background: C.purple, display: "flex", alignItems: "center", justifyContent: "center",
        transform: `scale(${pop})`, boxShadow: "0 6px 16px rgba(80,35,130,0.35)", flexShrink: 0 }}>
        <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="#fff" strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round">
          <path d="M5 12.5l4.5 4.5L19 7.5" strokeDasharray={30} strokeDashoffset={chk} />
        </svg>
      </div>
      <div style={{ position: "relative", fontFamily: font.small, fontWeight: 600, fontSize: Math.min(46, Math.floor(690 / (0.56 * label.length))), color: C.ink, whiteSpace: "nowrap"  /* cabe sempre na caixinha */ }}>{label}</div>
    </div>
  );
};

// ================= CENA 1: "O QUE COMPARAR" (checklist sincronizado com a fala) =================
export const CompareCard: React.FC<{ dur: number; rows: { label: string; at: number }[] }> = ({ dur, rows }) => {
  const io = useCardIO(dur);
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...io, width: 940, padding: "80px 0 90px", borderRadius: 56, background: "rgba(255,255,255,0.72)",
          border: "2px solid rgba(80,35,130,0.08)", boxShadow: "0 50px 120px rgba(80,35,130,0.16)", backdropFilter: "blur(10px)", textAlign: "center" }}>
          <Kicker text="ANTES DE DECIDIR" delay={4} />
          <div style={{ marginTop: 30 }}><MaskTitle text="O QUE COMPARAR" delay={7} size={168} /></div>
          <Underline delay={16} />
          <ClipboardIcon delay={12} checks={rows.map((r) => r.at)} />
          <div style={{ marginTop: 34 }}>{rows.map((r, i) => <CheckRow key={i} {...r} />)}</div>
        </div>
      </AbsoluteFill>
      <LightFlash at={0} dur={14} />
    </AbsoluteFill>
  );
};

// ================= CENA 2: contador "50% DE DESCONTO" =================
export const StatScene: React.FC<{ dur: number; kicker: string; value: number; numAt: number; boxAt: number; subAt: number; sub: string }> =
  ({ dur, kicker, value, numAt, boxAt, subAt, sub }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const io = useCardIO(dur);
  const cnt = interpolate(f, [numAt, numAt + 16], [0, value], { ...clamp, easing: Easing.out(Easing.cubic) });
  const land = spring({ frame: f - numAt - 14, fps, config: { damping: 8, stiffness: 200 } });
  const numIn = interpolate(f, [numAt - 2, numAt + 8], [0, 1], { ...clamp, easing: eo });
  const box = interpolate(f, [boxAt, boxAt + 10], [0, 1], { ...clamp, easing: eo });
  const subP = interpolate(f, [subAt, subAt + 12], [0, 1], { ...clamp, easing: eo });
  const rot = f * 0.6;
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...io, textAlign: "center", position: "relative" }}>
          <Kicker text={kicker} delay={3} />
          <div style={{ position: "relative", height: 470, marginTop: 30 }}>
            <svg viewBox="0 0 600 600" style={{ position: "absolute", left: "50%", top: "50%", width: 620, height: 620, transform: `translate(-50%,-50%) rotate(${rot}deg)`, opacity: numIn }}>
              <circle cx="300" cy="300" r="280" fill="none" stroke="rgba(80,35,130,0.18)" strokeWidth="3" strokeDasharray="6 18" />
              <circle cx="300" cy="300" r="240" fill="none" stroke="rgba(138,92,201,0.25)" strokeWidth="2" strokeDasharray={`${interpolate(f, [numAt, numAt + 25], [0, 1508], clamp)} 1508`} />
            </svg>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center",
              fontFamily: font.title, fontSize: 440, lineHeight: 1, opacity: numIn,
              transform: `scale(${0.85 + 0.15 * numIn + 0.05 * (land - 1) * -1})`,
              background: `linear-gradient(180deg, ${C.purpleLight}, ${C.purple} 60%)`, WebkitBackgroundClip: "text", color: "transparent",
              filter: "drop-shadow(0 18px 30px rgba(80,35,130,0.25))" }}>
              {Math.round(cnt)}%
            </div>
          </div>
          <div style={{ display: "inline-block", overflow: "hidden", borderRadius: 18, marginTop: 10 }}>
            <div style={{ clipPath: `inset(0 ${(1 - box) * 100}% 0 0 round 18px)`, background: C.purple, padding: "14px 40px 6px",
              fontFamily: font.title, fontSize: 120, lineHeight: 1, color: C.white, letterSpacing: "0.02em", boxShadow: "0 16px 40px rgba(80,35,130,0.35)" }}>
              DE DESCONTO
            </div>
          </div>
          <div style={{ marginTop: 34, fontFamily: font.small, fontWeight: 600, fontSize: 54, color: C.ink, opacity: subP, transform: `translateY(${(1 - subP) * 20}px)` }}>{sub}</div>
        </div>
      </AbsoluteFill>
      <LightFlash at={0} dur={14} />
    </AbsoluteFill>
  );
};
