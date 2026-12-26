// SEJA BEM-VINDO AO ENCONTRO JOVEM RETRO: vinheta de abertura da reuniao (depois do final). O play vermelho e apertado, a logo oficial acende e RETRO bate na explosao da musica
import React from 'react';
import {AbsoluteFill,Img,staticFile,useCurrentFrame} from 'remotion';
import {E,F_,MONT,Fundo,Poeira,Prata,Tiras,Play,foto,iv,pulso} from './kit';
import LL from '../linha.json';
export const BV={dur:450,fala:46,logo:79,retro:109,bate:121,fim:363};
const T=30/119*60,B=Array.from({length:17},(_,i)=>BV.bate+i*T);
const FO:string[]=(LL as any).blocos.flatMap((x:any)=>x.cenas).find((c:any)=>c.tipo=='Final')?.fotos||Object.keys(F_);
const Fila:React.FC<{y:number,x:number,k:number,w?:number,h?:number}>=({y,x,k,w=430,h=300})=>{const n=8,p=w+18,o=Math.floor(x/p);return <div style={{position:'absolute',left:-500,top:y,width:n*p,height:h}}>{Array.from({length:n},(_,i)=>{const j=i+o;return <div key={j} style={{position:'absolute',left:i*p-(x-o*p),top:0,width:w,height:h,overflow:'hidden',boxShadow:'0 0 0 5px #dfe8fb'}}><Img src={foto(FO[(j*7+k+7000)%FO.length],true)} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:'50% 40%'}}/></div>})}</div>};
export const Bemvindo:React.FC=()=>{const f=useCurrentFrame(),{logo,retro,bate,fim,fala}=BV;
 const depois=iv(f,bate-2,bate+10,0,1),clique=iv(f,26,30,0,1,E.lin)*iv(f,30,40,1,0),vai=iv(f,34,46,0,1,E.in),pu=pulso(f,B.filter(x=>x<fim),9);
 const passo=f<bate?0:(f-bate)*3.2+iv(f,bate,bate+26,0,520),calma=iv(f,fim,fim+40,1,.25);const zoom=(1+iv(f,bate,BV.dur,0,.045,E.lin)+pu*.012)*iv(f,bate-1,bate+12,1.12,1);
 const tremor=f>=bate&&f<bate+12?Math.sin(f*2.7)*(12-(f-bate))*1.1:0;
 // anel dourado que da a volta nas letras (metade atras, metade na frente)
 const Anel=({frente}:{frente:boolean})=>{const a0=f*.055,vis=iv(f,bate+4,bate+24,0,1)*iv(f,fim+10,fim+50,1,.55);return <svg width={1920} height={1080} style={{position:'absolute',inset:0,opacity:vis,overflow:'visible'}}>{Array.from({length:54},(_,i)=>{const a=a0-i*.034,y=Math.sin(a),na=y>0;if(na!=frente)return null;const px=(q:number)=>960+Math.cos(q)*905,py=(q:number)=>600+Math.sin(q)*250-Math.cos(q)*95,w=1-i/54;return <line key={i} x1={px(a)} y1={py(a)} x2={px(a-.036)} y2={py(a-.036)} stroke={i<5?'#fff6d8':'#ffc65a'} strokeWidth={1+w*7} strokeLinecap="round" opacity={w*w} style={{filter:i%6==0?'drop-shadow(0 0 12px #ffb63a)':undefined}}/>})}</svg>};
 return <AbsoluteFill style={{background:'#050a1c',overflow:'hidden'}}><AbsoluteFill style={{opacity:iv(f,0,16,0,1,E.lin)}}><Fundo cor="azul"/>
  {depois>0&&<AbsoluteFill style={{opacity:depois*.85}}><div style={{position:'absolute',inset:0,transform:'rotate(-6deg) scale(1.12)'}}><Fila y={-40} x={passo*.8*1} k={0}/><Fila y={390} x={-passo} k={31}/><Fila y={820} x={passo*.8} k={77}/></div></AbsoluteFill>}
  {depois>0&&<AbsoluteFill style={{opacity:depois,background:'radial-gradient(ellipse at 50% 52%,rgba(4,18,78,.94) 0%,rgba(4,18,78,.84) 48%,rgba(6,34,140,.5) 100%)'}}/>}
  <Img src={staticFile('a/glow.png')} style={{position:'absolute',left:-140,top:-160,width:2200,height:1400,opacity:.2*iv(f,logo,logo+20,0,1)+depois*.2+pu*.25,mixBlendMode:'screen'}}/>
  <Tiras x={f*2+passo*.6} vis={iv(f,8,26,0,1)}/>
  {/* play: aparece, aperta e vira o play do R */}
  {f<50&&<div style={{position:'absolute',left:960-170,top:540-170,width:340,height:340,opacity:iv(f,6,16,0,1)*(1-vai),transform:`scale(${iv(f,6,20,.4,1,E.back)*(1-clique*.16)*(1+vai*7)})`}}><Play s={340}/></div>}
  {f>=29&&f<58&&<div style={{position:'absolute',left:960,top:540,width:0,height:0}}>{[0,6].map(o=>{const r=iv(f,29+o,54+o,120,1150);return <div key={o} style={{position:'absolute',left:-r,top:-r,width:2*r,height:2*r,borderRadius:'50%',border:'5px solid #ff4b45',opacity:iv(f,29+o,54+o,.8,0,E.lin)}}/>})}</div>}
  <AbsoluteFill style={{transform:`translate(${tremor}px,${-tremor*.6}px) scale(${zoom})`}}><Anel frente={false}/>
   <div style={{position:'absolute',left:0,right:0,top:iv(f,retro-4,bate+2,360,150,E.io),textAlign:'center',fontFamily:MONT,fontWeight:300,fontSize:74,color:'#fff',lineHeight:1,letterSpacing:`${iv(f,fala,fala+20,.3,.01)}em`,opacity:iv(f,fala-1,fala+8,0,1),textShadow:'0 3px 14px rgba(0,0,0,.8)'}}>seja bem-vindo ao</div>
   <div style={{position:'absolute',left:960-660,top:iv(f,retro-4,bate+2,478,262,E.io),width:1320,transform:`scale(${iv(f,logo,logo+14,1.25,1)})`,opacity:iv(f,logo-1,logo+6,0,1),WebkitMaskImage:`linear-gradient(90deg,#000 ${iv(f,logo,logo+22,0,100,E.lin)}%,transparent ${iv(f,logo,logo+22,8,112,E.lin)}%)`}}><Img src={staticFile('a/ejlogo.png')} style={{width:1320,display:'block',filter:'drop-shadow(0 5px 14px rgba(0,0,0,.7))'}}/></div>
   {f>=retro&&<div style={{position:'absolute',left:0,right:0,top:432,textAlign:'center'}}><span style={{position:'relative',display:'inline-block'}}><Prata t="RETRÔ" s={410} cor="azul" ini={retro} modo="soca" st={2.2} brilho={30} alto/>
    <div style={{position:'absolute',left:88,top:58,opacity:iv(f,retro+5,retro+9,0,1),transform:`scale(${iv(f,retro+5,bate,3.4,1)*(1+pu*.09)})`}}><Play s={178}/></div></span></div>}
   {f>=bate+30&&<div style={{position:'absolute',left:1010,top:742}}><Prata t="2026" s={196} cor="azul" ini={bate+30} modo="soca" st={1.6}/></div>}
   <Anel frente/></AbsoluteFill>
  {f>=bate&&<Poeira n={90}/>}<AbsoluteFill style={{background:'#fff',opacity:f<bate?0:iv(f,bate,bate+11,.85,0)}}/></AbsoluteFill></AbsoluteFill>};
