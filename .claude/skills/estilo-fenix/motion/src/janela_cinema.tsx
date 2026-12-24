// Estilo "janela cinema" (Roteiro 02 da Fênix, referência Hormozi): vídeo dentro de uma janela arredondada no fundo preto,
// gancho em letra pesada + manuscrita amarela, legenda amarela embaixo, trechos em desenho e um momento em preto e branco.
// Use: copie para o projeto, escreva seu Roteiro, faça `const Video = () => <Janela roteiro={meu} />` e registre <Composition component={Video} ... />
// no Root.tsx (não passe o roteiro por defaultProps: os desenhos em `cenas` não sobrevivem à serialização).
import React from "react";
import { AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Ink, R } from "./lib";

const FPS = 30;
const WIN = { x: 16, y: 460, w: 1048, h: 680, r: 30 }; // y 460: centralizada na área livre do Reels (622 ficou "muito pra baixo")
const CAP_TOP = 1188;
const YEL = "#FBF43E", WHITE = "#ffffff", FIRE = "#ff7a2f", BG = "#0b0b12";
const T = (s: number) => Math.round(s * FPS);

// recorte da fonte 1920x1080 a partir de t: x, y e largura em px (w2 = aproxima até essa largura; bw = preto e branco)
type Plano = { t: number; x: number; y: number; w: number; w2?: number; bw?: boolean };
export type Roteiro = {
  video: string; // em public/
  planos: Plano[];
  gancho: { t: number; txt: string; mao?: boolean; size: number; top: number }[];
  ganchoFim: number;
  legenda: [number, string][]; // [início em s, bloco curto de 1 a 3 palavras]
  fecho?: { t: number; linhas: string[]; risco: number }; // frase final manuscrita e riscada
  cenas?: { de: number; ate: number; el: React.ReactNode }[]; // desenhos (tempo local: 0 = começo da cena)
};

export const EXEMPLO: Roteiro = {
  video: "video.mp4",
  planos: [
    { t: 0, x: 0, y: 30, w: 1250 },
    { t: 3.9, x: 150, y: 0, w: 1500 },
    { t: 7, x: 260, y: 40, w: 1290 },
    { t: 11.8, x: 210, y: 0, w: 1460, w2: 1280, bw: true },
  ],
  gancho: [
    { t: 0, txt: "FRASE FORTE.", size: 92, top: 40 },
    { t: 1.2, txt: "SEGUNDA PARTE", mao: true, size: 98, top: 150 },
    { t: 2.6, txt: "VIRADA.", mao: true, size: 250, top: 318 },
  ],
  ganchoFim: 3.86,
  legenda: [[0, "primeiro"], [0.4, "bloco curto"]],
  fecho: { t: 13, linhas: ["ÚLTIMA", "PALAVRA."], risco: 13.3 },
};

const Fonts = () => (
  <style>{`
  @font-face{font-family:MB;src:url(${staticFile("Montserrat-900.ttf")})}
  @font-face{font-family:MX;src:url(${staticFile("Montserrat-800.ttf")})}
  @font-face{font-family:Hand;src:url(${staticFile("Kalam-400.ttf")})}
  @font-face{font-family:HandB;src:url(${staticFile("Kalam-700.ttf")})}`}</style>
);


