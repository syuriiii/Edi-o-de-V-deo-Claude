import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { C, R, Ink } from "./lib";

type SP = { cues: number[]; profile: string; pw: number; ph: number; proof: string; fw: number; fh: number; chip: string; sub?: string; circle?: number[] };
const cue = (p: { cues: number[] }, i: number, d: number) => (p.cues && p.cues[i] !== undefined ? p.cues[i] : d);

const Fonts = () => (
  <style>{`
    @font-face{font-family:CreatoR;src:url(${staticFile("CreatoDisplay-Regular.otf")})}
    @font-face{font-family:CreatoM;src:url(${staticFile("CreatoDisplay-Medium.otf")})}
    @font-face{font-family:CreatoX;src:url(${staticFile("CreatoDisplay-ExtraBold.otf")})}`}</style>
);
const BG: React.FC = () => (
  <>
    <AbsoluteFill style={{ backgroundColor: C.bg }} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 35%, #26203d 0%, ${C.bg} 65%)` }} />
    <svg width="100%" height="100%" style={{ position: "absolute", opacity: 0.08 }}>
      <filter id="n2"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" /></filter>
      <rect width="100%" height="100%" filter="url(#n2)" />
    </svg>
  </>
);
const useOut = (noOut?: boolean) => {
  const f = useCurrentFrame(); const { durationInFrames } = useVideoConfig();
  if (noOut) return 1;
  return interpolate(f, [durationInFrames - 8, durationInFrames - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
};

// Student result (no Instagram card): proof card + optional zoom on the value + optional 2nd proof + result chip
type SP2 = { cues: number[]; noOut?: boolean; profile?: string; pw?: number; ph?: number; proof: string; fw: number; fh: number; chip: string; chip2?: string;
  zoom?: number[]; proof2?: string; f2w?: number; f2h?: number; box2?: number[] };
export const Student: React.FC<SP2> = (p) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const out = useOut(p.noOut);
  const a = cue(p, 0, 0), b = cue(p, 1, 18), c = cue(p, 2, 32);
  const sIn = spring({ frame: f - a - (p.profile ? 6 : 0), fps, config: { damping: 13, stiffness: 140 } });
  const sChip = spring({ frame: f - b, fps, config: { damping: 10, stiffness: 180 } });
  const s2 = spring({ frame: f - c, fps, config: { damping: 13, stiffness: 150 } });
  const hasZoom = !!p.zoom, has2 = !!p.proof2;
  // card size: fill the area above the subtitle band
  const hasProf = !!p.profile; const PW = 880, PH = hasProf ? (PW * (p.ph || 1)) / (p.pw || 1) : 0; const profTop = 150;
  const top0 = hasProf ? profTop + PH + 40 : (has2 ? 150 : 210);
  const bottom = has2 ? 1170 : 1400;
  const maxW = has2 ? 600 : 780, maxH = bottom - top0;
  let w = maxW, h = (w * p.fh) / p.fw; if (h > maxH) { h = maxH; w = (h * p.fw) / p.fh; }
  const cx = 540, cy = top0 + h / 2;
  const sP = spring({ frame: f - a, fps, config: { damping: 15, stiffness: 120 } });
  // zoom onto the value (slow push, after the chip)
  const z = hasZoom ? interpolate(f, [a + 6, a + 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.45, 0, 0.2, 1) }) : 0;
  let zs = 1, zx = 0, zy = 0, zoomRx = 200;
  if (hasZoom) {
    const [x0, y0, x1, y1] = p.zoom as number[];
    const vx = ((x0 + x1) / 2 / p.fw - 0.5) * w, vy = ((y0 + y1) / 2 / p.fh - 0.5) * h;
    const target = Math.min(2.1, 560 / ((x1 - x0) / p.fw * w));
    zs = 1 + (target - 1) * z; zx = -vx * zs * z; zy = -vy * zs * z; zoomRx = ((x1 - x0) / p.fw * w) * target / 2 + 50;
  }
  const ring = hasZoom ? interpolate(f, [a + 24, a + 36], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
  const chipTxt = has2 && f >= c && p.chip2 ? p.chip2 : p.chip;
  const chipTop = has2 ? cy + h / 2 + 50 + (940 * (p.f2h || 1)) / (p.f2w || 1) + 30 : Math.min(1390, cy + h / 2 - 40);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Fonts /><BG />
      <div style={{ position: "absolute", top: 80, width: "100%", textAlign: "center", fontFamily: "CreatoM", fontSize: 40, color: C.violet, letterSpacing: 2,
        opacity: interpolate(f, [a, a + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>ALUNO MENTORIA FÊNIX</div>
      {hasProf && (
        <div style={{ position: "absolute", left: 540 - PW / 2, top: profTop, width: PW, height: PH, borderRadius: 26, overflow: "hidden",
          boxShadow: "0 30px 80px rgba(0,0,0,0.6), 0 0 0 2px rgba(255,255,255,0.08)", opacity: sP, translate: `0px ${(1 - sP) * -110}px` }}>
          <Img src={staticFile(p.profile as string)} style={{ width: "100%", height: "100%" }} />
        </div>
      )}
      <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, width: w, height: h, borderRadius: 26, overflow: "hidden",
        boxShadow: `0 30px 90px rgba(0,0,0,0.65), 0 0 60px ${C.violet}55`, opacity: Math.min(1, sIn * 1.3),
        scale: String((0.75 + 0.25 * sIn)), rotate: `${-2 * sIn * (1 - z)}deg`, translate: `0px ${(1 - sIn) * 90}px` }}>
        <div style={{ width: "100%", height: "100%", translate: `${zx}px ${zy}px`, scale: String(zs) }}>
          <Img src={staticFile(p.proof)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        {hasZoom && ring > 0 && (
          <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0 }}>
            <ellipse cx={w / 2} cy={h / 2} rx={Math.min(w * 0.47, zoomRx)} ry={62} fill="none" stroke="#ff3b30" strokeWidth={9}
              pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ring} strokeLinecap="round" />
          </svg>
        )}
      </div>
      {has2 && (
        <div style={{ position: "absolute", left: 540 - 470, width: 940, top: cy + h / 2 + 50, height: (940 * (p.f2h || 1)) / (p.f2w || 1),
          borderRadius: 24, overflow: "hidden", boxShadow: "0 24px 70px rgba(0,0,0,0.6)", opacity: Math.min(1, s2 * 1.3),
          scale: String(0.7 + 0.3 * s2), translate: `0px ${(1 - s2) * 70}px` }}>
          <Img src={staticFile(p.proof2 as string)} style={{ width: "100%", height: "100%" }} />
          {p.box2 && (() => { const k = 940 / (p.f2w || 1); const [x0, y0, x1, y1] = p.box2 as number[];
            const r2 = interpolate(f, [c + 10, c + 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
            return <svg width={940} height={(940 * (p.f2h || 1)) / (p.f2w || 1)} style={{ position: "absolute", left: 0, top: 0 }}>
              <ellipse cx={(x0 + x1) / 2 * k} cy={(y0 + y1) / 2 * k} rx={(x1 - x0) / 2 * k + 26} ry={(y1 - y0) / 2 * k + 16} fill="none" stroke="#ff3b30"
                strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - r2} strokeLinecap="round" /></svg>; })()}
        </div>
      )}
      <div style={{ position: "absolute", left: 0, width: "100%", top: chipTop, display: "flex", justifyContent: "center", opacity: Math.min(1, sChip * 1.4) }}>
        <div style={{ background: C.fire, color: "#fff", fontFamily: "CreatoX", fontSize: 62, padding: "14px 40px", borderRadius: 999, letterSpacing: -1,
          boxShadow: "0 18px 50px rgba(255,122,47,0.45)", scale: String(0.6 + 0.4 * sChip) }}>{chipTxt}</div>
      </div>
    </AbsoluteFill>
  );
};

// André hero (Hook 11): big avatar with drawn Instagram ring, follower counter + circle, "R$ 1 milhão"
type HP = { cues: number[]; avatar: string; handle: string; followers: number };
export const ProfileHero: React.FC<HP> = (p) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const out = useOut();
  const a = cue(p, 0, 0), b = cue(p, 1, 24), c = cue(p, 2, 40);
  const s = spring({ frame: f - a, fps, config: { damping: 12, stiffness: 110 } });
  const ring = interpolate(f, [a + 4, a + 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.45, 0, 0.2, 1) });
  const sM = spring({ frame: f - c, fps, config: { damping: 10, stiffness: 170 } });
  const cx = 540, cy = 600, r = 215;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Fonts /><BG />
      <div style={{ position: "absolute", left: cx - r * 1.5, top: cy - r * 1.5, width: r * 3, height: r * 3, borderRadius: "50%",
        background: `radial-gradient(circle, ${C.fire}55 0%, transparent 65%)`, opacity: s }} />
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <defs><linearGradient id="ig" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stopColor="#feda75" /><stop offset="0.35" stopColor="#fa7e1e" />
          <stop offset="0.65" stopColor="#d62976" /><stop offset="1" stopColor="#962fbf" /></linearGradient></defs>
        <circle cx={cx} cy={cy} r={r + 22} fill="none" stroke="url(#ig)" strokeWidth={14} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ring}
          transform={`rotate(-90 ${cx} ${cy})`} strokeLinecap="round" />
      </svg>
      <div style={{ position: "absolute", left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: "50%", overflow: "hidden",
        scale: String(0.6 + 0.4 * s), opacity: Math.min(1, s * 1.5), boxShadow: "0 30px 90px rgba(0,0,0,0.6)" }}>
        <Img src={staticFile(p.avatar)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>

      {(() => { const sF = spring({ frame: f - b, fps, config: { damping: 12, stiffness: 150 } }); const FW = 560, FH = FW * 132 / 270;
        return (<>
          <div style={{ position: "absolute", left: 540 - FW / 2, top: cy + r + 90, width: FW, height: FH, borderRadius: 26, overflow: "hidden",
            boxShadow: "0 24px 70px rgba(0,0,0,0.6), 0 0 0 2px rgba(255,255,255,0.08)", opacity: Math.min(1, sF * 1.4), scale: String(0.7 + 0.3 * sF) }}>
            <Img src={staticFile("people/andre_followers.jpg")} style={{ width: "100%", height: "100%" }} />
          </div>
          <svg width={1080} height={1920} style={{ position: "absolute" }}>
            <Ink d={R.ellipse(540, cy + r + 90 + FH / 2, FW + 70, FH + 50, 88, { strokeWidth: 8 })} at={b + 14} dur={14} color={"#ff3b30"} width={9} />
          </svg>
        </>); })()}
      <div style={{ position: "absolute", top: 230, width: "100%", display: "flex", justifyContent: "center", opacity: Math.min(1, sM * 1.4) }}>
        <div style={{ background: C.fire, color: "#fff", fontFamily: "CreatoX", fontSize: 66, padding: "14px 44px", borderRadius: 999,
          scale: String(0.6 + 0.4 * sM), boxShadow: "0 18px 50px rgba(255,122,47,0.45)" }}>R$ 1 milhão</div>
      </div>
    </AbsoluteFill>
  );
};
