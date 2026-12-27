import React from "react";
import { Composition } from "remotion";
import { FontGate } from "./FontGate";
import { Calibrate } from "./Calibrate";
import { Example, EXAMPLE_FRAMES } from "./Example";
import { W, H, FPS } from "./tokens";
import { Papel, papelFonts, Roteiro } from "./papel/Papel";
import { Rabisco, rabiscoFonts, Roteiro as RoteiroRabisco } from "./rabisco/Rabisco";
import exemploRabisco from "../roteiros/exemplo-rabisco.json";
import exemplo from "../roteiros/exemplo.json";

const Gated = (C: React.FC<any>) => (p: any) => <FontGate><C {...p} /></FontGate>;
export const Root: React.FC = () => (
  <>
    <Composition id="Calibrate" component={Gated(Calibrate)} width={W} height={H} fps={FPS} durationInFrames={30} defaultProps={{ name: "individual", debug: false }} />
    <Composition id="Example" component={Gated(Example)} width={W} height={H} fps={FPS} durationInFrames={EXAMPLE_FRAMES} />
    {/* estilo papel-reticula: remotion render Papel out.mp4 --props=roteiro.json  ({"roteiro": {...}}) */}
    <Composition id="Papel" component={Papel} width={W} height={H} fps={FPS} durationInFrames={90} defaultProps={exemplo as unknown as { roteiro: Roteiro }}
      calculateMetadata={async ({ props }) => { await papelFonts; return { durationInFrames: Math.round(props.roteiro.dur * FPS) }; }} />
    {/* estilo rabisco-papel: remotion render Rabisco out.mp4 --props=roteiro.json  ({"roteiro": {...}}) */}
    <Composition id="Rabisco" component={Rabisco} width={W} height={H} fps={FPS} durationInFrames={90} defaultProps={exemploRabisco as unknown as { roteiro: RoteiroRabisco }}
      calculateMetadata={async ({ props }) => { await rabiscoFonts; const fps = props.roteiro.fps ?? FPS; return { fps, durationInFrames: Math.round(props.roteiro.dur * fps) }; }} />
  </>
);
