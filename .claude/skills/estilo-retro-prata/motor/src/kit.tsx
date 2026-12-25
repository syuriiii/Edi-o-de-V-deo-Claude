import React,{useLayoutEffect,useRef} from 'react';
import {AbsoluteFill,Img,Easing,interpolate,staticFile,useCurrentFrame} from 'remotion';
import FT from '../src_fotos.json';
export const F_:any=FT;
export const E={out:Easing.bezier(.16,1,.3,1),io:Easing.bezier(.65,0,.35,1),back:Easing.bezier(.34,1.5,.64,1),in:Easing.bezier(.6,0,.9,.4),lin:(x:number)=>x};
export const iv=(f:number,a:number,b:number,x:number,y:number,e:any=E.out)=>b<=a?(f>=b?y:x):interpolate(f,[a,b],[x,y],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:e});
export const rnd=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export const C:any={azul:['#2f6bff','#0a2a86'],luau:['#1fb0d8','#06485f'],dance:['#b445ff','#3a0a6b'],help:['#35c46a','#0a4a26'],sunset:['#ff8a2b','#7a2c05'],olimp:['#ff3b46','#6b0710'],vigilia:['#a86bff','#2c1059'],encontro:['#ff9a2b','#6b2b04'],algo:['#3f86ff','#0a2a7a'],atend:['#ffc02b','#6b4704'],batismo:['#4fb4ff','#0a3f7a'],bairro:['#2f8bff','#063a86'],ouro:['#e9b45a','#5e3f10'],intelli:['#8fa9cc','#1f2c40']};
export const MONT='"Montserrat Variable"',ARQ='"Archivo Variable"';
export const foto=(k:string,m=false)=>staticFile((m?'m/':'f/')+k+'.jpg');
// soma de pulsos (um por batida) para mover camera/filme "no tempo"
export const passos=(f:number,b:number[],dur=9,e:any=E.out)=>b.reduce((s,x)=>s+iv(f,x-2,x-2+dur,0,1,e),0);
export const pulso=(f:number,b:number[],d=8)=>{let v=0;for(const x of b)if(f>=x&&f<x+d)v=Math.max(v,1-(f-x)/d);return v*v};

const SP:any={};const sprite=(cor:string)=>{if(SP[cor])return SP[cor];const k=document.createElement('canvas');k.width=k.height=64;const x=k.getContext('2d')!,g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,248,225,1)');g.addColorStop(.16,`rgba(${cor},.95)`);g.addColorStop(.42,`rgba(${cor},.25)`);g.addColorStop(1,`rgba(${cor},0)`);x.fillStyle=g;x.fillRect(0,0,64,64);return SP[cor]=k};
let MC:any=null;const MW:any={};
// mede a palavra e devolve o tamanho que cabe na margem
export const cabe=(t:string,s:number,max=1660)=>{if(!MW[t]){MC=MC||document.createElement('canvas').getContext('2d');MC.font='900 100px "Archivo Variable"';MC.fontStretch='expanded';MW[t]=t.split(' ').reduce((w,p)=>w+MC.measureText(p).width-3.5*p.length,0)+33*(t.split(' ').length-1)}return Math.min(s,max/(MW[t]/100))};
export const Poeira:React.FC<{cor?:string,n?:number,op?:number,per?:number}>=({cor='255,190,90',n=44,op=1,per=0})=>{const r=useRef<HTMLCanvasElement>(null),f=useCurrentFrame();
 useLayoutEffect(()=>{const c=r.current!.getContext('2d')!;c.clearRect(0,0,960,540);const sp=sprite(cor);for(let i=0;i<n;i++){const z=.4+rnd(i)*1.4;if(per){const u=((f+rnd(i+60)*per)%per)/per,x=rnd(i+50)*980-10+(.7+rnd(i+9))*z*1.1*per*(u-.5),y=rnd(i+90)*560-10-(.25+rnd(i+5)*.6)*z*per*(u-.5),k=1+Math.floor(rnd(i+3)*4),g=rnd(i+7)>.88,a=(.2+.8*Math.abs(Math.sin(u*Math.PI*k*2+i)))*Math.min(1,Math.sin(Math.PI*u)*2.2)*op,s=(g?13:4+3*rnd(i+21))*z;c.globalAlpha=Math.max(0,a)*(g?.55:1);const an=rnd(i+33)*3;c.save();c.translate(x,y);c.rotate(-.35);c.drawImage(sp,-s*(1+an*.5),-s*.8,s*2*(1+an*.5),s*1.6);c.restore();continue}const x=((rnd(i+50)*1100+f*(.7+rnd(i+9))*z*1.1)%1060)-50,y=((rnd(i+90)*620-f*(.25+rnd(i+5)*.6)*z)%600+600)%600-30,a=(.2+.8*Math.abs(Math.sin(f*.07*(1+rnd(i+3))+i)))*op,s=(rnd(i+7)>.88?13:4+3*rnd(i+21))*z;c.globalAlpha=a*(rnd(i+7)>.88?.55:1);const an=rnd(i+33)*3;c.save();c.translate(x,y);c.rotate(-.35);c.drawImage(sp,-s*(1+an*.5),-s*.8,s*2*(1+an*.5),s*1.6);c.restore()}},[f]);
 return <canvas ref={r} width={960} height={540} style={{position:'absolute',width:1920,height:1080,mixBlendMode:'screen'}}/>};

