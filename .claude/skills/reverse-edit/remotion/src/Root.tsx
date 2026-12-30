import React from "react";
import { Composition } from "remotion";
import { FontGate } from "./FontGate";
import { Calibrate } from "./Calibrate";
import { Example, EXAMPLE_FRAMES } from "./Example";
import { W, H, FPS } from "./tokens";
import { Papel, papelFonts, Roteiro } from "./papel/Papel";
import { Arquivo, arquivoFonts, Roteiro as RoteiroArquivo } from "./arquivo/Arquivo";
import arquivoExemplo from "../roteiros/arquivo-exemplo.json";
import { Espaco, espacoFonts, RoteiroEspaco } from "./espaco/Espaco";
import { Depoimento, depoimentoFonts, RoteiroDepoimento } from "./depoimento/Depoimento";
import depoimentoExemplo from "../roteiros/depoimento-exemplo.json";
import espacoDemo from "../roteiros/espaco_demo.json";
import { Impacto, impactoFonts, DIM, RoteiroImpacto } from "./impacto/Impacto";
import impactoDemo from "../roteiros/impacto-demo.json";
import { Cinetica, cineticaFonts, RoteiroCinetica } from "./cinetica/Cinetica";
import cineticaDemo from "../roteiros/cinetica-exemplo.json";
import { Piada, piadaFonts, RoteiroPiada } from "./piada/Piada";
import piadaExemplo from "../roteiros/piada-exemplo.json";
import { Letreiro, letreiroFonts, DIM_LETREIRO, RoteiroLetreiro } from "./letreiro/Letreiro";
import letreiroDemo from "../roteiros/letreiro-exemplo.json";
import { Ideia, ideiaFonts, RoteiroIdeia } from "./ideia/Ideia";
import ideiaDemo from "../roteiros/ideia-exemplo.json";
import exemplo from "../roteiros/exemplo.json";

const Gated = (C: React.FC<any>) => (p: any) => <FontGate><C {...p} /></FontGate>;
export const Root: React.FC = () => (
  <>
    <Composition id="Calibrate" component={Gated(Calibrate)} width={W} height={H} fps={FPS} durationInFrames={30} defaultProps={{ name: "individual", debug: false }} />
    <Composition id="Example" component={Gated(Example)} width={W} height={H} fps={FPS} durationInFrames={EXAMPLE_FRAMES} />
    {/* estilo papel-reticula: remotion render Papel out.mp4 --props=roteiro.json  ({"roteiro": {...}}) */}
    <Composition id="Papel" component={Papel} width={W} height={H} fps={FPS} durationInFrames={90} defaultProps={exemplo as unknown as { roteiro: Roteiro }}
      calculateMetadata={async ({ props }) => { await papelFonts; return { durationInFrames: Math.round(props.roteiro.dur * FPS) }; }} />
    {/* estilo arquivo-ensaio (16:9 ou 9:16, pelo campo "formato" do roteiro) */}
    <Composition id="Arquivo" component={Arquivo} width={1920} height={1080} fps={25} durationInFrames={90} defaultProps={arquivoExemplo as unknown as { roteiro: RoteiroArquivo }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await arquivoFonts; const v = r.formato === "9:16", fps = r.fps ?? 25; return { fps, width: v ? 1080 : 1920, height: v ? 1920 : 1080, durationInFrames: Math.round(r.dur * fps) }; }} />
    {/* estilo palavra-no-espaco: remotion render Espaco out.mp4 --props=roteiro.json */}
    <Composition id="Espaco" component={Espaco} width={W} height={H} fps={FPS} durationInFrames={90} defaultProps={espacoDemo as unknown as { roteiro: RoteiroEspaco }}
      calculateMetadata={async ({ props }) => { await espacoFonts; return { durationInFrames: Math.round(props.roteiro.dur * FPS) }; }} />
    {/* estilo depoimento-cinema (16:9 ou 9:16): remotion render Depoimento out.mp4 --props=roteiro.json */}
    <Composition id="Depoimento" component={Depoimento} width={1920} height={1080} fps={30} durationInFrames={90} defaultProps={depoimentoExemplo as unknown as { roteiro: RoteiroDepoimento }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await depoimentoFonts; const v = r.formato === "9:16", fps = r.fps ?? 30; return { fps, width: v ? 1080 : 1920, height: v ? 1920 : 1080, durationInFrames: Math.round(r.dur * fps) }; }} />
    {/* estilo impacto-pb: remotion render Impacto out.mp4 --props=roteiro.json (formato 4:3, 9:16, 16:9 ou 1:1) */}
    <Composition id="Impacto" component={Impacto} width={1080} height={1920} fps={30} durationInFrames={90} defaultProps={impactoDemo as unknown as { roteiro: RoteiroImpacto }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await impactoFonts; const [width, height] = DIM[r.formato ?? "9:16"]; return { width, height, durationInFrames: Math.round(r.dur * 30) }; }} />
    {/* estilo tipografia-cinetica (16:9 ou 9:16, pelo campo "formato" do roteiro) */}
    <Composition id="Cinetica" component={Cinetica} width={W} height={H} fps={FPS} durationInFrames={90} defaultProps={cineticaDemo as unknown as { roteiro: RoteiroCinetica }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await cineticaFonts; const h = r.formato === "16:9", fps = r.fps ?? 30; return { fps, width: h ? 1920 : 1080, height: h ? 1080 : 1920, durationInFrames: Math.round(r.dur * fps) }; }} />
    {/* estilo piada-visual (16:9 ou 9:16): remotion render Piada out.mp4 --props=roteiro.json */}
    <Composition id="Piada" component={Piada} width={1920} height={1080} fps={30} durationInFrames={90} defaultProps={piadaExemplo as unknown as { roteiro: RoteiroPiada }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await piadaFonts; const v = r.formato === "9:16"; return { width: v ? 1080 : 1920, height: v ? 1920 : 1080, durationInFrames: Math.round(r.dur * 30) }; }} />
    {/* estilo letreiro-seriado: remotion render Letreiro out.mp4 --props=roteiro.json (16:9, 9:16, 1:1 ou 4:5) */}
    <Composition id="Letreiro" component={Letreiro} width={1920} height={1080} fps={24} durationInFrames={72} defaultProps={letreiroDemo as unknown as { roteiro: RoteiroLetreiro }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await letreiroFonts; const [width, height] = DIM_LETREIRO[r.formato ?? "16:9"], fps = r.fps ?? 24; return { fps, width, height, durationInFrames: Math.round(r.dur * fps) }; }} />
    {/* estilo ideia-literal: remotion render Ideia out.mp4 --props=roteiro.json (24 fps, 9:16) */}
    <Composition id="Ideia" component={Ideia} width={1080} height={1920} fps={24} durationInFrames={90} defaultProps={ideiaDemo as unknown as { roteiro: RoteiroIdeia }}
      calculateMetadata={async ({ props: { roteiro: r } }) => { await ideiaFonts; const fps = r.fps ?? 24; return { fps, durationInFrames: Math.round(r.dur * fps) }; }} />
  </>
);
