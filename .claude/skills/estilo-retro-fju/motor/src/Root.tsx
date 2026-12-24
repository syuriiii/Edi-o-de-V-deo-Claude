import React from 'react';import {Composition} from 'remotion';import {Filme,TOTALF,CENAS,VOZ,MUS} from './filme';
if(typeof window!=='undefined')(window as any).__cenas=CENAS.map(c=>[c.id,c.ini,c.fim]);
export const Root=()=>{return <Composition id="Previa" component={Filme} width={1920} height={1080} fps={30} durationInFrames={TOTALF} defaultProps={{}} calculateMetadata={()=>({props:{cenas:CENAS.map(c=>[c.id,c.ini,c.fim]),mix:{T:TOTALF,voz:VOZ,mus:MUS,cenas:CENAS.map(c=>({ini:c.ini,fim:c.fim,som:c.som,sai:c.sai?c.sai[0]:null}))}} as any})}/>};