export const Fundo:React.FC<{cor:string,img?:string,per?:number}>=({cor,img,per=0})=>{const f=useCurrentFrame(),w=per?f*2*Math.PI/per:0,X=per?Math.sin(w)*14:Math.sin(f*.012)*30,Y=per?Math.cos(w)*8:Math.cos(f*.01)*18,GX=per?Math.sin(w)*150:Math.sin(f*.02)*260,GY=per?Math.cos(w)*60:Math.cos(f*.017)*90;return <AbsoluteFill style={{background:'#050a1c',overflow:'hidden'}}>
 <Img src={staticFile(img||`a/fundo_${cor}.jpg`)} style={{position:'absolute',left:-90,top:-50,width:2100,height:1180,transform:`translate(${X}px,${Y}px)`}}/>
 <Img src={staticFile('a/glow.png')} style={{position:'absolute',width:1900,height:1100,left:300+GX,top:-420+GY,opacity:.16,mixBlendMode:'screen'}}/><Poeira per={per}/></AbsoluteFill>};

export const Tiras:React.FC<{x:number,vis?:number}>=({x,vis=1})=>{const w=1032,s=(top:boolean,d:number):React.CSSProperties=>({position:'absolute',left:-20,width:1960,height:74,[top?'top':'bottom']:-78*(1-vis),backgroundImage:`url(${staticFile('a/tira.png')})`,backgroundSize:`${w}px 74px`,backgroundPositionX:((x*d)%w)-w,boxShadow:top?'0 4px 18px rgba(0,0,0,.55)':'0 -4px 18px rgba(0,0,0,.55)',borderBottom:top?'2px solid rgba(150,185,255,.28)':undefined,borderTop:top?undefined:'2px solid rgba(150,185,255,.28)'} as any);
 return vis<=.01?null:<><div style={s(true,1)}/><div style={s(false,-1)}/></>};

