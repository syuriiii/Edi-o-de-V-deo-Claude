import React from "react";
import { AbsoluteFill, Audio, staticFile, Sequence } from "remotion";
import { HeroStack, Row, Word } from "./components/HeroStack";
import { LineCaptions, PillCaptions } from "./components/Captions";
import { DarkHudScene, WhiteGridScene, Flash, NoteCardScene, CTAButton, FadeToBlack } from "./components/Scenes";
import { BRoll, SPLIT_SEAM } from "./components/BRoll";
import { Speaker, Zoom, chinMax } from "./components/Speaker";
import face from "../public/subida/face.json";
import { FPS, H, type } from "./tokens";

// ==================================================================
// "A Subida" — user's talking-head edited with the editorial-serif-stack style.
// Word times from whisper (public/subida/words.json).
// ==================================================================
export const SUBIDA_FRAMES = Math.ceil(46.1 * FPS);

const W_ = (s: string): Word[] => s.trim().split(/\s+/).map((t) => { const [w, at] = t.split("@"); return { w, at: parseFloat(at) }; });
const small = (s: string, extra: Partial<Extract<Row, { kind: "small" }>> = {}): Row => ({ kind: "small", words: W_(s), ...extra });
const hero = (s: string, sweep = true): Row => ({ kind: "hero", words: W_(s), sweep });
const heavy = (s: string): Row => ({ kind: "heavy", words: W_(s) });
// ---- face-aware text placement on the talking shot ----
// text hugs the space right UNDER the chin (measured from the face track + camera, over the whole
// time the text is on screen), and never goes below the Instagram/TikTok UI safe line.
const FACE_GAP = 0.025 * H;      // air between chin and the top of the text
const SAFE_BOTTOM = 0.78 * H;    // reels UI (caption, buttons) starts ~0.80
const SAFE_FLOOR = 0.5 * H;      // even with a small face, text doesn't climb above mid-frame
const chin = (from: number, to: number) => chinMax(from, to, face as any, zooms);
const firstAt = (rows: Row[]) => Math.min(...rows.flatMap((r) => r.words.map((w) => w.at)));
const Talk: React.FC<{ rows: Row[]; out: number }> = ({ rows, out }) => (
  <HeroStack rows={rows} out={out} centerY={0} topMin={Math.max(SAFE_FLOOR, chin(firstAt(rows) - 0.1, out) + FACE_GAP)} bottomMax={SAFE_BOTTOM} />
);
const Cap: React.FC<{ chunks: Word[][]; out: number }> = ({ chunks, out }) => {
  const t0 = Math.min(...chunks.flat().map((w) => w.at));
  const base = Math.max(SAFE_FLOOR, chin(t0 - 0.1, out) + FACE_GAP) + type.captionSize * 0.8; // baseline
  return <LineCaptions chunks={chunks} out={out} y={Math.min(base, SAFE_BOTTOM - 20) / H} />;
};

// zoom grammar: punch IN on hero stacks, ease OUT (wider) on breathers/lists
export const zooms: Zoom[] = [
  { from: 0.48, to: 1.85, scale: 1.34, snap: true },   // "topo"
  { from: 3.4, to: 4.1, scale: 1.3, snap: true },      // "coração"
  { from: 5.2, to: 7.2, scale: 1.4 },                  // "...felicidade." slow push
  { from: 16.3, to: 17.9, scale: 1.08 },               // breather (zoom out)
  { from: 18.0, to: 19.8, scale: 1.36, snap: true },   // "feliz"
  { from: 20.7, to: 23.0, scale: 1.1 },                // "Porque você está tentando..." wide
  { from: 29.0, to: 30.2, scale: 1.3, snap: true },    // "você só encontra"
  { from: 33.0, to: 34.6, scale: 1.4 },                // "Senhor Jesus" push
  { from: 37.78, to: 39.4, scale: 1.08 },              // breather
  { from: 39.5, to: 42.4, scale: 1.34, snap: true },   // "alegria"
  { from: 43.2, to: 46.1, scale: 1.12 },               // CTA wide
];

