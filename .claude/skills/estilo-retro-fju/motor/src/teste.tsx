// vê só uma história: TOT quadros da cena de teste
import React from 'react';import {Cena3D} from './motor';import * as S from './society';import {Sequence} from 'remotion';import {Acabamento} from './lib';
export const TOT=S.dSociety+S.dProximo,INI=[['society',0,S.dSociety],['proximo',S.dSociety,TOT]];
export const Teste:React.FC=()=><><Sequence durationInFrames={S.dSociety}><Cena3D h={S.society} entra={false}/></Sequence><Sequence from={S.dSociety}><Cena3D h={S.proximo} entra={false}/></Sequence><Acabamento/></>;
