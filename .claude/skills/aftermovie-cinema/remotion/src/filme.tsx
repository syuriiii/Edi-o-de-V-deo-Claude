import React,{useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill,Img,OffthreadVideo,Sequence,useCurrentFrame,staticFile} from 'remotion';
import {Tela,Camera,Ambiente,Poeira,ouro,useTex,pub,cl,sm,eo,mix} from './cena';
import CAPS from './caps.json';import TQ from './tempos.json';
const FPS=30,D=56.7,G=.7795,b3=(n:number)=>D+n*G,HIT=b3(36);
const useT=()=>useCurrentFrame()/FPS+1e-6;
const COBRE='#ffb066',BR='#fffdf8';
const Em:React.FC<{a:number;b:number;children:React.ReactNode}>=({a,b,children})=>{const t=useT();return t>=a&&t<b?<>{children}</>:null};
// ---- texto
// palavra de cartaz: letras sobem de dentro da linha; sai cortando seco
const Cartaz:React.FC<{x:string;a:number;b:number;tam:number;y?:number;cor?:string;tr?:number;esq?:number;d?:number;st?:React.CSSProperties}>=({x,a,b,tam,y=540,cor=BR,tr=-.012,d=.022,st})=>{const t=useT();if(t<a||t>=b)return null;const u=t-a;
  return <div style={{position:'absolute',left:0,right:0,top:y-tam*.62,textAlign:'center',transform:`scale(${1+.022*u/Math.max(.6,b-a)})`,...st}}><div style={{display:'inline-flex',overflow:'hidden',padding:`${tam*.04}px ${tam*.08}px`,fontFamily:'Anton',fontSize:tam,lineHeight:1.16,letterSpacing:`${tr}em`,color:cor,whiteSpace:'pre',filter:'drop-shadow(0 8px 40px rgba(0,4,16,.55))'}}>{x.split('').map((c,i)=>{const e=eo((u-i*d)/.26);return <span key={i} style={{display:'inline-block',transform:`translateY(${(1-e)*105}%) scaleY(${1+(1-e)*.7})`,opacity:e>0?1:0}}>{c}</span>})}</div></div>};
// legenda: palavra cai com brilho, embaixo ou no centro
const Leg:React.FC<{x:string;a:number;b:number;y?:number;tam?:number}>=({x,a,b,y=944,tam=46})=>{const t=useT();if(t<a||t>=b)return null;const w=x.split(' '),dur=Math.min((b-a)*.7,w.length*.2);
  return <div style={{position:'absolute',left:200,right:200,top:y-tam*.6,textAlign:'center',fontFamily:'Bric',fontWeight:500,fontSize:tam,letterSpacing:'-.02em',color:BR,textShadow:'0 2px 14px rgba(0,3,14,.85),0 0 3px rgba(0,3,14,.7)'}}>{w.map((c,i)=>{const e=eo((t-a-i*dur/w.length)/.24);return <span key={i} style={{display:'inline-block',marginRight:'.25em',opacity:e,transform:`translateY(${(1-e)*-13}px)`,filter:e<1?`brightness(${1+(1-e)*1.5})`:undefined}}>{c}</span>})}</div>};
const Abre:React.FC<{x:string;a:number;b:number;y:number;tam:number;de?:number;ate?:number;cor?:string;f?:string}>=({x,a,b,y,tam,de=.12,ate=.42,cor=BR,f='Anton'})=>{const t=useT();if(t<a||t>=b)return null;const u=(t-a)/(b-a),e=eo((t-a)/.5),s=cl((b-t)/.22),l=mix(de,ate,1-Math.pow(1-u,2));return <div style={{position:'absolute',left:0,right:0,top:y-tam*.6,textAlign:'center',fontFamily:f,fontSize:tam,letterSpacing:`${l}em`,paddingLeft:`${l}em`,color:cor,opacity:e*s,filter:`blur(${(1-e)*14}px)`,textShadow:'0 4px 40px rgba(0,3,14,.7)',whiteSpace:'pre'}}>{x}</div>};
// ---- pecas da arte: aro e ponteiro de cobre
const useCobre=()=>useMemo(()=>{const aro=ouro({roughness:.16,color:0xe8914a}),fino=ouro({roughness:.3,color:0xd08a4a}),ag=ouro({roughness:.18,color:0xffc48a});ag.emissive=new THREE.Color(0xff9a4a);ag.emissiveIntensity=.22;
  const lam=(c:number,l:number)=>{const q=new THREE.BufferGeometry();const v=[[0,-c*.10,0],[-l,c*.06,0],[0,c*.06,l*.95],[l,c*.06,0],[0,c*.06,-l*.95],[0,c,0]],fa=[[0,2,1],[0,3,2],[0,4,3],[0,1,4],[1,2,5],[2,3,5],[3,4,5],[4,1,5]],p:number[]=[];fa.forEach(k=>k.forEach(i=>p.push(...v[i])));q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));q.computeVertexNormals();return q};
  return {aro,fino,ag,t:new THREE.TorusGeometry(10,.42,48,240),tf:new THREE.TorusGeometry(9.25,.05,16,200),lam:lam(8.6,.26),lamG:lam(26,1.5)}},[]);