const metal='linear-gradient(178deg,#ffffff 0%,#eef4ff 26%,#c9d6ee 49%,#a9bbdc 53%,#eaf1ff 78%,#bccbe6 100%)';
const ouro='linear-gradient(178deg,#fff6d8 0%,#ffe19a 26%,#e3ab4a 50%,#c98a2a 54%,#ffe7a8 80%,#d9a040 100%)';
// letras prata 3D do kit (mesma ideia da capa RETRO): frente escovada, lateral colorida, brilho que atravessa
export const Prata:React.FC<{t:string,s:number,cor?:string,ini?:number,fim?:number,modo?:string,st?:number,ouro?:boolean,fundoFoto?:string,brilho?:number}>=({t,s:s0,cor='azul',ini=0,fim=9999,modo='cai',st=1.1,ouro:o,fundoFoto,brilho=26})=>{const s=cabe(t,s0);const f=useCurrentFrame(),[c1,c2]=C[o?'ouro':cor],n=Math.max(4,Math.round(s*.075));
 const sh=Array.from({length:n},(_,k)=>`${(k+1)*.28}px ${k+1}px 0 ${k<n*.45?c1:c2}`).join(',')+`,0 ${n+8}px ${Math.round(s*.16)}px rgba(0,0,0,.65)`;let i=-1;
 const palavras=t.split(' ');
 return <span style={{display:'inline-block',fontFamily:ARQ,fontWeight:900,fontStretch:'125%',fontSize:s,lineHeight:.92,letterSpacing:'-.035em',whiteSpace:'nowrap',perspective:1400}}>{palavras.map((p,q)=><span key={q} style={{display:'inline-block',whiteSpace:'pre',marginRight:q<palavras.length-1?s*.33:0}}>{[...p].map((l,j)=>{i++;const d=ini+i*st,a=iv(f,d,d+4,0,1),z=iv(f,fim-7+i*.25,fim+i*.25,0,1,E.in);let tr='';
  if(modo=='cai')tr=`translateY(${iv(f,d,d+11,-s*.9,0)}px) rotateX(${iv(f,d,d+13,80,0)}deg) scale(${iv(f,d,d+10,1.5,1)})`;
  if(modo=='gira')tr=`rotateY(${iv(f,d,d+14,-110,0)}deg) translateX(${iv(f,d,d+12,-s*.5,0)}px)`;
  if(modo=='soca')tr=`scale(${iv(f,d,d+9,3.2,1)}) rotate(${iv(f,d,d+9,(rnd(i)-.5)*40,0)}deg)`;
  if(modo=='sobe')tr=`translateY(${iv(f,d,d+13,s*1.1,0)}px) rotateZ(${iv(f,d,d+13,14,0)}deg)`;
  if(z>0)tr+=` translateY(${z*s*.6}px) scale(${1-z*.3})`;
  const bri=((f-ini-14-i*1.6)/brilho)*100;const base:React.CSSProperties={position:'absolute',inset:0,WebkitBackgroundClip:'text',backgroundClip:'text',color:'transparent',...(fundoFoto?{WebkitTextStroke:`${Math.max(3,s*.012)}px rgba(255,255,255,.95)`}:{})};
  return <span key={j} style={{position:'relative',display:'inline-block',opacity:a*(1-z),transform:tr}}><span style={{color:c2,textShadow:sh}}>{l}</span><span style={{...base,backgroundImage:fundoFoto?`url(${fundoFoto})`:o?ouro:metal,backgroundSize:fundoFoto?'1500px auto':undefined,backgroundPosition:fundoFoto?`${-i*s*.62}px 40%`:undefined}}>{l}</span>{!fundoFoto&&<span style={{...base,backgroundImage:`url(${staticFile('a/grao.png')})`,backgroundPosition:`${i*97}px ${i*41}px`,opacity:.55}}>{l}</span>}{bri>-30&&bri<130&&<span style={{...base,backgroundImage:`linear-gradient(105deg,transparent ${bri-26}%,rgba(255,255,255,.98) ${bri}%,transparent ${bri+26}%)`}}>{l}</span>}</span>})}</span>)}</span>};

export const Play:React.FC<{s:number,style?:React.CSSProperties}>=({s,style})=><svg width={s} height={s} viewBox="0 0 100 100" style={{display:'inline-block',verticalAlign:'baseline',filter:'drop-shadow(0 4px 5px rgba(0,0,0,.5))',...style}}><path d="M14 8 L92 50 L14 92 Z" fill="#e3141b" stroke="#ff5a50" strokeWidth="3" strokeLinejoin="round"/></svg>;

