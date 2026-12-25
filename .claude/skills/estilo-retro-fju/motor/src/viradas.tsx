// ARTE OFICIAL que nasce da história + VIRADA: a arte vira o telão, o bonequinho fala e se transforma na pessoa de verdade (cada fala de um jeito).
import React from 'react';import * as T from 'three';import {AbsoluteFill,Img,Sequence,staticFile,useCurrentFrame,delayRender,continueRender} from 'remotion';
import {C,Pix,Chiado,it,passo,rnd,quica,bayer} from './lib';import {Mundo,Estado,NOS,telaZ,telaY,Malha} from './mundo';import {criaBoneco,YURI,YURI2,VIRG,Pose} from './boneco';
import {Pessoa,Janelas,Frase,Bl,Fr,J,qd,s,Chao} from './pecas';import CT from './centros.json';import {ondaPix,cortinaPix} from './historias';import {ArteAbre} from './historia';
type V=[number,number,number];const sv=(x:number)=>x*x*(3-2*x),m3=(a:V,b:V,k:number):V=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
// bola de futebol em pixel
export const bolaPix=(c:CanvasRenderingContext2D,cx:number,cy:number,r:number,rot:number)=>{if(r<2)return;const G=[[0,0]],q=6;for(let i=0;i<5;i++){const a=rot+i*1.2566;G.push([Math.cos(a)*.86,Math.sin(a)*.86])}for(let y=Math.max(0,Math.floor((cy-r)/q)*q);y<Math.min(270,cy+r);y+=q>r?1:3)for(let x=Math.max(0,Math.floor((cx-r)/3)*3);x<Math.min(480,cx+r);x+=3){const u=(x-cx)/r,v=(y-cy)/r,d=u*u+v*v;if(d>1)continue;let p=false;for(const [a,b] of G){const e=Math.hypot(u-a,v-b),t=Math.atan2(v-b,u-a)-rot,k=.3*Math.cos(Math.PI/5)/Math.cos(((t%1.2566)+1.2566)%1.2566-Math.PI/5);if(e<(a||b?k*.8:k))p=true}const l=1-d*.35-(u+v)*.12;c.fillStyle=p?'#1B1140':l>.86?'#FFFFFF':l>.66?'#E4E0F0':'#B4AED0';c.fillRect(x,y,3,3)}};
export type TArte='onda'|'bola'|'cortina'|'logo'|'sol'|'feixe'|'luz'|'porta'|'corte';
export const dArte=36;
export const Arte:React.FC<{n:string;n2?:string;tipo:TArte;pos?:string;pos2?:string;troca?:number;cor?:string}>=({n,n2,tipo,pos='50% 50%',pos2='50% 50%',troca=20,cor='#FFF5DB'})=>{const f=useCurrentFrame(),g=passo(f),seg=!!n2&&f>=troca;if(tipo=='logo')return <ArteAbre/>;
 const im=<Img src={staticFile(`arte/${seg?n2:n}.jpg`)} style={{position:'absolute',width:1920,height:1080,objectFit:'cover',objectPosition:seg?pos2:pos,transform:`scale(${1.02+(f-(seg?troca:0))*.0012})`}}/>;const k=it(f,[0,13],[0,1]);let est:React.CSSProperties={};
 if(tipo=='bola'){const r=130+k*k*2200,a=(i:number)=>-Math.PI/2+i*1.2566+f*.05;est={clipPath:`polygon(${[0,1,2,3,4].map(i=>`${960+Math.cos(a(i))*r}px ${540+Math.sin(a(i))*r}px`).join(',')})`}}
 if(tipo=='sol')est={clipPath:`circle(${60+Math.pow(k,1.7)*1150}px at 50% 50%)`};if(tipo=='feixe')est={clipPath:`polygon(${50-k*k*75}% 0,${50+k*k*75}% 0,${50+k*k*95}% 100%,${50-k*k*95}% 100%)`};
 if(tipo=='porta')est={transform:`perspective(1900px) rotateY(${-78*Math.pow(1-k,2)}deg)`,transformOrigin:'0 50%'};
 return <AbsoluteFill style={{background:tipo=='bola'?'#F2F0FA':tipo=='sol'?'#FFC040':cor,overflow:'hidden'}}>{tipo=='sol'&&<Pix draw={c=>{for(let i=0;i<9;i++){c.fillStyle=i%2?'#FFD860':'#FFAE30';const r=20+i*34+f*4;c.fillRect(0,(i*32+f*3)%288-8,480,14);void r}}}/>}
 {tipo=='bola'&&<AbsoluteFill style={{background:'#1B1140',clipPath:`polygon(${[0,1,2,3,4].map(i=>{const a=-Math.PI/2+i*1.2566+f*.05,r=175+k*k*2400;return `${960+Math.cos(a)*r}px ${540+Math.sin(a)*r}px`}).join(',')})`}}/>}<AbsoluteFill style={est}>{im}</AbsoluteFill>{tipo=='onda'&&f<22&&<Pix draw={c=>ondaPix(c,1.05*(1-it(g,[0,20],[0,1])),g)}/>}{tipo=='cortina'&&f<18&&<Pix draw={c=>cortinaPix(c,1-it(g,[0,16],[0,1]),g)}/>}
 {tipo=='luz'&&f<16&&<Pix draw={(c,w,h)=>{c.fillStyle=cor;const q=1-it(g,[0,14],[0,1]);for(let y=0;y<h;y+=3)for(let x=0;x<w;x+=3)if(q*1.35-Math.hypot(x-240,(y-135)*1.4)/900>bayer(x/3,y/3))c.fillRect(x,y,3,3)}}/>}
 {n2&&f>=troca-2&&f<troca+2&&<Chiado op={.9}/>}</AbsoluteFill>};
