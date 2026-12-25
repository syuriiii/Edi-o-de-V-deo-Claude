import React from "react";
import { Composition } from "remotion";
import { FontGate } from "./FontGate";
import { Edit } from "./Edit";
import { FPS, DUR } from "./plan";
const G: React.FC = () => <FontGate><Edit /></FontGate>;
export const Root: React.FC = () => (
  <Composition id="Edit" component={G} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DUR * FPS)} />
);