export type Tx={de:number,ate:number,peq?:string,gra:string,pos?:string,s?:number,modo?:string,ouro?:boolean,cor?:string,conta?:[number,number],pos2?:string,semSombra?:boolean,quadro?:number};
const POS:any={be:{left:110,bottom:128,alignItems:'flex-start'},bd:{right:110,bottom:128,alignItems:'flex-end'},ce:{left:110,top:0,bottom:0,justifyContent:'center',alignItems:'flex-start'},c:{left:0,right:0,top:0,bottom:0,justifyContent:'center',alignItems:'center'},b:{left:0,right:0,bottom:120,alignItems:'center'},t:{left:0,right:0,top:120,alignItems:'center'},te:{left:110,top:128,alignItems:'flex-start'},td:{right:110,top:128,alignItems:'flex-end'}};
const SOM:any={be:'linear-gradient(20deg,rgba(2,6,22,.94) 0%,rgba(2,6,22,.72) 26%,rgba(2,6,22,0) 56%)',bd:'linear-gradient(-20deg,rgba(2,6,22,.94) 0%,rgba(2,6,22,.72) 26%,rgba(2,6,22,0) 56%)',b:'linear-gradient(0deg,rgba(2,6,22,.95) 0%,rgba(2,6,22,.7) 27%,rgba(2,6,22,0) 58%)',c:'radial-gradient(ellipse at 50% 50%,rgba(2,6,22,.86) 0%,rgba(2,6,22,.66) 40%,rgba(2,6,22,.25) 100%)',t:'linear-gradient(180deg,rgba(2,6,22,.95) 0%,rgba(2,6,22,.7) 27%,rgba(2,6,22,0) 58%)',ce:'linear-gradient(90deg,rgba(2,6,22,.93) 0%,rgba(2,6,22,.7) 34%,rgba(2,6,22,0) 70%)',te:'linear-gradient(160deg,rgba(2,6,22,.94) 0%,rgba(2,6,22,.7) 26%,rgba(2,6,22,0) 56%)',td:'linear-gradient(200deg,rgba(2,6,22,.94) 0%,rgba(2,6,22,.7) 26%,rgba(2,6,22,0) 56%)'};
export const Destaque:React.FC<{t:Tx,cor:string}>=({t,cor})=>{const f=useCurrentFrame(),d=t.ate-t.de,p=t.pos||'be',s=cabe(t.gra.replace('#','000'),t.s||170,p=='c'||p=='b'?1660:1500);let g=t.gra;if(t.conta){const v=Math.round(iv(f,0,t.conta[1],t.conta[0]*.0,t.conta[0],E.out));g=g.replace('#',v.toLocaleString('pt-BR'))}
 return <><AbsoluteFill style={{background:SOM[p],opacity:t.semSombra?0:(t.quadro?.0:1)*iv(f,0,7,0,1)*iv(f,d-7,d,1,0,E.lin)}}/><div style={{position:'absolute',display:'flex',flexDirection:'column',...POS[p],...(t.quadro?{bottom:64}:{})}}>
 {t.peq&&<div style={{display:'flex',alignItems:'center',fontFamily:MONT,fontWeight:300,fontSize:Math.max(56,s*.36),lineHeight:1,color:'#fff',letterSpacing:'.005em',marginBottom:s*.05,textShadow:'0 3px 12px rgba(0,0,0,.8)',opacity:iv(f,1,8,0,1)*iv(f,d-6,d,1,0,E.lin),transform:`translateX(${iv(f,1,13,-70,0)}px)`,whiteSpace:'nowrap'}}><Play s={Math.max(42,s*.27)} style={{marginRight:s*.09,transform:`scale(${iv(f,2,11,0,1,E.back)})`}}/>{t.peq}</div>}
 <Prata t={g} s={s} cor={t.cor||cor} ouro={t.ouro} modo={t.conta?'soca':t.modo} ini={3} fim={d} st={t.conta?.4:1.1}/></div></>};
