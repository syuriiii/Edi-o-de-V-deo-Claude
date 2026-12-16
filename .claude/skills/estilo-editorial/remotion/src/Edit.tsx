import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { HeroStack, Row, Word } from "./components/HeroStack";
import { LineCaptions, PillCaptions } from "./components/Captions";
import { DarkHudScene, WhiteGridScene, Flash, NoteCardScene, CTAButton, FadeToBlack, BlackScene, BlurSpeakerScene } from "./components/Scenes";
import { BRoll, BRollClip, SPLIT_SEAM } from "./components/BRoll";
import { MountainScene, LightScene } from "./components/MotionBroll";
import { Speaker, Zoom, chinMax, FacePt } from "./components/Speaker";
import { FPS, H, type, corte } from "./tokens";
import plano from "./plano.json";
import rosto from "./rosto.json";

// ==================================================================
// Edit = renderizador genérico do estilo editorial. TODA a edição vem de src/plano.json
// (gerado por scripts/planejar.py e revisado pelo Claude). Não edite este arquivo por vídeo.
// ==================================================================
type Txt =
  | { tipo: "pilha"; ate: number; linhas: { k: "small" | "hero" | "heavy"; p: string; embaralhar?: boolean; sweep?: boolean }[]; lugar?: Lugar; tema?: "auto" | "escuro" | "claro" }
  | { tipo: "legenda"; ate: number; blocos: string[]; lugar?: Lugar }
  | { tipo: "pilula"; ate: number; blocos: { texto: string; em: number }[] };
type Lugar = "auto" | "fala" | "centro" | "alto" | "baixo";
type Cena = { tipo: string; de: number; ate: number; itens?: string; final?: { texto: string; em: number } };
type Plano = {
  duracao: number; video: string; zoom_base?: number;
  zooms: { de: number; ate: number; escala: number; seco?: boolean }[];
  cenas: Cena[];
  broll: { src: string; de: number; ate: number; tratamento: "split" | "janela" | "tela_cheia"; foco?: { x: number; y: number }; push?: number }[];
  textos: Txt[];
  flashes?: number[]; cta?: { texto: string; de: number; ate: number }; fim_preto?: { de: number; ate: number };
  sfx?: { arq: string; em: number; vol?: number }[]; musica?: { arq: string; vol?: number; de?: number; fade_fim?: number };
};
const P = plano as unknown as Plano;
corte.seco = (P as any).cortes_secos ?? true;
const face = rosto as unknown as FacePt[];
export const EDIT_FRAMES = Math.ceil(P.duracao * FPS);

const W_ = (s: string): Word[] => s.trim().split(/\s+/).map((t) => { const i = t.lastIndexOf("@"); return { w: t.slice(0, i), at: parseFloat(t.slice(i + 1)) }; });
const zooms: Zoom[] = P.zooms.map((z) => ({ from: z.de, to: z.ate, scale: z.escala, snap: z.seco }));
const base = P.zoom_base ?? 1.18;
const LIGHT = new Set(["papel", "papel_arcos"]);
const ART_HIGH = new Set(["montanha", "montanha_topo"]); // ilustração ocupa a metade de baixo
const cover = (t: number) => P.cenas.find((c) => t >= c.de && t < c.ate);
const brollAt = (t: number) => P.broll.find((b) => t >= b.de && t < b.ate);

// ---- texto x rosto (MANUAL §Texto): logo abaixo do queixo, nunca na UI do Reels ----
const FACE_GAP = 0.025 * H, SAFE_BOTTOM = 0.78 * H, SAFE_FLOOR = 0.5 * H;
const chin = (a: number, b: number) => chinMax(a, b, face, zooms, base);
const lugarDe = (l: Lugar | undefined, t: number): Lugar => {
  if (l && l !== "auto") return l;
  const c = cover(t); const b = brollAt(t);
  if (c && ART_HIGH.has(c.tipo)) return "alto";
  if (c || (b && b.tratamento !== "split")) return "centro";
  return "fala";
};

const Pilha: React.FC<{ x: Extract<Txt, { tipo: "pilha" }> }> = ({ x }) => {
  const rows: Row[] = x.linhas.map((l) => l.k === "small" ? { kind: "small", words: W_(l.p), scramble: l.embaralhar } as Row
    : l.k === "hero" ? { kind: "hero", words: W_(l.p), sweep: l.sweep !== false } as Row : { kind: "heavy", words: W_(l.p) } as Row);
  const t0 = Math.min(...rows.flatMap((r) => r.words.map((w) => w.at)));
  const c = cover(t0);
  // papel com B-roll em janela no meio: o texto fica sobre o vídeo → branco (tema escuro)
  const theme = x.tema === "claro" || ((!x.tema || x.tema === "auto") && c && LIGHT.has(c.tipo) && !brollAt(t0)) ? "light" : "dark";
  const lg = lugarDe(x.lugar, t0);
  if (lg === "fala") return <HeroStack rows={rows} out={x.ate} theme={theme} centerY={0} topMin={Math.max(SAFE_FLOOR, chin(t0 - 0.1, x.ate) + FACE_GAP)} bottomMax={SAFE_BOTTOM} />;
  const cy = lg === "alto" ? 0.33 : lg === "baixo" ? 0.68 : 0.54;
  return <HeroStack rows={rows} out={x.ate} theme={theme} centerY={cy} bottomMax={SAFE_BOTTOM} />;
};

