import React from 'react';
import {Composition} from 'remotion';
import {Card, CardSpec} from './Card';
import spec from '../spec_base.json';
export const RemotionRoot: React.FC = () => (
  <>
    {(spec as CardSpec[]).map((s) => (
      <Composition key={s.id} id={`card-${s.id}`} component={Card} durationInFrames={s.dur} fps={60}
        width={1080} height={1920} defaultProps={{spec: s}} />
    ))}
  </>
);
