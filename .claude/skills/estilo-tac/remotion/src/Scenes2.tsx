import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, font } from "./tokens";
import { Backdrop, CheckRow, Kicker, LightFlash, MaskTitle, Underline, clamp, eo, useCardIO } from "./Scenes";

export const Card: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const io = useCardIO(dur);
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...io, width: 940, padding: "80px 0 90px", borderRadius: 56, background: "rgba(255,255,255,0.72)",
          border: "2px solid rgba(80,35,130,0.08)", boxShadow: "0 50px 120px rgba(80,35,130,0.16)", textAlign: "center" }}>
          {children}
        </div>
      </AbsoluteFill>
      <LightFlash at={0} dur={14} />
    </AbsoluteFill>
  );
};

// ícone de escudo com coração (proteção / plano de saúde), desenhado no traço
const ShieldIcon: React.FC<{ delay: number; beatAt: number }> = ({ delay, beatAt }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 140 } });
  const draw = (d0: number, len: number, dur = 18) => len * (1 - interpolate(f, [d0, d0 + dur], [0, 1], { ...clamp, easing: eo }));
  const beat = 1 + 0.12 * spring({ frame: f - beatAt, fps, config: { damping: 6, stiffness: 260 } }) * Math.max(0, 1 - (f - beatAt) / 20);
  const ring = ((f - delay) % 45) / 45;
  return (
    <div style={{ position: "relative", width: 280, height: 280, margin: "40px auto 0", transform: `scale(${s})` }}>
      <div style={{ position: "absolute", inset: -30 * ring, borderRadius: "50%", border: `3px solid rgba(80,35,130,${0.25 * (1 - ring)})` }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: `radial-gradient(circle at 35% 30%, #FFFFFF, ${C.lavender} 70%)`,
        boxShadow: "0 20px 50px rgba(80,35,130,0.18)" }} />
      <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: 58 }} fill="none" stroke={C.purple} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round">
        <path d="M50 8 L84 20 V48 C84 70 68 84 50 92 C32 84 16 70 16 48 V20 Z" strokeDasharray={260} strokeDashoffset={draw(delay + 4, 260, 22)} />
        <g style={{ transformOrigin: "50px 50px", transform: `scale(${beat})` }}>
          <path d="M50 66 C38 57 32 51 32 43 C32 37 37 33 42 33 C46 33 48.5 35.5 50 38 C51.5 35.5 54 33 58 33 C63 33 68 37 68 43 C68 51 62 57 50 66 Z"
            fill={C.purple} fillOpacity={interpolate(f, [delay + 20, delay + 30], [0, 1], clamp)} strokeDasharray={120} strokeDashoffset={draw(delay + 12, 120)} />
        </g>
      </svg>
    </div>
  );
};

export const MissionCard: React.FC<{ dur: number; kicker: string; title: string; rows: { label: string; at: number }[] }> = ({ dur, kicker, title, rows }) => (
  <Card dur={dur}>
    <Kicker text={kicker} delay={4} />
    <div style={{ marginTop: 30 }}><MaskTitle text={title} delay={7} size={150} /></div>
    <Underline delay={16} />
    <ShieldIcon delay={12} beatAt={rows[rows.length - 1].at} />
    <div style={{ marginTop: 34 }}>{rows.map((r, i) => <CheckRow key={i} {...r} />)}</div>
  </Card>
);

// ================= linha do tempo da trajetória =================
const Node: React.FC<{ year: string; label: string; at: number; hero?: boolean; badgeAt?: number }> = ({ year, label, at, hero, badgeAt }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = interpolate(f, [at, at + 12], [0, 1], { ...clamp, easing: eo });
  const dot = spring({ frame: f - at, fps, config: { damping: 9, stiffness: 200 } });
  const badge = badgeAt === undefined ? 0 : spring({ frame: f - badgeAt, fps, config: { damping: 10, stiffness: 180 } });
  const glow = hero ? 0.5 + 0.5 * Math.sin(f / 6) : 0;
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 40, height: 190, opacity: p, transform: `translateX(${(1 - p) * 70}px)`, filter: `blur(${(1 - p) * 8}px)` }}>
      <div style={{ position: "relative", width: 64, height: 64, flexShrink: 0 }}>
        {hero && <div style={{ position: "absolute", inset: -18, borderRadius: "50%", background: `rgba(80,35,130,${0.12 + 0.12 * glow})` }} />}
        <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: hero ? C.purple : C.white, border: `6px solid ${C.purple}`,
          transform: `scale(${dot})`, boxShadow: "0 8px 20px rgba(80,35,130,0.3)" }} />
      </div>
      <div style={{ textAlign: "left" }}>
        <div style={{ fontFamily: font.title, fontSize: hero ? 120 : 96, lineHeight: 0.95, color: hero ? C.purple : "rgba(80,35,130,0.55)" }}>{year}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <div style={{ fontFamily: font.small, fontWeight: 600, fontSize: hero ? 46 : 42, color: C.ink }}>{label}</div>
          {badgeAt !== undefined && (
            <div style={{ transform: `scale(${badge})`, background: C.purple, color: C.white, fontFamily: font.title, fontSize: 52, lineHeight: 1,
              padding: "10px 22px 4px", borderRadius: 14, boxShadow: "0 10px 26px rgba(80,35,130,0.35)" }}>CORRETOR</div>
          )}
        </div>
      </div>
    </div>
  );
};

