// Motor da colagem 2.5D. Tudo vem do cena.json (ver MANUAL.md). Renderiza a 12 fps de propósito.
import React from "react";
import { AbsoluteFill, Composition, Easing, Img, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame } from "remotion";

type K = { t: number; ease?: string; [k: string]: any };
type Linha = { p: [string, number, number?][]; // [palavra, início em s, tamanho próprio opcional]
  tam?: number; tarja?: string | null; cor?: string; dx?: number }; // tarja: "teal" | "azul" | "mista" ou qualquer cor CSS
type Camada = {
  img?: string; cor?: string; texto?: Linha[]; x: number; y: number; larg?: number; alt?: number; z?: number;
  de?: number; ate?: number; rot?: number; op?: number; blur?: number; espelho?: boolean; ancora?: "centro" | "base";
  anim?: K[]; alinha?: "left" | "center" | "right"; corTexto?: string; pivo?: string; filtro?: string; sombra?: boolean;
};
type Cena = { ini: number; fim: number; fundo?: string; pb?: boolean; entra?: { tipo: "corte" | "escuro" | "fusao"; dur?: number };
  camera: K[]; camadas: Camada[]; flashes?: number[] };
type Projeto = { marca?: { img: string; x: number; y: number; larg: number; op?: number; de?: number; ate?: number }; largura: number; altura: number; dur: number; cenas: Cena[] };

const FPS = 12;
const D = 1000; // distância da câmera ao plano z=0 em que 1 unidade = 1 px
const EASES: Record<string, (n: number) => number> = {
  chega: Easing.out(Easing.exp), // movimento padrão: arranca rápido e pousa macio
  vaivem: Easing.inOut(Easing.cubic),
  linear: (n) => n,
  quica: Easing.out(Easing.back(1.6)),
  cai: Easing.in(Easing.quad),
  salto: (n) => (n >= 1 ? 1 : 0),
};
// valor da propriedade no tempo t; o "ease" fica no quadro-chave de CHEGADA
const val = (ks: K[] | undefined, p: string, t: number, padrao: number): number => {
  const l = (ks ?? []).filter((k) => k[p] !== undefined);
  if (!l.length) return padrao;
  if (t <= l[0].t) return l[0][p];
  for (let i = 1; i < l.length; i++)
    if (t <= l[i].t) {
      const n = (t - l[i - 1].t) / Math.max(1e-6, l[i].t - l[i - 1].t);
      return l[i - 1][p] + (l[i][p] - l[i - 1][p]) * (EASES[l[i].ease ?? "chega"] ?? EASES.chega)(n);
    }
  return l[l.length - 1][p];
};

const TARJAS: Record<string, string> = {
  teal: "#176572",
  azul: "#1c4c7c",
  mista: "linear-gradient(90deg,#1c4c7c 0%,#176572 75%)",
};

const Texto: React.FC<{ c: Camada; t: number }> = ({ c, t }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: { left: "flex-start", center: "center", right: "flex-end" }[c.alinha ?? "center"] }}>
    {c.texto!.map((l, i) => {
      const tam = l.tam ?? 84;
      const visivel = t >= l.p[0][1] - 1e-3; // a tarja entra INTEIRA junto com a 1ª palavra da linha
      return (
        <div key={i} style={{ position: "relative", height: tam * 0.8, marginLeft: l.dx ?? 0, opacity: visivel ? 1 : 0,
          fontFamily: "Colagem", fontSize: tam, letterSpacing: "-0.055em", wordSpacing: "0.07em", lineHeight: `${tam * 0.8}px`, whiteSpace: "pre",
          textShadow: l.tarja || c.corTexto ? undefined : "0 0 18px rgba(8,16,13,.75), 0 1px 5px rgba(8,16,13,.55)", color: l.cor ? l.cor : l.tarja ? "#f6eef4" : c.corTexto ?? "#f1e6e2" }}>
          {l.tarja ? <div style={{ position: "absolute", zIndex: 0, left: -tam * 0.11, right: -tam * 0.06, top: -tam * 0.01, height: tam * 0.81, background: TARJAS[l.tarja] ?? l.tarja }} /> : null}
          {l.p.map(([w, ini, prop], j) => {
            // revelação da esquerda para a direita com borda desfocada, ~3 quadros de 12 fps
            const n = Math.max(0, Math.min(1, (t - ini + 1 / FPS) / (3 / FPS)));
            const a = n * 150 - 50;
            const m = n >= 1 ? undefined : `linear-gradient(90deg,#000 ${a}%,transparent ${a + 50}%)`;
            return (
              <span key={j} style={{ position: "relative", zIndex: 1, display: "inline-block", fontSize: prop, opacity: n > 0 ? 1 : 0, maskImage: m, WebkitMaskImage: m,
                padding: "0.3em 0.12em", margin: "-0.3em -0.12em", filter: n < 1 ? `blur(${(1 - n) * tam * 0.03}px)` : undefined }}>
                {w + (j < l.p.length - 1 ? " " : "")}
              </span>
            );
          })}
        </div>
      );
    })}
  </div>
);

