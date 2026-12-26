import React from 'react';import {registerRoot,Composition} from 'remotion';import {Vertical,DUR} from './vert';import {Horizontal} from './horiz';
const p={durationInFrames:DUR,fps:30,defaultProps:{cenas:[],mix:{}}};
registerRoot(()=>React.createElement(React.Fragment,null,React.createElement(Composition,{id:'Previa',component:Vertical as any,width:1080,height:1920,...p}),React.createElement(Composition,{id:'Horizontal',component:Horizontal as any,width:1920,height:1080,...p})));
