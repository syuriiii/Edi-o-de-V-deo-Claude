import React from 'react';
import {Composition,registerRoot,continueRender,delayRender,staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {Filme} from './filme';
const h=delayRender('fontes');Promise.all([loadFont({family:'Mont',url:staticFile('kit/Montserrat.ttf'),weight:'100 900'}),loadFont({family:'Anton',url:staticFile('kit/Anton.ttf')}),loadFont({family:'Bric',url:staticFile('kit/Bricolage-500.ttf')}),loadFont({family:'Bric7',url:staticFile('kit/Bricolage-700.ttf')}),loadFont({family:'Cinzel',url:staticFile('kit/Cinzel.ttf'),weight:'400 900'}),loadFont({family:'Corm2',url:staticFile('kit/CormorantGaramond.ttf'),weight:'300 700'}),loadFont({family:'Corm',url:staticFile('kit/CormorantItalic.ttf'),weight:'300 700'})]).then(()=>continueRender(h));
registerRoot(()=><Composition id="Filme" component={Filme} width={1920} height={1080} fps={30} durationInFrames={2742}/>);