const CenaView: React.FC<{ c: Cena; t: number; w: number; h: number }> = ({ c, t, w, h }) => {
  // leve tremor de mão, muda a cada quadro de 12 fps
  const q = Math.round(t * FPS);
  const treme = val(c.camera, "treme", t, 1.2);
  const cx = val(c.camera, "x", t, w / 2) + Math.sin(q * 1.7) * treme;
  const cy = val(c.camera, "y", t, h / 2) + Math.cos(q * 2.3) * treme;
  const dist = val(c.camera, "dist", t, D);
  const foco = val(c.camera, "foco", t, 0);
  const giro = val(c.camera, "giro", t, 0);
  const abertura = val(c.camera, "abertura", t, 1);
  const quadroFlash = (c.flashes ?? []).map((f) => q - Math.round(f * FPS)).find((n) => n === 0 || n === 1);
  const filtro = [c.pb ? "grayscale(1) contrast(1.12)" : "", quadroFlash === 0 ? "invert(1) saturate(1.3) brightness(1.1)" : "", quadroFlash === 1 ? "url(#flash2)" : ""].join(" ").trim();
  return (
    <AbsoluteFill style={{ background: c.fundo ?? "#8d837b", overflow: "hidden", filter: filtro || undefined }}>
      <AbsoluteFill style={{ transform: `rotate(${giro}deg)` }}>
        {c.camadas
          .map((k, i) => ({ k, i, z: val(k.anim, "z", t, k.z ?? 0) }))
          .filter(({ k, z }) => t >= (k.de ?? -1) && t < (k.ate ?? 1e9) && dist + z > 60)
          .sort((a, b) => b.z - a.z || a.i - b.i) // fundo -> frente; empate = ordem do arquivo
          .map(({ k, i, z }) => {
            const s = D / (dist + z);
            const x = (k.x + val(k.anim, "dx", t, 0) - cx) * s + w / 2;
            const y = (k.y + val(k.anim, "dy", t, 0) - cy) * s + h / 2;
            const e = val(k.anim, "esc", t, 1);
            const rot = (k.rot ?? 0) + val(k.anim, "rot", t, 0);
            const op = val(k.anim, "op", t, k.op ?? 1);
            const desf = k.blur ?? (k.texto ? 0 : Math.min(22, Math.max(0, (Math.abs(D / (dist + z) - D / (dist + foco)) * 13 - 0.6) * abertura)));
            const ay = k.ancora === "base" ? -100 : -50;
            const larg = (k.larg ?? w) * s * e;
            const rev = val(k.anim, "rev", t, 1); // 0 -> 1: a imagem se revela da esquerda para a direita
            const comum: React.CSSProperties = { position: "absolute", left: x, top: y, opacity: op, transformOrigin: k.pivo ?? (k.ancora === "base" ? "50% 100%" : "50% 50%") };
            const fx = [k.filtro ?? "", desf > 0.3 ? `blur(${desf.toFixed(1)}px)` : "", k.sombra ? `drop-shadow(0 ${10 * s}px ${14 * s}px rgba(10,14,12,.45))` : ""].join(" ").trim() || undefined;
            if (k.texto) {
              const ax = { left: 0, center: -50, right: -100 }[k.alinha ?? "center"];
              return <div key={i} style={{ ...comum, transformOrigin: "0 0", transform: `rotate(${rot}deg) scale(${s * e}) translate(${ax}%,-50%)`, filter: fx }}><Texto c={k} t={t} /></div>;
            }
            const tr = `translate(-50%,${ay}%) rotate(${rot}deg) scaleX(${k.espelho ? -1 : 1})`;
            if (k.cor) return <div key={i} style={{ ...comum, width: larg, height: (k.alt ?? 100) * s * e, background: k.cor, transform: tr, filter: fx }} />;
            return <Img key={i} src={staticFile(k.img!)} style={{ ...comum, clipPath: rev < 1 ? `inset(0 ${(1 - rev) * 100}% 0 0)` : undefined, width: larg, maxWidth: "none", transform: tr, filter: fx }} />;
          })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Video: React.FC<Projeto> = ({ cenas, largura, altura, marca }) => {
  const t = useCurrentFrame() / FPS + 1e-4;
  return (
    <AbsoluteFill style={{ background: "#040d0a" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        {/* 2º quadro do flash: sombra vira vermelho, luz vira verde */}
        <filter id="flash2" colorInterpolationFilters="sRGB">
          <feColorMatrix type="matrix" values="-.32 -.55 -.12 0 .86  .25 .48 .09 0 -.06  .05 .12 .05 0 .06  0 0 0 1 0" />
        </filter>
      </svg>
      {cenas.map((c, i) => {
        const prox = cenas[i + 1];
        const fus = prox?.entra?.tipo === "fusao" ? prox.entra.dur ?? 0.25 : 0; // a cena de baixo continua viva durante a fusão
        if (t < c.ini || t >= c.fim + fus) return null;
        const d = c.entra?.dur ?? (c.entra?.tipo === "escuro" ? 0.6 : 0.25);
        const ent = c.entra?.tipo === "fusao" || c.entra?.tipo === "escuro" ? Math.min(1, (t - c.ini) / d) : 1;
        const sai = prox?.entra?.tipo === "escuro" ? Math.min(1, (c.fim - t) / 0.4) : 1;
        // no "escuro" o texto NÃO escurece na entrada: a palavra já aparece no preto
        const so = (f: (k: Camada) => boolean) => ({ ...c, camadas: c.camadas.filter(f) });
        if (c.entra?.tipo === "escuro" && ent < 1)
          return (
            <React.Fragment key={i}>
              <AbsoluteFill style={{ filter: `brightness(${ent * ent})` }}><CenaView c={so((k) => !k.texto)} t={t} w={largura} h={altura} /></AbsoluteFill>
              <CenaView c={{ ...so((k) => !!k.texto), fundo: "transparent" }} t={t} w={largura} h={altura} />
            </React.Fragment>
          );
        return (
          <AbsoluteFill key={i} style={{ opacity: c.entra?.tipo === "fusao" ? ent : 1, filter: sai < 1 ? `brightness(${sai})` : undefined }}>
            <CenaView c={c} t={t} w={largura} h={altura} />
          </AbsoluteFill>
        );
      })}
      {/* marca-d'água fixa: não acompanha a câmera */}
      {marca && t >= (marca.de ?? 0) && t < (marca.ate ?? 1e9) ? <Img src={staticFile(marca.img)} style={{ position: "absolute", left: marca.x, top: marca.y, width: marca.larg, opacity: marca.op ?? 0.8, transform: "translate(-50%,-50%)" }} /> : null}
    </AbsoluteFill>
  );
};

const h = delayRender("fonte");
new FontFace("Colagem", `url(${staticFile("_fonte.ttf")})`).load().then((f) => { (document as any).fonts.add(f); continueRender(h); });

registerRoot(() => (
  <Composition id="Colagem" component={Video as any} fps={FPS} width={1080} height={1920} durationInFrames={12}
    defaultProps={{ largura: 1080, altura: 1920, dur: 1, cenas: [] } as any}
    calculateMetadata={({ props }: any) => ({ durationInFrames: Math.round(props.dur * FPS), width: props.largura, height: props.altura })} />
));