const Legenda: React.FC<{ x: Extract<Txt, { tipo: "legenda" }> }> = ({ x }) => {
  const chunks = x.blocos.map(W_);
  const t0 = Math.min(...chunks.flat().map((w) => w.at));
  const lg = lugarDe(x.lugar, t0);
  let y: number;
  if (lg === "fala") y = Math.min(Math.max(SAFE_FLOOR, chin(t0 - 0.1, x.ate) + FACE_GAP) + type.captionSize * 0.8, SAFE_BOTTOM - 20) / H;
  else y = lg === "alto" ? 0.33 : lg === "baixo" ? 0.7 : 0.54;
  const c = cover(t0);
  return <LineCaptions chunks={chunks} out={x.ate} y={y} light={!!c && LIGHT.has(c.tipo) && !brollAt(t0)} />;
};

const CenaC: React.FC<{ c: Cena }> = ({ c }) => {
  switch (c.tipo) {
    case "hud": return <DarkHudScene from={c.de} to={c.ate} />;
    case "preto": return <BlackScene from={c.de} to={c.ate} />;
    case "papel": return <WhiteGridScene from={c.de} to={c.ate} />;
    case "papel_arcos": return <WhiteGridScene from={c.de} to={c.ate} arcs />;
    case "desfoque": return <BlurSpeakerScene from={c.de} to={c.ate} />;
    case "montanha": return <MountainScene from={c.de} to={c.ate} variant="climb" />;
    case "montanha_topo": return <MountainScene from={c.de} to={c.ate} variant="summit" />;
    case "luz": return <LightScene from={c.de} to={c.ate} />;
    case "lista": return (<>
      <DarkHudScene from={c.de} to={c.ate} />
      <NoteCardScene from={c.de} to={c.ate} items={W_(c.itens ?? "")} finale={{ text: c.final?.texto ?? "", at: c.final?.em ?? c.ate }} />
    </>);
    default: throw new Error(`plano.json: cena desconhecida "${c.tipo}"`);
  }
};

export const Edit: React.FC = () => {
  const splits = P.broll.filter((b) => b.tratamento === "split").map((b) => ({ from: b.de, to: b.ate }));
  const clips: BRollClip[] = P.broll.map((b) => ({ src: b.src, from: b.de, to: b.ate, focus: b.foco, push: b.push,
    treatment: b.tratamento === "janela" ? "window" : b.tratamento === "tela_cheia" ? "full" : "split" }));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Speaker src={P.video} face={face} zooms={zooms} base={base} splits={splits} />
      {/* fundos: a cena que vem ANTES do B-roll de janela fica embaixo dele */}
      {P.cenas.map((c, i) => <CenaC key={`c${i}`} c={c} />)}
      {P.broll.filter((b) => b.tratamento === "janela" && !cover(b.de + 0.01)).map((b, i) => <DarkHudScene key={`bh${i}`} from={b.de} to={b.ate} />)}
      <BRoll clips={clips} />
      {P.textos.map((x, i) => x.tipo === "pilha" ? <Pilha key={`t${i}`} x={x} />
        : x.tipo === "legenda" ? <Legenda key={`t${i}`} x={x} />
        : <PillCaptions key={`t${i}`} out={x.ate} y={SPLIT_SEAM} chunks={x.blocos.map((b) => ({ text: b.texto, at: b.em }))} />)}
      {(P.flashes ?? []).map((t, i) => <Flash key={`f${i}`} at={t} />)}
      {P.cta && <CTAButton from={P.cta.de} to={P.cta.ate} text={P.cta.texto} y={0.76} />}
      {P.fim_preto && <FadeToBlack from={P.fim_preto.de} to={P.fim_preto.ate} />}
      {(P.sfx ?? []).map((s, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, Math.round(s.em * FPS))}><Audio src={staticFile(s.arq)} volume={s.vol ?? 0.5} /></Sequence>
      ))}
      {P.musica && <Audio src={staticFile(P.musica.arq)} startFrom={Math.round((P.musica.de ?? 0) * FPS)}
        volume={(f) => (P.musica!.vol ?? 0.12) * Math.min(1, Math.max(0, (EDIT_FRAMES - f) / ((P.musica!.fade_fim ?? 1.5) * FPS)))} />}
    </AbsoluteFill>
  );
};