export const TimelineCard: React.FC<{ dur: number; nodes: { year: string; label: string; at: number }[]; badgeAt: number }> = ({ dur, nodes, badgeAt }) => {
  const f = useCurrentFrame();
  const line = (i: number) => interpolate(f, [nodes[i].at + 4, nodes[i + 1].at + 2], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  return (
    <Card dur={dur}>
      <Kicker text="2001 → 2025" delay={4} />
      <div style={{ marginTop: 30 }}><MaskTitle text="MINHA TRAJETÓRIA" delay={7} size={150} /></div>
      <Underline delay={16} />
      <div style={{ position: "relative", width: 760, margin: "50px auto 0" }}>
        {[0, 1].map((i) => (
          <div key={i} style={{ position: "absolute", left: 29, top: 95 + i * 190 + 32, width: 6, height: 190 - 64, borderRadius: 3, background: "rgba(80,35,130,0.12)" }}>
            <div style={{ width: "100%", height: `${line(i) * 100}%`, borderRadius: 3, background: `linear-gradient(${C.purpleLight}, ${C.purple})` }} />
          </div>
        ))}
        {nodes.map((n, i) => <Node key={i} {...n} hero={i === nodes.length - 1} badgeAt={i === nodes.length - 1 ? badgeAt : undefined} />)}
      </div>
    </Card>
  );
};

// ================= número grande (ex.: 18 ANOS) =================
export const BigNumber: React.FC<{ dur: number; kicker: string; lead: string; value: number; box: string; numAt: number; boxAt: number }> =
  ({ dur, kicker, lead, value, box, numAt, boxAt }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const io = useCardIO(dur);
  const cnt = interpolate(f, [numAt, numAt + 14], [0, value], { ...clamp, easing: Easing.out(Easing.cubic) });
  const numIn = interpolate(f, [numAt - 2, numAt + 8], [0, 1], { ...clamp, easing: eo });
  const land = spring({ frame: f - numAt - 12, fps, config: { damping: 7, stiffness: 220 } });
  const bx = interpolate(f, [boxAt, boxAt + 10], [0, 1], { ...clamp, easing: eo });
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...io, textAlign: "center" }}>
          <Kicker text={kicker} delay={3} />
          <div style={{ marginTop: 34 }}><MaskTitle text={lead} delay={6} size={140} /></div>
          <div style={{ position: "relative", height: 500 }}>
            <svg viewBox="0 0 600 600" style={{ position: "absolute", left: "50%", top: "50%", width: 600, height: 600, transform: `translate(-50%,-50%) rotate(${f * 0.6}deg)`, opacity: numIn }}>
              <circle cx="300" cy="300" r="280" fill="none" stroke="rgba(80,35,130,0.18)" strokeWidth="3" strokeDasharray="6 18" />
              <circle cx="300" cy="300" r="240" fill="none" stroke="rgba(138,92,201,0.3)" strokeWidth="3" strokeDasharray={`${interpolate(f, [numAt, numAt + 25], [0, 1508], clamp)} 1508`} />
            </svg>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: font.title, fontSize: 480, lineHeight: 1,
              opacity: numIn, transform: `scale(${0.85 + 0.15 * numIn + 0.04 * (1 - land)})`,
              background: `linear-gradient(180deg, ${C.purpleLight}, ${C.purple} 60%)`, WebkitBackgroundClip: "text", color: "transparent",
              filter: "drop-shadow(0 18px 30px rgba(80,35,130,0.25))" }}>{Math.round(cnt)}</div>
          </div>
          <div style={{ display: "inline-block", clipPath: `inset(0 ${(1 - bx) * 100}% 0 0 round 18px)`, background: C.purple, padding: "14px 46px 6px", borderRadius: 18,
            fontFamily: font.title, fontSize: 130, lineHeight: 1, color: C.white, boxShadow: "0 16px 40px rgba(80,35,130,0.35)" }}>{box}</div>
        </div>
      </AbsoluteFill>
      <LightFlash at={0} dur={14} />
    </AbsoluteFill>
  );
};
