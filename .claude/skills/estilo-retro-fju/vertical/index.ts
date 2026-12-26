import React from 'react';import {registerRoot,Composition} from 'remotion';import {Vertical,DUR} from './vert';
registerRoot(()=>React.createElement(Composition,{id:'Previa',component:Vertical as any,durationInFrames:DUR,fps:30,width:1080,height:1920,defaultProps:{cenas:[],mix:{}}}));