export const Subida: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    {/* speaker (carries the audio) */}
    <Speaker src="subida/speaker.mp4" face={face as any} zooms={zooms} splits={[{ from: 11.78, to: 15.95 }]} />

    {/* ---------- motion / B-roll layers (opaque scenes cover the speaker) ---------- */}
    <DarkHudScene from={7.2} to={11.75} />
    <NoteCardScene from={7.2} to={11.75} items={W_("Relacionamento@7.46 Amizade@8.6 Trabalho@9.84 Estudo@10.58")} finale={{ text: "Seja o que for", at: 11.1 }} />
    <BRoll clips={[
      { src: "subida/broll/b1.mp4", from: 11.78, to: 14.1, treatment: "split" },
      { src: "subida/broll/b2.mp4", from: 14.1, to: 15.95, treatment: "split", focus: { x: 0.6, y: 0.5 } },
    ]} />
    <WhiteGridScene from={19.8} to={20.72} arcs />
    <DarkHudScene from={23.1} to={26.65} />
    <BRoll clips={[{ src: "subida/broll/b3.mp4", from: 23.1, to: 26.65, treatment: "window", focus: { x: 0.34, y: 0.5 } }]} />
    <WhiteGridScene from={26.65} to={29.0} />
    <DarkHudScene from={30.2} to={33.0} />
    <BRoll clips={[{ src: "subida/broll/b4.mp4", from: 30.2, to: 33.0, treatment: "window", focus: { x: 0.5, y: 0.45 } }]} />
    <WhiteGridScene from={34.65} to={37.75} arcs />

    {/* ---------- S1 hook ---------- */}
    <Talk out={1.88} rows={[small("Se@0.0 você@0.26 já@0.36"), small("não@0.64 subiu@0.84 o@1.26"), hero("topo,@1.4")]} />
    <Cap out={2.92} chunks={[W_("se@1.9 esforçou,@2.14")]} />
    <Talk out={4.18} rows={[small("colocou@2.96 todo@3.14 o@3.32 seu@3.4"), hero("coração,@3.54")]} />
    <Talk out={7.2} rows={[small("se@4.2 empenhou@4.36 em@4.76 algo@4.92"), small("que@5.2 não@5.62 te@5.8 trouxe@6.02"), hero("felicidade.@6.22")]} />

    {/* ---------- S5 talking punch -> animated climb ---------- */}
    <PillCaptions out={15.95} y={SPLIT_SEAM} chunks={[
      { text: "que você esteja agora", at: 11.78 }, { text: "dando o seu melhor", at: 13.1 },
      { text: "para alcançar", at: 14.28 }, { text: "esse objetivo,", at: 15.02 },
    ]} />

    {/* ---------- S6 ---------- */}
    <Cap out={17.98} chunks={[W_("talvez@16.3 você@16.52 veja@16.9"), W_("aí@17.1 agora@17.38 que@17.58 você@17.8")]} />
    <Talk out={19.8} rows={[small("ainda@18.04 não@18.28 se@18.44 sentiu@18.64"), hero("feliz@18.9"), small("com@19.26 isso.@19.44")]} />

    {/* ---------- S7 white: heavy question ---------- */}
    <HeroStack out={20.72} theme="light" rows={[small("Mas@19.88"), heavy("POR@20.1 QUÊ?@20.36")]} />

    {/* ---------- S8 ---------- */}
    <Cap out={23.08} chunks={[W_("Porque@20.76 você@21.04 está@21.38"), W_("tentando@21.54 alcançar@22.14 algo@22.76")]} />
    <HeroStack out={25.2} rows={[small("que@23.1 não@23.36 vai@23.58 estar@23.78 no@23.94"), hero("topo@24.26"), small("dessas@24.56 subidas@24.84")]} />
    <HeroStack out={26.65} rows={[small("que@25.26 você@25.48 tem@25.76"), hero("subido.@25.9")]} />

    {/* ---------- S9 white grid: scramble ---------- */}
    <HeroStack out={29.0} theme="light" rows={[small("A@26.76 verdadeira@27.12"), hero("alegria@27.66"), small("e@28.1 felicidade@28.16", { scramble: true })]} />

    {/* ---------- S10 ---------- */}
    <Cap out={30.18} chunks={[W_("você@29.0 só@29.52 encontra@29.74")]} />
    <HeroStack out={33.0} rows={[small("quando@30.22 você@30.62 coloca@31.06"), small("todo@31.32 o@31.82 seu@31.94"), hero("coração@32.08")]} />
    <Talk out={34.62} rows={[small("para@32.62 encontrar@33.2 o@33.62"), hero("Senhor@33.78 Jesus.@33.98")]} />
    <Flash at={34.65} />

    {/* ---------- S11 white arcs: the theme ---------- */}
    <HeroStack out={37.75} theme="light" rows={[small("nesse@34.9 encontro@35.06 jovem@35.5 com@35.82 o@36.06 tema@36.18"), heavy("A@36.42 SUBIDA@36.84")]} />

    {/* ---------- S12 close + CTA ---------- */}
    <Cap out={39.48} chunks={[W_("você@37.78 vai@37.84 estar@38.0 entendendo@38.2"), W_("mais@38.66 como@39.12")]} />
    <Talk out={42.45} rows={[small("encontrar@39.52 essa@40.0 verdadeira@40.24"), hero("alegria@40.82"), small("que@41.2 só@41.62 o@41.88 Senhor@41.98 Jesus@42.12")]} />
    <Cap out={46.1} chunks={[W_("pode@42.54 te@42.78 proporcionar.@43.1")]} />
    <CTAButton from={43.3} to={46.1} text="Encontro Jovem · A Subida" y={0.76} />
    <FadeToBlack from={45.2} to={46.1} />
  </AbsoluteFill>
);