// ---------- pessoa real num canvas, para os efeitos da virada
type Fx={px?:number;blocos?:number;falha?:number};
const Real:React.FC<{b:Bl;t0:number;cx:number;esc:number;fx:Fx}>=({b,t0,cx,esc,fx})=>{const f=useCurrentFrame(),q=qd(b,t0,f),r=React.useRef<HTMLCanvasElement>(null);const hc=(CT as any)[b][q]*esc,W=1280*esc,H=720*esc,L=b[0]=='y'?Math.min(0,cx-hc):cx-hc,p=fx.px&&fx.px>1?fx.px:1,w=Math.round(1920/p),h=Math.round(1080/p);
 React.useLayoutEffect(()=>{const d=delayRender('real');const i=new Image();i.onload=()=>{const c=r.current?.getContext('2d');if(c){c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,w,h);c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';const x=L/p,y=(1080-H)/p,A=W/p,B=H/p;
  if(fx.blocos!==undefined){const K=90,o=document.createElement('canvas');o.width=1920;o.height=1080;o.getContext('2d')!.drawImage(i,L,1080-H,W,H);for(let a=0;a<22;a++)for(let e=0;e<12;e++){const t=(11-e)*.045+rnd(a*7+e*3)*.35,k=it(fx.blocos,[t,t+.3],[0,1]);if(k<=0)continue;c.drawImage(o,a*K,e*K,K,K,a*K,e*K-Math.pow(1-k,2)*900,K,K);if(k<1){c.strokeStyle='rgba(255,240,217,.9)';c.lineWidth=5}}}
  else if(fx.falha){for(let e=0;e<27;e++){const d2=(rnd(e+f*3)-.5)*fx.falha*420*(rnd(e*3+f)>.45?1:.1);c.drawImage(i,0,e/27*i.height,i.width,i.height/27,x+d2,y+e/27*B,A,B/27+1)}}
  else c.drawImage(i,x,y,A,B);
  if(p>1){const D=c.getImageData(0,0,w,h);for(let k=3;k<D.data.length;k+=4)D.data[k]=D.data[k]>120?255:0;c.putImageData(D,0,0)}}continueRender(d)};i.src=staticFile(`fala/${b}/${String(q).padStart(4,'0')}.webp`)},[b,q,p,fx.blocos,fx.falha,f]);
 return <canvas ref={r} width={w} height={h} style={{position:'absolute',left:0,top:0,width:1920,height:1080,imageRendering:'pixelated'}}/>};
