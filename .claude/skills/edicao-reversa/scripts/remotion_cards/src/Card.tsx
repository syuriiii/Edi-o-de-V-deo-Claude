import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, spring, interpolate, Easing,
  delayRender, continueRender} from 'remotion';

export type Line = {font: string; text: string; color: string; size: number; base: number; xs: number[]; ws: number[]};
export type CardSpec = {id: number; dur: number; ill: number; plate: number; illBox: number[];
  band: number[] | null; lines: Line[]; illMotion: string; textMotion: string; isNew: boolean};

const FPS = 60;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const easeOut = Easing.out(Easing.cubic);

let fontsReady: Promise<void> | null = null;
const loadFonts = () => {
  if (!fontsReady) {
    const fs = [new FontFace('Sniglet', `url(${staticFile('Sniglet.ttf')})`),
                new FontFace('Jost', `url(${staticFile('Jost.ttf')})`, {weight: '100 900'})];
    fontsReady = Promise.all(fs.map((f) => f.load().then((ff) => { (document.fonts as any).add(ff); }))).then(() => undefined);
  }
  return fontsReady;
};

// ---------- illustration entrance (varies per card; "fade" = same motion as the reference) ----------
const illStyle = (m: string, f: number, isNew: boolean, dur: number): React.CSSProperties & {clip?: string} => {
  const t = f - 4;
  const sp = (damping: number, stiffness = 120, mass = 0.8) =>
    spring({frame: t, fps: FPS, config: {damping, stiffness, mass}});
  // idle: originals = slow zoom (como na referência); novos = flutua de leve
  const idleT = Math.max(0, f - 20);
  const idleScale = isNew ? 1 + 0.012 * Math.sin(idleT / 22) : 1 + 0.025 * idleT / Math.max(1, dur);
  const idleY = isNew ? 7 * Math.sin(idleT / 30) : 0;
  let o = 1, s = 1, x = 0, y = 0, r = 0, sy = 1, clip: string | undefined;
  if (t < 0) return {opacity: 0};
  switch (m) {
    case 'fade': {
      const p = interpolate(t, [0, 12], [0, 1], clamp);
      o = Math.min(1, p * 1.6); s = 0.9 + 0.1 * Easing.out(Easing.back(1.2))(p); break;
    }
    case 'pop': { const v = sp(9, 160); s = v; r = (1 - v) * -8; o = Math.min(1, t / 4); break; }
    case 'drop': { const v = sp(8, 140); y = (1 - v) * -620; o = Math.min(1, t / 3); sy = 1 + 0.06 * Math.sin(Math.min(1, v) * Math.PI); break; }
    case 'spin': { const v = sp(11, 110); s = v; r = (1 - v) * -160; o = Math.min(1, t / 5); break; }
    case 'rise': { const p = interpolate(t, [0, 16], [0, 1], {...clamp, easing: easeOut}); y = (1 - p) * 140; o = p; break; }
    case 'jump': {
      const v = sp(7, 170, 0.7); y = (1 - v) * 420;
      sy = 1 + 0.12 * Math.sin(Math.min(t / 22, 1) * Math.PI * 2) * Math.max(0, 1 - t / 30); s = 1 / Math.sqrt(sy);
      o = Math.min(1, t / 3); break;
    }
    case 'wipe': {
      const p = interpolate(t, [0, 18], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
      clip = `inset(0 ${100 - p * 100}% 0 0)`; s = 0.96 + 0.04 * p; break;
    }
  }
  return {opacity: o, clipPath: clip,
    transform: `translate(${x}px, ${y + idleY}px) rotate(${r}deg) scale(${s * idleScale}, ${s * sy * idleScale})`};
};

// ---------- sparkles (only on the new cards) ----------
const Sparkles: React.FC<{box: number[]; f: number; color: string}> = ({box, f, color}) => {
  const [x, y, w, h] = box;
  const pts = [[x - 30, y + 40, 0], [x + w + 20, y + 10, 9], [x + w + 35, y + h - 70, 18], [x - 45, y + h - 40, 27]];
  return (<>{pts.map(([px, py, d], i) => {
    const t = f - 22 - d; if (t < 0) return null;
    const cyc = (t % 70) / 70; const sc = Math.sin(Math.min(1, cyc * 2) * Math.PI);
    return (<svg key={i} width={60} height={60} viewBox="-30 -30 60 60"
      style={{position: 'absolute', left: px - 30, top: py - 30, transform: `scale(${sc}) rotate(${t * 2}deg)`, opacity: 0.85}}>
      <path d="M0,-26 C3,-6 6,-3 26,0 C6,3 3,6 0,26 C-3,6 -6,3 -26,0 C-6,-3 -3,-6 0,-26Z" fill={color} />
    </svg>);
  })}</>);
};

// ---------- label (per-glyph, same font metrics as the layout) ----------
const Label: React.FC<{lines: Line[]; f: number; m: string; t0: number}> = ({lines, f, m, t0}) => {
  const out: React.ReactNode[] = [];
  let gi = 0;
  lines.forEach((ln, li) => {
    const chars = Array.from(ln.text);
    // start of each line
    const per = m === 'bounce' ? 1.6 : 2;
    const lineStart = li === 0 ? t0 : t0 + (m === 'type' ? Array.from(lines[0].text).length * 2 + 6
                                       : m === 'slide' ? 8 : m === 'words' ? lines[0].text.split(' ').length * 6 + 2
                                       : Array.from(lines[0].text).length * per + 4);
    // word index per char
    let w = 0; const wordOf = chars.map((c) => { const k = w; if (c === ' ') w++; return k; });
    const nW = w + 1;
    chars.forEach((c, ci) => {
      gi++;
      if (c === ' ') return;
      const x = ln.xs[ci], cw = ln.ws[ci];
      let o = 1, dy = 0, s = 1, rot = 0;
      if (m === 'type') {
        const rr = f - lineStart - ci * 2; if (rr < 0) return;
        o = Math.min(1, (rr + 1) / 3); dy = 6 * (1 - easeOut(Math.min(1, (rr + 1) / 4)));
      } else if (m === 'bounce') {
        const rr = f - lineStart - ci * per; if (rr < 0) return;
        const v = spring({frame: rr, fps: FPS, config: {damping: 9, stiffness: 180, mass: 0.6}});
        dy = (1 - v) * -60; s = 0.4 + 0.6 * v; o = Math.min(1, rr / 3);
      } else if (m === 'words') {
        const rr = f - lineStart - wordOf[ci] * 6; if (rr < 0) return;
        const v = spring({frame: rr, fps: FPS, config: {damping: 10, stiffness: 160, mass: 0.7}});
        s = v; o = Math.min(1, rr / 3); rot = (1 - v) * (wordOf[ci] % 2 ? 6 : -6);
      } else if (m === 'slide') {
        const p = interpolate(f - lineStart - ci * 0.6, [0, 14], [0, 1], {...clamp, easing: easeOut});
        dy = (1 - p) * ln.size * 1.1; o = p;
      }
      const cx = x + cw / 2, cy = ln.base - ln.size * 0.35;
      out.push(<text key={`${li}-${ci}`} x={x} y={ln.base} fill={ln.color} opacity={o}
        clipPath={m === 'slide' ? `url(#cl${li})` : undefined}
        style={{fontFamily: ln.font, fontWeight: ln.font === 'Jost' ? 400 : 800, fontSize: ln.size, whiteSpace: 'pre'}}
        transform={`translate(0 ${dy}) rotate(${rot} ${cx} ${cy}) translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`}>{c}</text>);
    });
  });
  void gi;
  return (<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
    <defs>{lines.map((ln, li) => (<clipPath key={li} id={`cl${li}`} clipPathUnits="userSpaceOnUse">
      <rect x={0} y={ln.base - ln.size * 1.15} width={1080} height={ln.size * 1.5} /></clipPath>))}</defs>
    {out}</svg>);
};

export const Card: React.FC<{spec: CardSpec}> = ({spec}) => {
  const f = useCurrentFrame();
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => { loadFonts().then(() => continueRender(handle)); }, [handle]);
  const [x, y, w, h] = spec.illBox;
  let t0 = 16;
  let band: React.ReactNode = null;
  if (spec.band) {
    const [x0, y0, x1, y1] = spec.band; t0 = 20;
    const p = interpolate(f, [12, 20], [0, 1], {...clamp, easing: easeOut});
    band = <div style={{position: 'absolute', left: x0, top: y0, width: (x1 - x0) * p, height: y1 - y0, background: 'rgb(254,190,150)'}} />;
  }
  const accent = spec.lines[spec.lines.length - 1].color;
  return (
    <AbsoluteFill>
      <Img src={staticFile(`plate_${spec.plate}.png`)} style={{position: 'absolute', width: 1080, height: 1920}} />
      {spec.isNew && <Sparkles box={spec.illBox} f={f} color={accent} />}
      <div style={{position: 'absolute', left: x, top: y, width: w, height: h, transformOrigin: '50% 50%',
        ...illStyle(spec.illMotion, f, spec.isNew, spec.dur)}}>
        <Img src={staticFile(`ill_${spec.ill}.png`)} style={{width: '100%', height: '100%'}} />
      </div>
      {band}
      <Label lines={spec.lines} f={f} m={spec.textMotion} t0={t0} />
    </AbsoluteFill>
  );
};