const Aro:React.FC<{z?:number;s?:number;ry?:number;rz?:number;marcas?:number;g:any}>=({z=0,s=1,ry=0,rz=0,marcas=60,g})=><group position={[0,0,z]} scale={s} rotation={[0,ry,rz]}><mesh geometry={g.t} material={g.aro}/><mesh geometry={g.tf} material={g.fino}/>{Array.from({length:marcas},(_,i)=>{const a=i/marcas*Math.PI*2,k=i%5==0?.62:.26;return <mesh key={i} material={g.fino} position={[Math.sin(a)*(9.0-k/2),Math.cos(a)*(9.0-k/2),0]} rotation={[0,0,-a]}><boxGeometry args={[i%5==0?.08:.035,k,.06]}/></mesh>})}</group>;
// o aro vem de longe e passa pela camera em tc
const AroPassa:React.FC<{tc:number}>=({tc})=>{const t=useT(),g=useCobre();const u=(t-tc)/.42;const z=u<0?mix(-6,30,Math.pow(cl(1+u),2.4)):mix(30,64,cl(u*2.4));return <Tela fov={40}><Ambiente i={1.8}/><Camera p={[0,0,46]} a={[0,0,0]}/><Aro g={g} z={z} rz={t*1.6} ry={.25*(1-cl(1+u))}/></Tela>};
const Varre:React.FC<{tc:number;sg:number}>=({tc,sg})=>{const t=useT(),g=useCobre();const v=cl((t-tc)/.6+.5);const e=v*v*(3-2*v),an=(-66+132*e)*sg;const u2=6*v*(1-v);// pivo (960,1620): mesma conta do corte na base
  const px=(q:number)=>(540-q)/540*Math.tan(20*Math.PI/180)*46;return <Tela fov={40}><Ambiente i={1.8}/><Camera p={[0,0,46]} a={[0,0,0]}/>{[0,1,2,3].map(k=><group key={k} position={[0,px(1620),0]} rotation={[0,0,-(an-sg*k*u2*1.6)*Math.PI/180]}><mesh geometry={g.lamG} scale={[1,2.1,1]}><meshPhysicalMaterial {...{color:0xffb878,metalness:1,roughness:.2,clearcoat:.6,transparent:k>0,opacity:[1,.35,.2,.1][k],emissive:0xff9a4a,emissiveIntensity:.25} as any}/></mesh></group>)}</Tela>};
const Tunel:React.FC=()=>{const t=useT(),g=useCobre();const u=cl((t-52.6)/3.5),d=230*Math.pow(u,2.3);return <Tela fov={62}><fog attach="fog" args={[0x050a18,20,110]}/><Ambiente i={1.7}/><Camera p={[0,0,20-d]} a={[0,0,-400]} giro={u*1.1}/>{Array.from({length:18},(_,i)=><Aro key={i} g={g} z={-i*13-14} rz={i*.5} marcas={i%2?0:60}/>)}<group position={[0,0,8-d]}><Poeira t={t} al={.7}/></group></Tela>};
const Conta:React.FC=()=>{const t=useT(),g=useCobre();const w=(t-D)/G-30,k=Math.floor(w),u=w-k;const p=Math.exp(-u*7);const ch=t<b3(30)+.35?eo((t-b3(30))/.35):1;
  return <AbsoluteFill><Tela fov={40}><Ambiente i={1.8}/><Camera p={[0,0,mix(60,36-k*.9-u*.9,ch)]} a={[0,0,0]}/><Aro g={g} s={1+.05*p} rz={0}/><mesh geometry={g.lam} material={g.ag} position={[0,0,.5]} rotation={[0,0,-u*Math.PI*2]}/></Tela>
    <div style={{position:'absolute',inset:0,display:'flex',alignItems:'center',justifyContent:'center',fontFamily:'Anton',fontSize:520+k*26,color:k==4?COBRE:BR,transform:`scale(${1+.42*p-.05*u}) translateY(-1%)`,filter:`blur(${p*7}px) drop-shadow(0 10px 60px rgba(0,4,16,.7))`,lineHeight:1}}>{5-k>0?5-k:''}</div></AbsoluteFill>};
