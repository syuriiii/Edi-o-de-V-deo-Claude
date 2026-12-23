import React from 'react';
import {Composition} from 'remotion';
import {Galeria, GaleriaProps} from './Galeria';

const padrao: GaleriaProps = {
  modo: 'frase', tom: 'trevas', fundo: 'proj/galeria_escura1.png', cima: 'eu preferia', baixo: 'não ter nascido',
  vizinhas: [], dur: 4.2, fps: 30, largura: 1920, altura: 1080, semente: 1,
};

export const Root: React.FC = () => (
  <Composition
    id="Galeria"
    component={Galeria}
    durationInFrames={Math.round(padrao.dur * padrao.fps)}
    fps={padrao.fps}
    width={padrao.largura}
    height={padrao.altura}
    defaultProps={padrao}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.round(props.dur * props.fps),
      fps: props.fps, width: props.largura, height: props.altura,
    })}
  />
);
