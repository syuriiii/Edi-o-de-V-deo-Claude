import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GLOBO, NOME } from "./logo";
import { H, TEMAS, Tema, W, Y, font } from "./tokens";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const eo = Easing.bezier(0.16, 1, 0.3, 1);
export const prog = (f: number, a: number, d: number, e = eo) => interpolate(f, [a, a + d], [0, 1], { ...clamp, easing: e });
export const useMola = (at: number, damping = 12, stiffness = 170) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return spring({ frame: f - at, fps, config: { damping, stiffness, mass: 0.7 } });
};
const Ctx = createContext<Tema>(TEMAS.escuro);
export const TemaP = Ctx.Provider;
export const useTema = () => useContext(Ctx);

// largura real do texto, para uma linha nunca passar da área útil
let cv: CanvasRenderingContext2D | null = null;
export const caber = (txt: string, max: number, largura: number, fam = font.title, peso = 400) => {
  cv = cv ?? document.createElement("canvas").getContext("2d")!;
  cv.font = `${peso} 100px "${fam}"`;
  return Math.min(max, (largura / cv.measureText(txt).width) * 100);
};

// curva em S das faixas do globo
const curva = (x: number, fase: number) => {
  const u = (x - W * 0.55) / W;
  return -230 * Math.tanh(u * 2.2) + 46 * Math.sin(u * 5 + fase);
};
export const faixa = (y: number, esp: number, fase: number) => {
  const xs = Array.from({ length: 28 }, (_, i) => -60 + (i * (W + 120)) / 27);
  const cima = xs.map((x) => `${x.toFixed(1)} ${(y + curva(x, fase)).toFixed(1)}`);
  const baixo = [...xs].reverse().map((x) => `${x.toFixed(1)} ${(y + esp + curva(x, fase + 0.25)).toFixed(1)}`);
  return `M${cima.join("L")}L${baixo.join("L")}Z`;
};

// ---------- fundo: faixas do globo ampliadas correndo devagar ----------
export const Fundo: React.FC = () => {
  const f = useCurrentFrame(); const t = useTema();
  const passo = 330, corre = (f * 1.6) % passo, volta = Math.floor((f * 1.6) / passo);
  return (
    <AbsoluteFill style={{ background: t.bg, overflow: "hidden" }}>
      <div style={{ position: "absolute", width: 1300, height: 1300, left: -110 + Math.sin(f / 45) * 60, top: 300 + Math.cos(f / 60) * 70, borderRadius: "50%",
        background: `radial-gradient(circle, ${t.brilho}, rgba(0,0,0,0) 66%)` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 9 }, (_, i) => (
          <path key={i} d={faixa(-420 + i * passo - corre, 128, f / 38)} fill={t.onda} opacity={t.ondaOp * (0.75 + 0.25 * Math.sin((i + volta) * 2.1))} />
        ))}
      </svg>
      <AbsoluteFill style={{ background: t.bg, opacity: 0.35, maskImage: "radial-gradient(ellipse at center, #000 20%, transparent 75%)" }} />
    </AbsoluteFill>
  );
};