// ---- 12 fotos viram as horas do relogio
const FOT=['0087','0011','0092','0020','0102','0004','0017','0023','0015','0024','0089','abril'];
const Hora:React.FC<{x:THREE.Texture|null;i:number;t:number;gi:number}>=({x,i,t,gi})=>{const m=useMemo(()=>new THREE.MeshBasicMaterial({toneMapped:false,color:0xd4d8e4}),[]);if(!x)return null;if(m.map!==x){m.map=x;m.needsUpdate=true}const r=x.image.width/x.image.height,h=5.1,a=i/12*Math.PI*2;const e=eo((t-73.07+.25-i*.028)/.42);
  return <group position={[Math.sin(a)*16.4*(2-e),Math.cos(a)*13.6*(2-e),0]} rotation={[0,0,-gi]} scale={e}><mesh material={m}><planeGeometry args={[h*r,h]}/></mesh><mesh position={[0,0,-.05]}><planeGeometry args={[h*r+.16,h+.16]}/><meshBasicMaterial color={0xe89a55}/></mesh></group>};
const Horas:React.FC=()=>{const tx=FOT.map(n=>useTex(pub(`fotos/${n}.jpg`)));const t=useT(),g=useCobre(),t0=b3(21),n=(t-t0)/G,k=Math.floor(n),q=(n-k)*G;const tr=k+1-Math.exp(-6*q/.18)*Math.cos(11*q/.18);const gi=-tr*Math.PI/6*.55;const z=mix(29,39,sm((t-t0)/2.4));
  return <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 50%,#0b2a63,#030a1e 58%,#01030a)'}}>{tx.every(Boolean)&&<Tela fov={46}><Ambiente/><Camera p={[mix(-9,0,sm((t-t0)/1.8)),mix(-6,0,sm((t-t0)/1.8)),z]} a={[0,0,0]}/><group rotation={[0,0,gi]}>{FOT.map((f,i)=><Hora key={f} x={tx[i]} i={i} t={t} gi={gi}/>)}</group><Aro g={g} s={.98} z={1.2}/><Poeira t={t} al={.8}/></Tela>}
    <AbsoluteFill style={{background:'radial-gradient(ellipse 34% 52% at 50% 50%,rgba(1,5,18,.88),rgba(1,5,18,.55) 70%,transparent)'}}/>
    <Leg x="E, nesta noite," a={73.42} b={74.05} y={545} tam={64}/><Leg x="nós escolhemos" a={74.05} b={74.62} y={545} tam={64}/><Cartaz x="HONRAR" a={74.62} b={75.41} tam={300} cor={COBRE} d={.012}/></AbsoluteFill>};
const Verso:React.FC=()=>{const t=useT(),t0=75.62;const L=[['“…','honrarei','aqueles'],['que','me','honram,','…”']];let k=0;return <AbsoluteFill><AbsoluteFill style={{mixBlendMode:'screen',opacity:.55}}><Sequence from={2262} layout="none"><OffthreadVideo src={staticFile('v/luz2.mp4')} muted style={{width:'100%',height:'100%',objectFit:'cover'}}/></Sequence></AbsoluteFill>
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center',transform:`scale(${1+.014*(t-t0)})`}}>{L.map((l,i)=><div key={i} style={{display:'flex',gap:38,lineHeight:1.02,fontFamily:'Bric7',fontSize:172,letterSpacing:'-.045em'}}>{l.map(w=>{const e=eo((t-t0-(k++)*.24)/.34),o=w.startsWith('honr');return <span key={w} style={{color:o?COBRE:BR,opacity:e,transform:`translateY(${(1-e)*-26}px)`,filter:`brightness(${1+(1-e)*2}) blur(${(1-e)*8}px)`,textShadow:'0 4px 50px rgba(0,3,14,.8)'}}>{w}</span>})}</div>)}
  <div style={{fontFamily:'Bric',fontSize:38,letterSpacing:'-.01em',color:BR,marginTop:46,opacity:eo((t-77.4)/.5)}}>1 Samuel 2:30 (NAA)</div></AbsoluteFill></AbsoluteFill>};
