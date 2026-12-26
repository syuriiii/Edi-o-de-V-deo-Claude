import {Bemvindo,BV} from './bv';
import React from 'react';
import {Img,AbsoluteFill,Composition,OffthreadVideo,Sequence,registerRoot,staticFile,useCurrentFrame,delayRender,continueRender} from 'remotion';
import '@fontsource-variable/montserrat';import '@fontsource-variable/archivo/wdth.css';
import '@fontsource/pacifico/400.css';import '@fontsource/bangers/400.css';import '@fontsource/limelight/400.css';import '@fontsource/special-elite/400.css';import '@fontsource/playfair-display/700-italic.css';import '@fontsource/cinzel/800.css';import '@fontsource/press-start-2p/400.css';import '@fontsource/permanent-marker/400.css';import '@fontsource/cutive/400.css';
import * as K from './cenas';import * as H from './hist';import {Ide,Leg} from './ide';import {Entrada,Passagem} from './passagens';import {Destaque,E,Tiras,iv} from './kit';
import L from '../linha.json';
const LL:any=L;const h=delayRender('fontes');Promise.all(['900 100px "Archivo Variable"','300 60px "Montserrat Variable"','650 60px "Montserrat Variable"','400 60px "Pacifico"','400 60px "Bangers"','400 60px "Limelight"','400 60px "Special Elite"','italic 700 60px "Playfair Display"','800 60px "Cinzel"','400 60px "Press Start 2P"','400 60px "Permanent Marker"','400 60px "Cutive"'].map(f=>document.fonts.load(f,'AÇÃO rêtro 2026'))).then(()=>continueRender(h));
const CEN:any={...K,...H,Ide};
const SEM=new Set(['Cheia','Quadro','Recorte','Trio','Multi','Video','VideoCheio','Capa','Ide','Parede','Historia','Olhos','Meses','Passou','Segredo','Rebobina','Hoje','Verso','Pagina','Vida','Final','Titulo','Noites']); // cenas sem a moldura de filme
const cortes=LL.blocos.map((b:any)=>b.ini);
const TirasG:React.FC=()=>{const f=useCurrentFrame();let v=0;for(const b of LL.blocos)if(f>=b.ini&&f<b.fim){let at=1,an=1,de=b.ini;for(const c of b.cenas)if(f>=b.ini+c.de){an=at;at=SEM.has(c.tipo)?0:1;de=b.ini+c.de}v=an+(at-an)*iv(f,de,de+9,0,1,E.io)}
 let x=f*2.4;for(const q of LL.saltos||[])if(f>=q[0])x-=q[1]*2.4+q[2];for(const c of cortes)x+=iv(f,c-14,c+16,0,1500,E.io);return <Tiras x={x} vis={v}/>};
const Bloco:React.FC<{b:any}>=({b})=><AbsoluteFill>{b.cenas.map((c:any,i:number)=>{const X=CEN[c.tipo];return <Sequence key={i} from={c.de} durationInFrames={c.dur} premountFor={0}><Entrada tipo={i?c.ent:'corta'}><X {...c}/></Entrada></Sequence>})}{b.cenas.map((c:any,i:number)=>c.pas?<Sequence key={'q'+i} from={c.de-12} durationInFrames={26}><Passagem tipo={c.pas} cor={b.cor} fotos={b.pf} c={12}/></Sequence>:null)}{b.textos.map((t:any,i:number)=><Sequence key={'t'+i} from={t.de} durationInFrames={t.ate-t.de}><Destaque t={t} cor={b.cor}/></Sequence>)}</AbsoluteFill>;
const SEMLOGO=new Set(['Titulo','Final','Verso','Pagina','Segredo','DaPlay','Logo','Arte','Recorte','Multi','Noites']);
// marca d'agua: logo oficial da FJU
const Marca:React.FC=()=>{const f=useCurrentFrame();let v=0;for(const b of LL.blocos)if(f>=b.ini&&f<b.fim){let at=1,an=1,de=b.ini;for(const c of b.cenas)if(f>=b.ini+c.de){an=at;at=SEMLOGO.has(c.tipo)||c.hud?0:1;de=b.ini+c.de}v=an+(at-an)*iv(f,de,de+9,0,1,E.io)}return v<.01?null:<Img src={staticFile('a/fju.png')} style={{position:'absolute',right:58,top:96,width:140,opacity:.72*v,filter:'drop-shadow(0 3px 8px rgba(0,0,0,.65))'}}/>};
const Fim:React.FC=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:'#000',opacity:iv(f,LL.total-28,LL.total-4,0,1,E.lin)}}/>};
const Vinheta:React.FC=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:'#000'}}><OffthreadVideo muted src={staticFile('v/vinheta.mp4')} style={{width:1920,height:1080}}/><AbsoluteFill style={{background:'#000',opacity:iv(f,LL.vin-12,LL.vin-1,0,1,E.lin)}}/></AbsoluteFill>};
const Retro:React.FC=()=><AbsoluteFill style={{background:'#000'}}>{LL.intro>0&&<Sequence durationInFrames={LL.intro+1}><OffthreadVideo muted src={staticFile('v/intro.mp4')} style={{width:1920,height:1080}}/></Sequence>}
 {LL.blocos.map((b:any)=><Sequence key={b.id} from={b.ini} durationInFrames={b.fim-b.ini}><Bloco b={b}/></Sequence>)}<TirasG/>
 {LL.blocos.map((b:any,i:number)=><Sequence key={'p'+b.id} from={b.ini-12} durationInFrames={26}><Passagem tipo={b.passa} cor={b.cor} fotos={[...(LL.blocos[i-1]?.pf||[]),...b.pf]} c={12}/></Sequence>)}<Marca/><Fim/>{LL.vin>0&&<Sequence from={LL.total} durationInFrames={LL.vin}><Vinheta/></Sequence>}</AbsoluteFill>;
const IDE=LL.blocos.find((b:any)=>b.id=='ide')?.cenas.find((c:any)=>c.tipo=='Ide')||{itens:[]};
// placa: cada pessoa ocupa 300 quadros seguidos, na mesma fase do ciclo do mapa
const Placa:React.FC=()=>{const f=useCurrentFrame(),i=Math.floor(f/300),x=IDE.itens[i],a=Math.ceil((x.de+210)/300)*300;const its=IDE.itens.map((q:any)=>({...q,dest:[],dur:99999,...(q.n==x.n?{}:{})})).slice(0,i+1);return <Sequence from={i*300-a} layout="none"><Ide {...IDE} itens={its.map((q:any,k:number)=>k<i?{...q,dur:q.de<0?0:10}:q)} placa/></Sequence>};
const LEGS:any[]=IDE.itens.flatMap((x:any)=>x.leg.map((l:any)=>({x,l})));
const Legs:React.FC=()=>{const f=useCurrentFrame();return <Leg {...LEGS[f]}/>};
registerRoot(()=><><Composition id="Retro" component={Retro} width={1920} height={1080} fps={30} durationInFrames={LL.total+(LL.vin||0)}/><Composition id="Bemvindo" component={Bemvindo} width={1920} height={1080} fps={30} durationInFrames={BV.dur}/><Composition id="Placa" component={Placa} width={1920} height={1080} fps={30} durationInFrames={Math.max(1,IDE.itens.length*300)}/><Composition id="Legs" component={Legs} width={1920} height={1080} fps={30} durationInFrames={Math.max(1,LEGS.length)}/></>);
