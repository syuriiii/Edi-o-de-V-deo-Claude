import React from "react";
import { AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BigNumber, MissionCard, TimelineCard } from "./Scenes2";

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
import { TL } from "./timeline"; // gerado por build_timeline.py (tudo encaixado nos cortes)
export const BASE_END = TL.BASE_END;
export const EDIT_FRAMES = BASE_END + 80; // + final TAC (2,68 s)

const M1 = TL.M1;   // "minha trajetória ... se iniciou aos 18 anos"
const M2 = TL.M2;   // "decidi novamente mudar ... corretor"
const M3 = TL.M3;   // "ajudar essas pessoas ... perfil da família"
const BR = [
  { src: "b1.mp4", from: TL.B1.from, to: TL.B1.from + TL.B1.dur, fx: 0.44, fy: 0.5 },   // cabeamento
  { src: "b2.mp4", from: TL.B2.from, to: TL.B2.from + TL.B2.dur, fx: 0.41, fy: 0.4 },   // transporte escolar
  { src: "b3.mp4", from: TL.B3.from, to: TL.B3.from + TL.B3.dur, fx: 0.48, fy: 0.45 }, // crianças, pais, escolas
  { src: "b4.mp4", from: TL.B4.from, to: TL.B4.from + TL.B4.dur, fx: 0.51, fy: 0.4 },  // indecisão
];

const BRoll: React.FC<{ src: string; dur: number; fx: number; fy: number }> = ({ src, dur, fx, fy }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 10, dur], [1.14, 1.06, 1.0], { ...cl, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <OffthreadVideo src={staticFile(`broll/${src}`)} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${fx * 100}% ${fy * 100}%`, transform: `scale(${s})`, transformOrigin: `${fx * 100}% ${fy * 100}%` }} />
    </AbsoluteFill>
  );
};

const Sfx: React.FC<{ at: number; src: string; vol: number; len?: number }> = ({ at, src, vol, len = 60 }) => (
  <Sequence from={at} durationInFrames={len}><Audio src={staticFile(`sfx/${src}`)} volume={vol} /></Sequence>
);
const MotionSfx: React.FC<{ m: { from: number; dur: number }; pops: number[]; ding?: number; click?: number }> = ({ m, pops, ding, click }) => (
  <>
    <Sfx at={m.from - 5} src="whoosh_spark.mp3" vol={0.55} />
    {pops.map((p, i) => <Sfx key={i} at={m.from + p - 3} src="pop.mp3" vol={0.42} len={30} />)}
    {ding !== undefined && <Sfx at={m.from + ding} src="ding.mp3" vol={0.28} len={45} />}
    {click !== undefined && <Sfx at={m.from + click - 1} src="click.mp3" vol={0.6} len={25} />}
    <Sfx at={m.from + m.dur - 9} src="swoosh_quick.mp3" vol={0.32} len={30} />
  </>
);

export const Edit: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    {/* fala decupada (cor original preservada: HLG→SDR) */}
    <Sequence durationInFrames={BASE_END}><OffthreadVideo src={staticFile("base.mp4")} /></Sequence>

    {BR.map((b, i) => (
      <Sequence key={i} from={b.from} durationInFrames={b.to - b.from}><BRoll src={b.src} dur={b.to - b.from} fx={b.fx} fy={b.fy} /></Sequence>
    ))}

    <Sequence from={M1.from} durationInFrames={M1.dur}>
      <BigNumber dur={M1.dur} kicker="MINHA TRAJETÓRIA" lead="COMEÇOU AOS" value={18} box="ANOS" numAt={M1.numAt - 2} boxAt={M1.boxAt - 2} />
    </Sequence>
    <Sequence from={M2.from} durationInFrames={M2.dur}>
      <TimelineCard dur={M2.dur} badgeAt={M2.badge - 2} nodes={[
        { year: "2001", label: "Cabeamento", at: 14 },
        { year: "2010", label: "Transporte escolar", at: 30 },
        { year: "2025", label: "Planos de saúde", at: M2.n3 - 2 },
      ]} />
    </Sequence>
    <Sequence from={M3.from} durationInFrames={M3.dur}>
      <MissionCard dur={M3.dur} kicker="POR QUE EU CHEGUEI AQUI" title="AJUDAR A DECIDIR" rows={[
        { label: "Sair da indecisão", at: M3.r1 - 2 },
        { label: "Tomar a decisão certa", at: M3.r2 - 2 },
        { label: "Melhor plano para a família", at: M3.r3 - 2 },
      ]} />
    </Sequence>

    {/* final TAC (do vídeo de referência) */}
    <Sequence from={BASE_END - 1} durationInFrames={81}>
      <OffthreadVideo src={staticFile("outro.mp4")} muted />
      <Audio src={staticFile("ref_audio.m4a")} startFrom={1228} volume={(f) => interpolate(f, [0, 3, 75, 81], [0, 1, 1, 0], cl)} />
    </Sequence>

    {/* música corporativa inspiradora ~-21 dB sob a voz */}
    <Audio src={staticFile("sfx/music_deeproots.mp3")}
      volume={(f) => interpolate(f, [0, 20, BASE_END - 30, EDIT_FRAMES], [0, 0.085, 0.085, 0], cl)} />

    {/* SFX: todo motion tem som na entrada; B-roll entra com swoosh suave */}
    <MotionSfx m={M1} pops={[]} ding={M1.boxAt - 4} click={M1.boxAt - 2} />
    <MotionSfx m={M2} pops={[14, 30, M2.n3 - 2]} click={M2.badge - 2} />
    <MotionSfx m={M3} pops={[M3.r1 - 2, M3.r2 - 2, M3.r3 - 2]} ding={M3.r3} />
    {BR.map((b, i) => <Sfx key={i} at={b.from - 2} src="swoosh_quick.mp3" vol={0.22} len={30} />)}
    <Sfx at={BASE_END - 6} src="whoosh_ui.mp3" vol={0.4} />
  </AbsoluteFill>
);