const Final:React.FC=()=>{const t=useT(),g=useCobre(),u=t-HIT;const lo=sm((t-86.98)/.7),br=(t-87.6)/1.3;const z=mix(4,43,eo(u/2.6));const ang=mix(-1.2,0,eo((t-86.9)/.9));
  return <AbsoluteFill><AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 46%,#0d2f70,#030b22 55%,#01030a)',opacity:lo}}/><AbsoluteFill style={{mixBlendMode:'screen',opacity:lo*.8}}><Sequence from={2600} layout="none"><OffthreadVideo src={staticFile('v/luz2.mp4')} muted style={{width:'100%',height:'100%',objectFit:'cover'}}/></Sequence></AbsoluteFill>
    <Tela fov={40}><Ambiente i={1.9}/><Camera p={[0,0,z]} a={[0,0,0]}/><group scale={mix(1,2.35,sm((t-86.6)/1.5))} position={[0,mix(0,-12.6,sm((t-86.6)/1.5)),0]}><Aro g={g} rz={-u*.03}/></group><Poeira t={t} al={1}/></Tela>
    <AbsoluteFill style={{background:'radial-gradient(ellipse 50% 65% at 50% 50%,rgba(255,226,180,1),rgba(255,160,80,.55) 45%,transparent)',mixBlendMode:'screen',opacity:Math.exp(-cl(u,0,9)*4)}}/>
    <Cartaz x="2027" a={HIT} b={86.98} tam={640} y={552} d={.03} tr={.0} st={{opacity:1-cl((t-86.7)/.26),filter:`blur(${cl((t-86.7)/.26)*20}px)`}}/>
    <AbsoluteFill style={{alignItems:'center',justifyContent:'center',paddingTop:40,opacity:lo,transform:`scale(${mix(1.14,1,eo((t-86.95)/2.2))*(1+.005*Math.max(0,t-89))})`,filter:`blur(${(1-lo)*22}px)`}}><div style={{position:'relative',width:980}}><Img src={staticFile('kit/logo.png')} style={{width:'100%',display:'block'}}/><div style={{position:'absolute',inset:0,background:`linear-gradient(105deg,transparent ${br*130-30}%,rgba(255,255,255,.95) ${br*130-15}%,transparent ${br*130}%)`,WebkitMaskImage:`url(${staticFile('kit/logo.png')})`,WebkitMaskSize:'100% 100%'}}/></div></AbsoluteFill>
    <AbsoluteFill style={{background:'#000',opacity:1-cl((91.36-t)/.7)}}/></AbsoluteFill>};