// ---------- transição: as faixas do globo varrem a tela; no quadro "meio" cobrem tudo ----------
export const ONDA_MEIO = 7, ONDA_DUR = 18;
export const Onda: React.FC<{ inverte?: boolean }> = ({ inverte }) => {
  const f = useCurrentFrame();
  const p = f < ONDA_MEIO ? interpolate(f, [0, ONDA_MEIO], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) })
    : 1 + interpolate(f, [ONDA_MEIO + 1, ONDA_DUR], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const alt = H + 800;
  const y = interpolate(p, [0, 1, 2], [H + 700, -400, -alt - 700]);
  return (
    <AbsoluteFill style={{ transform: inverte ? "scale(-1,-1)" : undefined }}>
      <svg width={W} height={H} style={{ overflow: "visible" }}>
        <path d={faixa(y - 360, 90, 0.4)} fill={Y} /><path d={faixa(y - 190, 120, 0.2)} fill="#0A0A09" />
        <path d={faixa(y, alt, 0)} fill={Y} />
        <path d={faixa(y + alt + 70, 120, 0.2)} fill="#0A0A09" /><path d={faixa(y + alt + 270, 90, 0.4)} fill={Y} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------- logo ----------
export const Globo: React.FC<{ tam: number; at?: number; cor?: string; gira?: boolean; parado?: boolean }> = ({ tam, at = 0, cor = Y, gira, parado }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return (
    <svg viewBox="0 0 298 298" width={tam} height={tam} style={{ overflow: "visible", display: "block" }}>
      <defs><clipPath id="gc"><circle cx="149" cy="149" r="146" /></clipPath></defs>
      <g clipPath="url(#gc)">
        {GLOBO.map((d, i) => {
          const s = parado ? 1 : spring({ frame: f - at - i * 3, fps, config: { damping: 15, stiffness: 95, mass: 0.8 } });
          const lado = i % 2 ? 1 : -1;
          const bal = gira ? Math.sin(f / 14 + i * 0.8) * 3 : 0;
          return <path key={i} d={d} fill={cor} transform={`translate(${(1 - s) * 330 * lado + bal} ${(1 - s) * -120 * lado})`} />;
        })}
      </g>
    </svg>
  );
};
export const Nome: React.FC<{ larg: number; cor: string }> = ({ larg, cor }) => (
  <svg viewBox="0 0 314 53" width={larg} style={{ display: "block" }}><path d={NOME} fill={cor} fillRule="evenodd" /></svg>
);

// ---------- peças de texto ----------
export const Kicker: React.FC<{ txt: string; at?: number }> = ({ txt, at = 4 }) => {
  const f = useCurrentFrame(); const t = useTema(); const p = prog(f, at, 12);
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 16, padding: "13px 32px 13px 18px", borderRadius: 999, background: t.cartao, border: `2px solid ${t.borda}`,
      opacity: p, transform: `translateY(${(1 - p) * 20}px)`, fontFamily: font.small, fontWeight: 700, fontSize: 30, letterSpacing: "0.12em", color: t.texto }}>
      <Globo tam={38} parado cor={t.destaque} />{txt.toUpperCase()}
    </div>
  );
};
export const Titulo: React.FC<{ txt: string; at?: number; max?: number; larg?: number }> = ({ txt, at = 7, max = 176, larg = 880 }) => {
  const f = useCurrentFrame(); const t = useTema();
  const T = txt.toUpperCase(); const size = caber(T, max, larg);
  return (
    <div style={{ display: "flex", justifyContent: "center", gap: size * 0.2, fontFamily: font.title, fontSize: size, lineHeight: 1, color: t.titulo, marginTop: 28, whiteSpace: "nowrap" }}>
      {T.split(" ").map((w, i) => {
        const p = prog(f, at + i * 3, 14);
        return <span key={i} style={{ overflow: "hidden", paddingTop: size * 0.08 }}><span style={{ display: "inline-block", transform: `translateY(${(1 - p) * 105}%) rotate(${(1 - p) * 6}deg)` }}>{w}</span></span>;
      })}
    </div>
  );
};
// sublinhado = uma faixa ondulada do globo, desenhada
export const Risco: React.FC<{ at?: number; larg?: number }> = ({ at = 16, larg = 260 }) => {
  const f = useCurrentFrame(); const t = useTema();
  return (
    <svg viewBox="0 0 260 40" width={larg} style={{ display: "block", margin: "14px auto 0" }}>
      <path d="M8 28 C60 6 100 12 140 20 S220 26 252 8" pathLength={1} fill="none" stroke={t.destaque} strokeWidth={9} strokeLinecap="round" strokeDasharray="1 1" strokeDashoffset={1 - prog(f, at, 18)}
        opacity={f >= at ? 1 : 0} />
    </svg>
  );
};