// cabeça de cada um na gravação (centro x é o do rastreio): altura do rosto e largura, em px de 1280x720
const CAB:Record<string,[number,number]>={y1:[290,320],v2:[250,330],y3:[262,280],v4:[275,330],y5:[295,250],v6:[258,330],y7:[268,250],v8:[238,330],y9:[250,290],y11:[235,290]};
export type TV_='pix'|'tv'|'bola'|'cortina'|'giro'|'clarao'|'blocos'|'scan'|'queda';
export const dV=14;
const pedestal=(cor:string)=>{const g=new T.Group(),b=new Malha();b.caixa(0,-1.7,0,7,1.5,5.4,'#1B1140');b.caixa(0,-.25,0,7.6,.25,6,'#FFF0D9');for(let i=0;i<5;i++)b.caixa(-2.8+i*1.4,-1.2,2.75,.9,.5,.1,i%2?'#FFF0D9':cor);g.add(new T.Mesh(b.geo(),new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide})));return g};
export type PV={n:number;b:Bl;t0:number;tipo:TV_;T?:number;cx?:number;esc?:number;arte?:string;pos?:string;lado?:1|-1;esc3?:number;jan?:J[];fr?:Fr[];mic?:boolean;children?:React.ReactNode};
export const Virada:React.FC<PV>=({n,b,t0,tipo,T:TT=34,cx=600,esc=1.5,arte,pos='50% 50%',lado=1,esc3=.35,jan=[],fr=[],children})=>{const f=useCurrentFrame(),g=f-TT,yu=b[0]=='y',N=NOS[n],zt=N.z+telaZ[n],yt=telaY[n],bx=N.x+lado*1.5,bz=zt+9,by=2.2,ceu=tipo=='queda';
 // onde a cabeça de verdade vai estar na hora da virada
 const q=qd(b,t0,TT),hc=(CT as any)[b][q]*esc,hx=yu?Math.min(cx,hc):cx,hy=CAB[b][0]*esc+1080-720*esc,k=CAB[b][1]*esc/2.0,dist=1080/(2*Math.tan(29*Math.PI/180)*k),fz=bz+.81;
 const alvo:V=[bx-(hx-960)/k,by+4.97+(hy-540)/k,fz+dist],olA:V=[alvo[0],alvo[1],alvo[2]-10];
 const a=1-Math.pow(1-it(f,[0,TT*.45],[0,1]),3),z=sv(it(f,[TT*.36,TT],[0,1]));let cam:V,ol:V;
 if(ceu){cam=m3([bx+26,70,bz+70],[bx+8,9,bz+20],sv(it(f,[0,TT*.55],[0,1])));ol=m3([bx,40,bz],[bx,6,bz],sv(it(f,[0,TT*.5],[0,1])))}else{cam=m3([N.x,yt,zt+9],[bx+lado*9,9.4,bz+19],a);ol=m3([N.x,yt,zt],[bx,6.4,bz],a)}
 cam=m3(cam,alvo,z);ol=m3(ol,olA,z);const D=Math.max(0,g);cam=[cam[0]+Math.sin(D/50)*.6*lado,cam[1],cam[2]+D*.006];
 const fala=Math.floor(f/4)%3,vis=g<(tipo=='scan'?16:tipo=='blocos'?9:tipo=='pix'||ceu?2:0),q0=it(f,[TT*.12,TT*.5],[0,1]);
 const P:Pose={x:bx,y:by+(ceu?Math.pow(1-it(f,[0,TT*.5],[0,1]),1.4)*62+Math.abs(Math.sin(it(f,[TT*.5,TT*.72],[0,3.14])))*1.4:Math.sin(q0*Math.PI)*2.4-(1-q0)*5),z:bz,ry:ceu?f*.5*(1-it(f,[TT*.3,TT*.5],[0,1])):tipo=='giro'?Math.pow(it(f,[TT*.5,TT],[0,1]),2)*Math.PI*4.5:0,tr:.04*Math.sin(f/9),cb:.04*Math.sin(f/7),bD:ceu&&f<TT*.5?[-2.6,-.3,.5]:[-1.1+.25*Math.sin(f/5),-1.1,.15],bE:ceu&&f<TT*.5?[-2.6,-.3,.5]:[-.5+.3*Math.sin(f/6+1),-.9,.12],pE:ceu&&f<TT*.5?[-.5+.5*Math.sin(f),.6]:[0,0],pD:ceu&&f<TT*.5?[-.5-.5*Math.sin(f),.6]:[0,0],boca:ceu&&f<TT*.5?1:fala==2?2:fala==1?1:0,pisca:f%50<3};
 const e:Estado={cam,olha:ol,fov:58,her:null,clima:n,extra:g>20?[]:[{chave:'ped'+n,cria:()=>pedestal(N.cor),poe:o=>{o.position.set(bx,by-(ceu?0:(1-q0)*5),bz)}},...(vis?[{chave:yu?(ceu?'yuri':'yuri2'):'virg',cria:()=>criaBoneco(yu?(ceu?YURI:YURI2):VIRG),poe:(o:T.Group)=>o.userData.poe(P)}]:[])]};
 const G=passo(g),bl=[52,38,28,20,14,10,7,5,4,3,2,2,2,2],pes=<Pessoa b={b} t0={t0} cx={cx} esc={esc}/>;let gente:React.ReactNode=null;
 if(g>=0){if(g>=dV+(tipo=='scan'?3:0))gente=pes;else if(tipo=='pix'||ceu)gente=<Real b={b} t0={t0} cx={cx} esc={esc} fx={{px:bl[g]}}/>;else if(tipo=='tv')gente=g<9?<Real b={b} t0={t0} cx={cx} esc={esc} fx={{falha:1-g/10}}/>:pes;else if(tipo=='blocos')gente=<Real b={b} t0={t0} cx={cx} esc={esc} fx={{blocos:G/13}}/>;
  else if(tipo=='giro')gente=<div style={{position:'absolute',inset:0,transform:`perspective(2400px) rotateY(${90-90*Math.sin(it(g,[0,11],[0,1.5708]))}deg)`,transformOrigin:`${hx}px 50%`}}>{pes}</div>;
  else if(tipo=='clarao')gente=<div style={{position:'absolute',inset:0,filter:`brightness(${it(g,[1,dV],[.05,1])})`}}>{pes}</div>;
  else if(tipo=='scan')gente=<div style={{position:'absolute',inset:0,clipPath:`inset(0 0 ${100-it(g,[0,16],[0,100])}% 0)`}}>{pes}</div>;else gente=pes}
 const cob=it(f,[TT-9,TT],[0,1]),abre=it(f,[TT+1,TT+dV],[0,1]);
 return <AbsoluteFill><Mundo f={f} e={e}/>{arte&&f<10&&<AbsoluteFill style={{opacity:f<6?1:0,transform:`scale(${1-.04*f})`}}><Img src={staticFile(`arte/${arte}.jpg`)} style={{width:1920,height:1080,objectFit:'cover',objectPosition:pos}}/></AbsoluteFill>}
 {g>=0&&<AbsoluteFill style={{background:C.noite,opacity:esc3*it(g,[2,16],[0,1])}}/>}{g>=8&&<div style={{position:'absolute',inset:0,opacity:it(g,[8,16],[0,1])}}><Chao/></div>}<Janelas L={jan}/>{gente}
 {tipo=='scan'&&g>=0&&g<17&&<div style={{position:'absolute',left:0,right:0,top:`${it(g,[0,16],[0,100])}%`,height:16,background:C.creme,boxShadow:`0 0 0 8px ${C.ciano}`}}/>}
 {tipo=='tv'&&g>=-3&&g<5&&<Chiado op={g<2?1:.55}/>}{tipo=='bola'&&f>TT-9&&g<dV&&<Pix draw={c=>{const u=passo(f)-TT;if(u<=0){const w=Math.pow(it(u,[-9,0],[0,1]),2.2);bolaPix(c,240,250-w*110,14+w*320,u*.24)}else{const w=it(u,[0,dV],[0,1]);bolaPix(c,240+w*w*420,140-w*230,334*(1-w*.82),u*.3)}}}/>}
 {tipo=='cortina'&&f>TT-9&&g<dV&&<Pix draw={c=>cortinaPix(c,g<=0?it(passo(f),[TT-9,TT-1],[0,1]):1-abre,passo(f))}/>}{tipo=='clarao'&&f>TT-9&&g<dV&&<AbsoluteFill style={{background:'#FFF5DB',opacity:g<=0?Math.pow(cob,1.5):Math.pow(1-abre,1.6)}}/>}
 {fr.map((x,i)=><Frase key={i} {...x}/>)}{children}</AbsoluteFill>};
