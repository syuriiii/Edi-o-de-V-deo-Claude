import React from "react";
import { AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { AnalyzeCard, BRollWindow, CTACard } from "./Scenes3";

// TEMPLATE TAC (exemplo real: vídeo de Natal aprovado). Troque BASE_END, janelas (scripts/mapear_palavras.py --janela),
// textos dos cards e a trilha. Regras de encaixe: MANUAL §6. Outros modelos de card: Scenes.tsx / Scenes2.tsx / Scenes3.tsx.
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const BASE_END = 840;              // base decupada 27,99 s
export const EDIT_FRAMES = BASE_END + 80; // + assinatura TAC
const B1 = { from: 90, to: 254 };          // entra no corte 3,01; sai DENTRO da take (8,48, antes de "é"), longe de corte
const B2 = { from: 332, to: 434 };         // entra no corte 11,05; sai dentro da take (14,46, antes de "respeitando")
const M1 = { from: 506, dur: 233 };        // entra no corte 16,88; sai dentro da take (24,64, antes de "as")
const M2 = { from: 781, dur: 59 };         // cortes 26,02–27,99 "Fale com a TAC no link da bio."
const R = [38, 73, 114, 142, 163];         // palavra falada − 2 frames

const BRoll: React.FC<{ src: string; dur: number; fx: number; fy: number }> = ({ src, dur, fx, fy }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 10, dur], [1.14, 1.06, 1.0], { ...cl, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <OffthreadVideo src={staticFile(`broll/${src}`)} muted style={{ width: "100%", height: "100%", objectFit: "cover",
        objectPosition: `${fx * 100}% ${fy * 100}%`, transform: `scale(${s})`, transformOrigin: `${fx * 100}% ${fy * 100}%` }} />
    </AbsoluteFill>
  );
};
const Sfx: React.FC<{ at: number; src: string; vol: number; len?: number }> = ({ at, src, vol, len = 60 }) => (
  <Sequence from={at} durationInFrames={len}><Audio src={staticFile(`sfx/${src}`)} volume={vol} /></Sequence>
);

export const Edit: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence durationInFrames={BASE_END}><OffthreadVideo src={staticFile("base.mp4")} /></Sequence>

    <Sequence from={B1.from} durationInFrames={B1.to - B1.from}><BRoll src="b1.mp4" dur={B1.to - B1.from} fx={0.72} fy={0.3} /></Sequence>
    <Sequence from={B2.from} durationInFrames={B2.to - B2.from}><BRollWindow src="b2.mp4" dur={B2.to - B2.from} /></Sequence>

    <Sequence from={M1.from} durationInFrames={M1.dur}>
      <AnalyzeCard dur={M1.dur} kicker="ANTES DE ESCOLHER" title="O QUE ANALISAR" rows={[
        { label: "Faixa etária", at: R[0] }, { label: "Rede credenciada", at: R[1] }, { label: "Cobertura", at: R[2] },
        { label: "Carência", at: R[3] }, { label: "Condições de cada proposta", at: R[4] },
      ]} />
    </Sequence>
    <Sequence from={M2.from} durationInFrames={M2.dur}><CTACard linkAt={28} /></Sequence>

    <Sequence from={BASE_END - 1} durationInFrames={81}>
      <OffthreadVideo src={staticFile("outro.mp4")} muted />
      <Audio src={staticFile("sfx/assinatura_tac.mp3")} volume={(f) => interpolate(f, [0, 3, 75, 81], [0, 1, 1, 0], cl)} />
    </Sequence>

    {/* Natal = tema específico → trilha festiva/afetiva, ~-21 dB sob a voz */}
    <Audio src={staticFile("sfx/music_holidays.mp3")} volume={(f) => interpolate(f, [0, 15, BASE_END - 20, EDIT_FRAMES], [0, 0.12, 0.12, 0], cl)} />

    {/* SFX — todo motion e B-roll com som na entrada */}
    <Sfx at={B1.from - 2} src="swoosh_quick.mp3" vol={0.25} len={30} />
    <Sfx at={B2.from - 9} src="whoosh_ui.mp3" vol={0.45} />
    <Sfx at={B2.from + 6} src="pop.mp3" vol={0.3} len={25} />
    <Sfx at={M1.from - 5} src="whoosh_spark.mp3" vol={0.55} />
    {R.map((r, i) => <Sfx key={i} at={M1.from + r - 3} src="pop.mp3" vol={0.42} len={25} />)}
    <Sfx at={M1.from + M1.dur - 9} src="swoosh_quick.mp3" vol={0.32} len={30} />
    <Sfx at={M2.from - 5} src="whoosh_spark.mp3" vol={0.55} />
    <Sfx at={M2.from + 27} src="click.mp3" vol={0.6} len={25} />
    <Sfx at={M2.from + 29} src="ding.mp3" vol={0.25} len={40} />
    <Sfx at={BASE_END - 9} src="whoosh_ui.mp3" vol={0.4} />
  </AbsoluteFill>
);