const Falante: React.FC<{ r: Roteiro }> = ({ r }) => {
  const t = useCurrentFrame() / FPS;
  let i = 0;
  r.planos.forEach((p, k) => { if (t >= p.t) i = k; });
  const p = r.planos[i], fim = r.planos[i + 1]?.t ?? p.t + 4;
  const w = p.w2 ? interpolate(t, [p.t, fim], [p.w, p.w2], { extrapolateRight: "clamp" }) : p.w;
  const razao = WIN.w / WIN.h, h = w / razao;
  const x = Math.max(0, Math.min(1920 - w, p.x + (p.w - w) / 2));
  const y = Math.max(0, Math.min(1080 - h, p.y + (p.w - w) / razao / 2));
  return (
    <div style={{ position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${WIN.w / w}) translate(${-x}px, ${-y}px)`,
      filter: p.bw ? "grayscale(1) contrast(1.12) brightness(0.98)" : "none" }}>
      <OffthreadVideo src={staticFile(r.video)} muted style={{ width: 1920, height: 1080 }} />
    </div>
  );
};

// palco escuro para desenho em traço (coloque <Ink .../> dentro; quadros locais da cena)
export const Palco: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 6], [0, 1], { extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const drift = interpolate(f, [0, dur], [1, 1.04]);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, #22203a 0%, ${BG} 72%)` }}>
      <AbsoluteFill style={{ opacity: e, transform: `scale(${drift * (0.95 + 0.05 * e)})`, filter: `blur(${(1 - e) * 8}px)` }}>
        <svg viewBox={`0 0 ${WIN.w} ${WIN.h}`} width="100%" height="100%">{children}</svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Gancho: React.FC<{ r: Roteiro }> = ({ r }) => {
  const f = useCurrentFrame();
  if (f >= T(r.ganchoFim)) return null;
  return (
    <AbsoluteFill>
      {r.gancho.filter((g) => f >= T(g.t)).map((g) => ( // entrada seca, sem animação
        <div key={g.txt} style={{ position: "absolute", left: 30, top: g.top, whiteSpace: "nowrap", lineHeight: 1, fontSize: g.size,
          fontFamily: g.mao ? "Hand" : "MB", color: g.mao ? YEL : WHITE, letterSpacing: g.mao ? "0.01em" : "-0.035em",
          textShadow: "0 2px 10px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.4)" }}>{g.txt}</div>
      ))}
    </AbsoluteFill>
  );
};

const Fecho: React.FC<{ r: Roteiro }> = ({ r }) => {
  const f = useCurrentFrame();
  if (!r.fecho || f < T(r.fecho.t)) return null;
  const dim = interpolate(f, [T(r.fecho.t), T(r.fecho.t) + 5], [0, 0.55], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${dim})` }}>
      <div style={{ position: "absolute", width: "100%", top: 150, textAlign: "center", fontFamily: "Hand", color: YEL, fontSize: 150, lineHeight: 0.95 }}>
        {r.fecho.linhas.map((l) => <div key={l}>{l}</div>)}
      </div>
      <svg viewBox={`0 0 ${WIN.w} ${WIN.h}`} width="100%" height="100%" style={{ position: "absolute" }}>
        <Ink d={R.line(150, 360, 900, 300, 601, { strokeWidth: 12, roughness: 1.6 })} at={T(r.fecho.risco)} dur={8} color={FIRE} width={14} />
      </svg>
    </AbsoluteFill>
  );
};

const Legenda: React.FC<{ r: Roteiro }> = ({ r }) => {
  const t = useCurrentFrame() / FPS;
  if (r.fecho && t >= r.fecho.t) return null;
  const txt = r.legenda.filter(([s]) => t >= s).pop()?.[1];
  return !txt ? null : (
    <div style={{ position: "absolute", top: CAP_TOP, width: "100%", textAlign: "center", fontFamily: "MB", fontSize: 92, lineHeight: 1, color: YEL,
      letterSpacing: "-0.05em", whiteSpace: "nowrap", textShadow: "0 0 3px rgba(110,60,0,.95), 0 0 10px rgba(90,45,0,.7), 0 0 22px rgba(0,0,0,.6)" }}>{txt}</div>
  );
};

export const Janela: React.FC<{ roteiro?: Roteiro }> = ({ roteiro: r = EXEMPLO }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <Fonts />
    <div style={{ position: "absolute", left: WIN.x, top: WIN.y, width: WIN.w, height: WIN.h, borderRadius: WIN.r, overflow: "hidden" }}>
      <Falante r={r} />
      {r.cenas?.map((c, k) => (
        <Sequence key={k} from={T(c.de)} durationInFrames={T(c.ate) - T(c.de)}><Palco dur={T(c.ate) - T(c.de)}>{c.el}</Palco></Sequence>
      ))}
      <Gancho r={r} />
      <Fecho r={r} />
      <AbsoluteFill style={{ boxShadow: "inset 0 0 38px 10px rgba(0,0,0,.78), inset 0 0 120px rgba(0,0,0,.35)", borderRadius: WIN.r }} />
    </div>
    <Legenda r={r} />
  </AbsoluteFill>
);