const Luz:React.FC<{n:string;a:number;b:number;op:number;de?:number;pulsos?:number[]}>=({n,a,b,op,de=0,pulsos})=>{const t=useT();if(t<a||t>=b)return null;const e=pulsos?Math.max(...pulsos.map(p=>Math.exp(-Math.pow((t-p)/.16,2)))):Math.min(1,(t-a)/.5,(b-t)/.5);if(e*op<.02)return null;return <AbsoluteFill style={{mixBlendMode:'screen',opacity:op*e,clipPath:a>28&&a<56?'inset(106px 0)':undefined}}><Sequence from={Math.round(a*FPS)} layout="none"><OffthreadVideo src={staticFile(`v/${n}.mp4`)} startFrom={Math.round(de*FPS)} muted style={{width:'100%',height:'100%',objectFit:'cover'}}/></Sequence></AbsoluteFill>};
const Pastor:React.FC=()=>{const f=useCurrentFrame();return <AbsoluteFill><AbsoluteFill style={{background:'radial-gradient(ellipse 70% 80% at 50% 45%,rgba(30,70,150,.0),rgba(0,3,14,.6))'}}/><Cartaz x="OUVIR" a={19.88} b={21.99} tam={400} y={270}/><Cartaz x="A TUA VOZ" a={20.62} b={21.99} tam={470} y={745} cor={COBRE}/><Img src={staticFile(`take/pessoa/${f}.png`)} style={{position:'absolute',inset:0,width:'100%',height:'100%'}}/></AbsoluteFill>};
const Anos:React.FC=()=>{const t=useT();const v=Math.pow(cl((t-53.0)/2.7),2.2),x=-1100+3126*v;let n=Math.round(x);if(!n)n=1;return <div style={{position:'absolute',left:0,right:0,top:540-190,textAlign:'center',fontFamily:'Anton',fontSize:n<0?260:320,lineHeight:1.2,color:n>=2026?COBRE:BR,fontVariantNumeric:'tabular-nums',opacity:eo((t-52.9)/.25),filter:'drop-shadow(0 8px 40px rgba(0,3,14,.8))'}}>{n<0?`${-n} a.C.`:n}</div>};
const P=(a:number,b:number,x:string,tam:number,cor=BR,y=540)=><Cartaz key={x+a} x={x} a={a} b={b} tam={tam} cor={cor} y={y}/>;
const Q=TQ as number[];// quem / voce / honrou / fim
export const Filme:React.FC=()=><AbsoluteFill style={{background:'#000'}}>
  <OffthreadVideo src={staticFile('base.mp4')} muted/>
  <Luz n="luz21" a={4.68} b={17.2} op={.75} de={8} pulsos={[4.68,9.36,11.7,13.26,14.82]}/><Luz n="luz21" a={24.1} b={28} op={.7} de={14} pulsos={[24.18,25.74]}/><Luz n="luz21" a={56.6} b={72} op={.8} de={6} pulsos={[56.75,b3(2),b3(4),b3(6),b3(10.2),b3(14.5),b3(17.3)]}/>
  <Luz n="luz3" a={43.8} b={47.4} op={.45} de={4}/><Luz n="luz10" a={28.7} b={32.8} op={.3} de={6}/><Luz n="luz3" a={80} b={91.2} op={.5} de={8}/>
  <Abre x="31.12.2026" a={.45} b={1.95} y={540} tam={96}/>
  {(CAPS as any[]).map(([a,b,x]:any,i:number)=><Leg key={i} x={x} a={a} b={b} {...(a<5?{y:540,tam:72}:a>28&&a<57?{y:912,tam:48}:{})}/>)}
  <Leg x="E, neste ano," a={Q[0]} b={Q[0]+1.5} y={540} tam={72}/>{P(Q[1],Q[2],'QUEM',420)}{P(Q[2],Q[3],'VOCÊ',420)}{P(Q[3],8.58,'HONROU?',420,COBRE,790)}
  <Em a={8.9} b={9.62}><AroPassa tc={9.36}/></Em>
  {P(9.75,11.7,'A ÚLTIMA NOITE',250,BR,820)}{P(11.7,13.26,'DO ANO',330,COBRE,790)}
  <Em a={16.86} b={17.46}><Varre tc={17.16} sg={1}/></Em>
  <Em a={19.656} b={21.99}><Pastor/></Em>
  {P(21.996,22.52,'FAZER',420,BR,790)}{P(22.52,22.88,'A TUA',420,BR,790)}{P(22.88,24.18,'VONTADE',470,COBRE,780)}
  <Abre x="1100 a.C." a={28.9} b={30.95} y={390} tam={52} de={.2} ate={.5} f="Bric"/><Abre x="SILÓ" a={29.0} b={30.95} y={545} tam={260} de={.10} ate={.26}/>
  {P(48.95,49.65,'SAMUEL',300,BR,720)}
  <Em a={52.6} b={56.2}><Tunel/><Anos/></Em>
  <Em a={56.2} b={56.98}><AroPassa tc={56.7}/></Em>
  {P(D+.05,b3(2),'HONRAR',430,COBRE,770)}{P(b3(2),b3(3),'É OUVIR',360,BR,810)}{P(b3(3),b3(4),'É SE CURVAR',330,BR,810)}{P(b3(4),b3(5),'É ABRAÇAR',360,BR,810)}{P(b3(5),b3(6),'É ADORAR',360,BR,810)}{P(b3(6),b3(7.85),'DEUS PRIMEIRO',290,BR,800)}
  <Em a={b3(8.1)-.3} b={b3(8.1)+.3}><Varre tc={b3(8.1)} sg={-1}/></Em>
  <Em a={73.07} b={75.41}><Horas/></Em>
  <Em a={75.41} b={80.08}><Verso/></Em>
  <Em a={b3(30)} b={HIT}><Conta/></Em>
  <Em a={HIT} b={99}><Final/></Em>
</AbsoluteFill>;
