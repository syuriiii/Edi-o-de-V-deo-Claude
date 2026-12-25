import React from 'react';import {AbsoluteFill,Sequence} from 'remotion';import {Cena3D,Hist} from './motor';import {Acabamento} from './lib';import * as H from './historias';
const L:[string,Hist,number][]=[['quarto',H.quarto,H.dQuarto],['tunel',H.tunel,H.dTunel],['luau',H.luau,H.dLuau],['olimp',H.olimp,H.dOlimp],['dance',H.dance,H.dDance],...((H as any).PARTE2??[])];
export const TOT=L.reduce((a,x)=>a+x[2],0);let q=0;export const INI=L.map(([n,,d])=>{const a=q;q+=d;return[n,a,a+d]});
export const Teste:React.FC=()=><AbsoluteFill>{L.map(([n,h,d],i)=><Sequence key={n} from={INI[i][1] as number} durationInFrames={d}><Cena3D h={h}/></Sequence>)}<Acabamento/></AbsoluteFill>;
