import React from "react";
import { Composition } from "remotion";
import { FontGate } from "./FontGate";
import { Edit, EDIT_FRAMES } from "./Edit";
import { W, H, FPS } from "./tokens";
const Gated = (Comp: React.FC<any>) => (p: any) => <FontGate><Comp {...p} /></FontGate>;
export const Root: React.FC = () => (
  <Composition id="Edit" component={Gated(Edit)} width={W} height={H} fps={FPS} durationInFrames={EDIT_FRAMES} />
);
