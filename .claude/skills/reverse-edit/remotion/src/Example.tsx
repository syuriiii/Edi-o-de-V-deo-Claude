import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { HeroStack, Row, Word } from "./components/HeroStack";
import { LineCaptions, PillCaptions } from "./components/Captions";
import { DarkHudScene, WhiteGridScene, Flash, PhotoCardScene, NoteCardScene, PhotoFrameScene, CTAButton, FadeToBlack } from "./components/Scenes";
import { FPS } from "./tokens";
import { BRoll, SPLIT_SEAM } from "./components/BRoll";

// ==================================================================
// EXAMPLE — reference edit rebuilt on BLACK (audio only + all motion)
// Times (s) come from whisper word timestamps (public/words.json).
// Talking-head shots -> black. Motion-graphic shots -> rebuilt.
// ==================================================================
export const EXAMPLE_FRAMES = Math.ceil(41.2 * FPS);

// helper: "Se@0 a@0.22 sua@0.40" -> Word[]
const W_ = (s: string): Word[] => s.trim().split(/\s+/).map((t) => { const [w, at] = t.split("@"); return { w, at: parseFloat(at) }; });
const small = (s: string, extra: Partial<Extract<Row, { kind: "small" }>> = {}): Row => ({ kind: "small", words: W_(s), ...extra });
const hero = (s: string, sweep = true): Row => ({ kind: "hero", words: W_(s), sweep });
const heavy = (s: string): Row => ({ kind: "heavy", words: W_(s) });

export const Example: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Audio src={staticFile("audio.m4a")} />

    {/* ---------- motion-graphic backgrounds (below text) ---------- */}
    <DarkHudScene from={3.03} to={5.45} />
    <PhotoCardScene from={3.03} to={5.45} ringAt={3.74} banAt={4.38} />
    <DarkHudScene from={16.2} to={21.05} />
    <NoteCardScene from={16.2} to={21.05}
      items={W_("Roupa@16.4 Cabelo@17.1 Maquiagem@17.6 Cenário@19.0")} finale={{ text: "Aqui no estúdio!", at: 20.42 }} />
    <WhiteGridScene from={23.83} to={26.07} />
    <DarkHudScene from={26.07} to={29.55} />
    {/* B-roll chosen by semantic search (broll/plan.json -> broll_search.py -> visual pick -> broll_fetch.py + grade LUT) */}
    <BRoll clips={[
      { src: "broll/b1.mp4", from: 9.53, to: 13.1, treatment: "split", focus: { x: 0.455, y: 0.594 } },   // "eu entendo o seu momento de carreira" -> conversa à mesa
      { src: "broll/b2.mp4", from: 13.1, to: 16.2, treatment: "split", focus: { x: 0.533, y: 0.567 } },   // "público e posicionamento, oriento" -> orientando no moodboard
      { src: "broll/b3.mp4", from: 26.07, to: 27.44, treatment: "window", focus: { x: 0.183, y: 0.4 } }, // "um retrato estratégico" -> fotógrafo + sombrinha
      { src: "broll/b4.mp4", from: 27.44, to: 29.55, treatment: "window", focus: { x: 0.572, y: 0.3 } }, // "te coloca no nível..." -> profissional confiante posando
    ]} />
    <WhiteGridScene from={32.0} to={34.23} arcs />

    {/* ---------- S1 talking: hook ---------- */}
    <HeroStack out={1.27} rows={[small("Se@0.0 a@0.22 sua@0.40"), hero("foto@0.48"), small("profissional@0.80")]} />
    <HeroStack out={3.03} rows={[small("não@1.30"), hero("transmite@1.64"), small("quem@2.14 você@2.34 é@2.74")]} />

    {/* ---------- S2 motion: post card ---------- */}
    <HeroStack out={5.45} centerY={0.345} rows={[small("Ela@3.16 está@3.38 trabalhando@3.74"), hero("contra@4.38 você!@4.68")]} />

    {/* ---------- S3 talking ---------- */}
    <LineCaptions out={7.55} chunks={[W_("Antes@5.5 de@5.62 qualquer@5.92"), W_("clique,@6.26"), W_("eu@7.08 faço@7.22 uma@7.38")]} />
    <HeroStack out={9.53} rows={[small("reunião@7.64"), hero("individual@7.94"), small("com@8.48 cada@8.82 cliente!@9.12")]} />

    {/* ---------- S4 split-screen pills ---------- */}
    <PillCaptions out={16.2} y={SPLIT_SEAM} chunks={[
      { text: "Nela,", at: 9.86 }, { text: "eu entendo", at: 10.66 }, { text: "o seu momento", at: 11.24 }, { text: "de carreira,", at: 12.04 },
      { text: "público e", at: 13.12 }, { text: "posicionamento", at: 13.78 }, { text: "e oriento", at: 14.72 }, { text: "em tudo!", at: 15.4 },
    ]} />

    {/* ---------- S6 talking: double hero ---------- */}
    <HeroStack out={23.83} rows={[small("Quando@21.2 a@21.38 sua@21.52"), hero("imagem@21.66"), small("é@22.1 planejada@22.36 com@22.86"), hero("intenção@23.12")]} />

    {/* ---------- S7 white paper: scramble ---------- */}
    <HeroStack out={26.07} theme="light" rows={[small("Você@24.02 se@24.24"), hero("destaca@24.7"), small("automaticamente.@25.06", { scramble: true })]} />

    {/* ---------- S8 photo window ---------- */}
    <HeroStack out={27.42} rows={[small("Um@26.14 retrato@26.42"), hero("estratégico@26.8")]} />
    <HeroStack out={29.55} rows={[small("te@27.44 coloca@27.64"), hero("no@27.92 nível@28.12"), small("que@28.42 o@28.6 seu@28.7 trabalho@28.88"), hero("merece.@29.1")]} />
    <Flash at={29.55} />

    {/* ---------- S9 talking ---------- */}
    <HeroStack out={32.0} rows={[small("Se@29.6 você@29.9 quer@30.16"), small("uma@30.32 foto@30.54 que@30.98 te@31.16"), hero("represente@31.46")]} />

    {/* ---------- S10 white arcs: heavy word ---------- */}
    <HeroStack out={34.23} theme="light" rows={[small("e@32.04 fortaleça@32.56 a@32.95 sua@33.02 marca@33.12"), heavy("PESSOAL@33.4")]} />

    {/* ---------- S11 CTA ---------- */}
    <LineCaptions out={36.6} y={0.49} chunks={[W_("clique@34.36 no@34.46"), W_("botão@34.6 abaixo@34.86"), W_("e@35.28 envie@35.48"), W_("seus@35.64 dados.@35.8")]} />
    <CTAButton from={34.55} to={36.6} text="Clique no botão abaixo!" />

    {/* ---------- S12 talking: close ---------- */}
    <LineCaptions out={37.9} chunks={[W_("Eu@36.72 ou@37.04 alguém@37.2"), W_("da@37.36 minha@37.5 equipe@37.68")]} />
    <HeroStack out={41.2} rows={[small("vai@37.96 falar@38.12"), hero("diretamente@38.38"), small("com@38.78 você.@38.98")]} />
    <FadeToBlack from={40.0} to={41.2} />
  </AbsoluteFill>
);
