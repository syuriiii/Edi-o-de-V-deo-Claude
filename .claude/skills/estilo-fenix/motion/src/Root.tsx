import React from "react";
import { Composition } from "remotion";
import * as S from "./scenes";
import * as PE from "./people";

const LIST: [string, React.FC<any>][] = [
  ["NoBarriers", S.NoBarriers], ["CopyPaste", S.CopyPaste], ["DoubleSalary", S.DoubleSalary], ["Checklist", S.Checklist],
  ["FlatZero", S.FlatZero], ["CustomVsGeneric", S.CustomVsGeneric], ["DoctorRx", S.DoctorRx], ["CoinsVsOne", S.CoinsVsOne],
  ["CommissionSplit", S.CommissionSplit], ["GoldRush", S.GoldRush], ["Markets", S.Markets], ["Teacher", S.Teacher],
  ["ScaleChart", S.ScaleChart], ["Partnership", S.Partnership], ["HouseBroker", S.HouseBroker], ["Niches", S.Niches], ["Months12", S.Months12],
];

export const Root: React.FC = () => (
  <>
    {LIST.map(([id, comp]) => (
      <Composition key={id} id={id} component={comp} width={1080} height={960} fps={30} durationInFrames={90}
        defaultProps={{ cues: [] as number[], dur: 3 }}
        calculateMetadata={({ props }: any) => ({ durationInFrames: Math.max(30, Math.round((props.dur || 3) * 30)) })} />
    ))}
    {[["Student", PE.Student], ["ProfileHero", PE.ProfileHero]].map(([id, comp]: any) => (
      <Composition key={id} id={id} component={comp} width={1080} height={1920} fps={30} durationInFrames={90}
        defaultProps={{ cues: [] as number[], dur: 3 } as any}
        calculateMetadata={({ props }: any) => ({ durationInFrames: Math.max(30, Math.round((props.dur || 3) * 30)) })} />
    ))}
  </>
);