// ---------- ícones de linha, desenhados no traço (viewBox 100) ----------
export const ICONES: Record<string, string[]> = {
  escudo: ["M50 8 L84 20 V48 C84 70 68 84 50 92 C32 84 16 70 16 48 V20 Z", "M34 50 l12 12 l22 -25"],
  carro: ["M10 66 V52 L20 48 L30 30 H66 L80 48 L90 53 V66 H82", "M66 66 H36", "M20 66 H10", "M28 58 a9 9 0 1 0 .1 0", "M74 58 a9 9 0 1 0 .1 0", "M24 48 H78", "M49 31 V48"],
  casa: ["M10 48 L50 14 L90 48", "M20 41 V86 H80 V41", "M41 86 V60 H59 V86"],
  vida: ["M50 84 C24 64 12 51 12 34 C12 22 21 15 31 15 C40 15 47 21 50 28 C53 21 60 15 69 15 C79 15 88 22 88 34 C88 51 76 64 50 84 Z", "M18 46 H36 L43 34 L53 58 L60 46 H82"],
  familia: ["M30 18 a10 10 0 1 0 .1 0", "M70 18 a10 10 0 1 0 .1 0", "M50 46 a8 8 0 1 0 .1 0", "M12 84 V64 C12 52 20 46 30 46 C34 46 37 47 39 49", "M88 84 V64 C88 52 80 46 70 46 C66 46 63 47 61 49", "M34 88 V80 C34 72 41 68 50 68 C59 68 66 72 66 80 V88"],
  dinheiro: ["M50 10 a40 40 0 1 0 .1 0", "M64 36 C61 30 56 28 50 28 C42 28 36 32 36 39 C36 54 65 45 65 61 C65 68 58 72 50 72 C42 72 37 69 34 63", "M50 20 V80"],
  documento: ["M22 10 H62 L80 28 V90 H22 Z", "M62 10 V28 H80", "M35 46 H67", "M35 60 H67", "M35 74 H54"],
  relogio: ["M50 10 a40 40 0 1 0 .1 0", "M50 26 V50 L66 60"],
  alerta: ["M50 12 L92 86 H8 Z", "M50 38 V60", "M50 72 V73"],
  celular: ["M30 8 H70 a6 6 0 0 1 6 6 V86 a6 6 0 0 1 -6 6 H30 a6 6 0 0 1 -6 -6 V14 a6 6 0 0 1 6 -6 Z", "M44 80 H56"],
  empresa: ["M18 90 V14 H60 V90", "M60 40 H84 V90", "M10 90 H90", "M30 28 H36 M44 28 H50 M30 44 H36 M44 44 H50 M30 60 H36 M44 60 H50", "M70 54 H75 M70 68 H75"],
  mapa: ["M50 92 C30 66 18 52 18 38 C18 20 32 8 50 8 C68 8 82 20 82 38 C82 52 70 66 50 92 Z", "M50 25 a13 13 0 1 0 .1 0"],
  conversa: ["M12 16 H88 V66 H46 L28 84 V66 H12 Z", "M28 34 H72", "M28 49 H58"],
  saude: ["M38 12 H62 V38 H88 V62 H62 V88 H38 V62 H12 V38 H38 Z"],
  viagem: ["M50 8 C55 8 57 16 57 24 V38 L92 60 V70 L57 59 V76 L67 84 V91 L50 86 L33 91 V84 L43 76 V59 L8 70 V60 L43 38 V24 C43 16 45 8 50 8 Z"],
  subir: ["M12 86 H90", "M16 70 L38 48 L54 60 L86 24", "M66 22 H87 V43"],
};
export const Icone: React.FC<{ nome: string; tam: number; at?: number; cor?: string; esp?: number }> = ({ nome, tam, at = 0, cor, esp = 5 }) => {
  const f = useCurrentFrame(); const t = useTema();
  return (
    <svg viewBox="0 0 100 100" width={tam} height={tam} fill="none" stroke={cor ?? t.destaque} strokeWidth={esp} strokeLinecap="round" strokeLinejoin="round" style={{ display: "block", overflow: "visible" }}>
      {(ICONES[nome] ?? ICONES.escudo).map((d, i) => {
        const p = prog(f, at + i * 3, 18);
        return <path key={i} d={d} pathLength={1} strokeDasharray={p >= 1 ? undefined : "1 1"} strokeDashoffset={1 - p} opacity={p > 0 ? 1 : 0} />;
      })}
    </svg>
  );
};
