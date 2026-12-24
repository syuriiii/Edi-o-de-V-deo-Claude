import React from 'react';
import {registerRoot,Composition,AbsoluteFill,Img,OffthreadVideo,Sequence,staticFile,useCurrentFrame,interpolate,Easing,delayRender,continueRender} from 'remotion';
import D from './dados.json';
const FPS=30,W=1080,HH=1920;
const AZ={noite:'#00172b',navy:'#002845',meio:'#003154',azul:'#005FA4',luz:'#4db5ff',gelo:'#B5D2EF'};
const wait=delayRender('fontes');
Promise.all([['Bebas','BebasNeue-Regular','400'],['Prompt','Prompt-Medium','500'],['Prompt','Prompt-SemiBold','600']].map(([n,f,w])=>new FontFace(n,`url(${staticFile('f/'+f+'.ttf')})`,{weight:w}).load().then(x=>(document as any).fonts.add(x)))).then(()=>continueRender(wait));
const out=Easing.bezier(.16,1,.3,1),io=Easing.bezier(.65,0,.35,1);
const ip=(f:number,a:number,b:number,x=0,y=1,e:any=out)=>interpolate(f,[a,b],[x,y],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:e});
const fr=(t:number)=>Math.round(t*FPS);
const sombra='0 3px 14px rgba(0,12,28,.55), 0 1px 3px rgba(0,12,28,.6)';

// letra a letra: sobe por trás de uma máscara e foca, bem suave
const Letras:React.FC<{t:string,f:number,size:number,cor?:string,passo?:number}>=({t,f,size,cor='#fff',passo=1.15})=>(
 <div style={{display:'flex',fontFamily:'Bebas',fontSize:size,lineHeight:.92,color:cor,whiteSpace:'pre',letterSpacing:size*.004}}>
  {[...t].map((c,i)=>{const p=ip(f,i*passo,i*passo+16);const b=(1-p)*9;return <span key={i} style={{display:'inline-block',transform:`translateY(${(1-p)*size*.42}px)`,opacity:p,filter:b>.4?`blur(${b}px)`:undefined,textShadow:'0 4px 22px rgba(0,12,28,.45)'}}>{c}</span>})}
 </div>);

// bloco diagramado da referência: TÍTULO | texto pequeno / linha de apoio
const larg=(t:string)=>[...t].reduce((s,c)=>s+(' .,!|I1'.includes(c)?.2:'MW'.includes(c)?.52:'?-'.includes(c)?.36:.4),0);
const Bloco:React.FC<{big:string,small:string[],sub?:string,f:number,fim:number,conta?:number}>=({big,small,sub,f,fim,conta})=>{
 const LIV=830; // área segura do Instagram: 125 px de cada lado
 const sm=Math.max(...small.map(x=>x.length))*19.4, livre=LIV-sm-56;
 const size=Math.min(168,livre/larg(big)); const empilha=size<112;
 const S=empilha?Math.min(158,LIV/larg(big)):size;
 const s=ip(f,fim-11,fim,0,1,io); const txt=conta?big.replace(String(conta),String(Math.round(ip(f,2,26,1,conta)))):big;
 const barra=ip(f,9,25), d=[14,18];
 // contraste de peso: 1ª linha média e azul-gelo, 2ª linha semibold branca
 const pq=<div>{small.map((l,i)=>{const p=ip(f,d[i],d[i]+17);return <div key={i} style={{overflow:'hidden',paddingBottom:3}}><div style={{fontFamily:'Prompt',fontWeight:i?600:500,fontSize:35,lineHeight:1.14,color:i?'#fff':AZ.gelo,transform:`translateX(${(1-p)*-46}px)`,opacity:p,textShadow:sombra,whiteSpace:'nowrap'}}>{l}</div></div>})}</div>;
 const linha=(h:number)=><div style={{width:6,borderRadius:3,height:h,background:AZ.luz,transform:`scaleY(${barra})`,flexShrink:0}}/>;
 const apoio=sub?<div style={{marginTop:4,opacity:ip(f,22,40)}}><Letras t={sub} f={f-20} size={50} cor={AZ.luz} passo={.6}/></div>:null;
 return <div style={{opacity:1-s,transform:`translateY(${-s*26}px)`,display:'flex',flexDirection:'column',alignItems:'flex-start'}}>
  {empilha?<><Letras t={txt} f={f} size={S}/><div style={{display:'flex',gap:18,marginTop:10,alignItems:'center',paddingLeft:4}}>{linha(72)}{pq}</div></>
  :<><div style={{display:'flex',alignItems:'center',gap:22}}><Letras t={txt} f={f} size={S}/>{linha(Math.min(S*.6,84))}{pq}</div>{apoio}</>}
 </div>};

const Grad:React.FC<{o:number}>=({o})=><AbsoluteFill style={{opacity:o,background:`linear-gradient(to top, ${AZ.navy}f5 0%, ${AZ.navy}cc 22%, ${AZ.meio}98 38%, ${AZ.azul}38 50%, transparent 60%)`}}/>;

// painel superior com a curva do horizonte da logo
const PH=850;
const arco=(y:number,k=62)=>`M0,0 H${W} V${y} Q${W/2},${y-k*2} 0,${y} Z`;
const linhaArco=(y:number,k=62)=>`M-10,${y+2} Q${W/2},${y-k*2} ${W+10},${y+2} Q${W/2},${y-k*2+17} -10,${y+2} Z`;
const Painel:React.FC<{f:number,fim:number,children:any,id:string}>=({f,fim,children,id})=>{
 const e=ip(f,0,20,0,1,io)*(1-ip(f,fim-14,fim,0,1,io)); const y=-90+e*(PH+90);
 return <AbsoluteFill><div style={{position:'absolute',inset:0,clipPath:`path('${arco(Math.max(1,y))}')`,background:AZ.noite}}>{children}</div>
 <svg width={W} height={HH} style={{position:'absolute'}}><defs><linearGradient id={id}><stop offset="0" stopColor={AZ.luz} stopOpacity=".2"/><stop offset=".5" stopColor="#fff"/><stop offset="1" stopColor={AZ.luz} stopOpacity=".2"/></linearGradient></defs><path d={linhaArco(y)} fill={`url(#${id})`}/></svg></AbsoluteFill>};
const pe=(f:number,fim:number)=>ip(f,0,20,0,1,io)*(1-ip(f,fim-14,fim,0,1,io));

const Serie:React.FC<{h:any,f:number,fim:number}>=({h,f,fim})=>{
 const n=h.imgs.length-1, ini=20, passo=Math.max(15,(fim-ini-16)/n);
 return <><Painel f={f} fim={fim} id={'g'+Math.round(h.a*30)}>
   <Img src={staticFile(h.imgs[0])} style={{position:'absolute',left:h.xArte||'50%',top:0,height:PH,transform:`translate(-50%,${h.dyArte||0}px) scale(${1.04+f*.0011})`,transformOrigin:'50% 40%'}}/>
   <AbsoluteFill style={{height:PH,background:`linear-gradient(to top, ${AZ.noite} 6%, ${AZ.noite}c8 30%, ${AZ.navy}30 62%, transparent)`}}/>
   {/* cenas dos episódios em película */}
   {h.imgs.slice(1).map((im:string,i:number)=>{const p=ip(f,ini-8+i*5,ini+18+i*5);const x=70+i*330-f*.55;return <div key={i} style={{position:'absolute',left:x,top:388,width:314,height:177,borderRadius:14,overflow:'hidden',opacity:p,transform:`translateY(${(1-p)*90}px)`,boxShadow:'0 14px 34px rgba(0,8,20,.6)',border:'2px solid rgba(181,210,239,.35)'}}><Img src={staticFile(im)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${1.06+f*.0008})`}}/></div>})}
  </Painel>
  <div style={{position:'absolute',top:PH-268,left:0,right:0,height:170,display:'flex',alignItems:'center',justifyContent:'center'}}><SerieTit h={h} f={f-9} fim={fim-9}/></div></>};
const SerieTit:React.FC<{h:any,f:number,fim:number}>=({h,f,fim})=>{const sm=Math.max(...h.small.map((x:string)=>x.length))*15.8;const S=Math.min(112,(830-sm-56)/larg(h.big));const s=ip(f,fim-13,fim-3,0,1,io);
 return <div style={{display:'flex',alignItems:'center',gap:22,opacity:1-s}}><Letras t={h.big} f={f} size={S} passo={.9}/><div style={{width:6,height:62,borderRadius:3,background:AZ.luz,transform:`scaleY(${ip(f,8,24)})`}}/><div>{h.small.map((l:string,i:number)=><div key={i} style={{fontFamily:'Prompt',fontWeight:i?600:500,fontSize:28,lineHeight:1.18,color:i?'#fff':AZ.gelo,opacity:ip(f,13+i*4,29+i*4),transform:`translateX(${ip(f,13+i*4,29+i*4,-34,0)}px)`,whiteSpace:'nowrap'}}>{l}</div>)}</div></div>};

// parede de capas em perspectiva
// capas da parede e da fita: [{img:'img/p0.jpg',pos:'78% 50%'}] (pos = parte da arte que aparece)
const CAPAS=(D as any).capas as {img:string,pos?:string}[];
const Parede:React.FC<{f:number,cols?:number,w?:number,alt?:number}>=({f,cols=5,w=290})=>(
 <div style={{position:'absolute',left:'50%',top:'50%',transform:`translate(-50%,-50%) perspective(1500px) rotateX(24deg) rotateZ(-13deg) scale(${1.12+f*.0009})`,display:'flex',gap:22}}>
 {Array.from({length:cols}).map((_,c)=><div key={c} style={{display:'flex',flexDirection:'column',gap:22,transform:`translateY(${(c%2?-1:1)*(f*1.5-60)}px)`}}>{Array.from({length:6}).map((_,r)=>{const im=CAPAS[(r*cols+c*5+r)%CAPAS.length];return <Img key={r} src={staticFile(im.img)} style={{width:w,height:w*1.47,objectFit:'cover',objectPosition:im.pos||'50% 50%',borderRadius:16}}/>})}</div>)}</div>);

const Logo:React.FC<{f:number,w:number}>=({f,w})=>{const h=w*334/1700,p=ip(f,0,26,0,1,io),q=ip(f,8,30);
 return <div style={{position:'relative',width:w,height:h}}><div style={{position:'absolute',inset:'-20px -20px',padding:20,clipPath:`inset(0 ${50-50*p}% 0 ${50-50*p}%)`}}><Img src={staticFile('img/logo.png')} style={{width:w,transform:`translateY(${(1-q)*26}px)`}}/></div>
 <div style={{position:'absolute',top:h*.68,left:`${50-50*p}%`,width:`${100*p}%`,height:3,background:`linear-gradient(90deg,transparent,${AZ.luz},transparent)`,opacity:1-ip(f,24,42),filter:'blur(1px)'}}/></div>};

const Vinheta:React.FC<{n:number,final?:boolean}>=({n,final})=>{const f=useCurrentFrame();const o=final?1:1;
 return <AbsoluteFill style={{background:AZ.noite,overflow:'hidden',opacity:o}}><Parede f={f+(final?40:0)}/>
 <AbsoluteFill style={{background:final?`radial-gradient(ellipse at 50% 46%, ${AZ.navy}f4 0%, ${AZ.noite}ee 45%, ${AZ.noite}c4 100%)`:`radial-gradient(ellipse at 50% 50%, ${AZ.navy}ec 0%, ${AZ.navy}c8 38%, ${AZ.azul}66 100%)`}}/>
 <AbsoluteFill style={{alignItems:'center',justifyContent:'center'}}><Logo f={f-(final?10:7)} w={final?800:760}/>
 <div style={{marginTop:46,fontFamily:'Prompt',fontWeight:500,fontSize:final?52:46,color:'#fff',display:'flex',gap:14}}>{['Conteúdo','que','faz','bem.'].map((t,i)=><span key={i} style={{color:i>1?AZ.luz:'#fff',opacity:ip(f,26+i*4,44+i*4),transform:`translateY(${ip(f,26+i*4,44+i*4,24,0)}px)`,display:'inline-block'}}>{t}</span>)}</div>
 {final?<div style={{marginTop:92,opacity:ip(f,52,70),transform:`translateY(${ip(f,52,74,36,0)}px)`,display:'flex',flexDirection:'column',alignItems:'center',gap:20}}>
   <div style={{background:'#0063ab',borderRadius:60,padding:'22px 54px',fontFamily:'Prompt',fontWeight:600,fontSize:48,color:'#fff',boxShadow:`0 0 ${40+14*Math.sin(f/9)}px ${AZ.luz}55`}}>univervideo.com</div>
   <div style={{fontFamily:'Prompt',fontWeight:500,fontSize:36,color:AZ.gelo,opacity:ip(f,66,86)}}>Acesse e crie sua conta gratuita</div></div>:null}
 </AbsoluteFill></AbsoluteFill>};

const Fita:React.FC<{f:number,fim:number}>=({f,fim})=>{const e=pe(f,fim);
 return <AbsoluteFill><AbsoluteFill style={{opacity:e,background:`linear-gradient(to bottom, ${AZ.navy}f2 0%, ${AZ.navy}c0 22%, transparent 36%)`}}/>
 <div style={{position:'absolute',top:120,left:0,right:0,display:'flex',justifyContent:'center',opacity:1-ip(f,fim-14,fim-3,0,1,io)}}><Logo f={f} w={470}/></div>
 <div style={{position:'absolute',top:262,left:0,width:W,height:330,perspective:900,transform:`translateY(${(1-e)*-90}px)`,opacity:e}}>{[...CAPAS,...CAPAS].map((c,i)=>{const x=i*196-f*2.4-40,u=(x+90-W/2)/(W/2);return x>-200&&x<W+20?<Img key={i} src={staticFile(c.img)} style={{position:'absolute',left:x,top:14+u*u*30,width:180,height:264,objectFit:'cover',objectPosition:c.pos||'50% 50%',borderRadius:12,boxShadow:'0 12px 28px rgba(0,8,20,.55)',transform:`rotateY(${-u*30}deg)`}}/>:null})}</div></AbsoluteFill>};

const Site:React.FC<{h:any,f:number,fim:number}>=({h,f,fim})=>{const url='univervideo.com',d=fr(h.dig-h.a);const n=Math.max(0,Math.min(url.length,Math.floor((f-d)/1.6)));const p=ip(f,16,36);const s=ip(f,fim-13,fim-2,0,1,io);
 return <><Painel f={f} fim={fim} id="site"><Sequence from={0} layout="none">{(D as any).mesa?<Mesa a={h.a}/>:<Parede f={f} w={230} cols={6}/>}</Sequence><AbsoluteFill style={{height:PH,background:`linear-gradient(to top, ${AZ.noite}f0 8%, ${AZ.noite}70 34%, transparent 56%)`}}/></Painel>
 <div style={{position:'absolute',top:PH-205,left:0,right:0,display:'flex',justifyContent:'center',opacity:p*(1-s),transform:`translateY(${(1-p)*50}px)`}}><div style={{width:760,height:104,borderRadius:60,background:'#fff',display:'flex',alignItems:'center',padding:'0 40px',gap:22,boxShadow:'0 18px 44px rgba(0,8,20,.5)'}}>
 <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke={AZ.azul} strokeWidth="2.6" strokeLinecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
 <div style={{fontFamily:'Prompt',fontWeight:600,fontSize:52,color:AZ.navy}}>{url.slice(0,n)}<span style={{opacity:Math.floor(f/8)%2||f<d?1:.0,color:AZ.luz,fontWeight:500}}>|</span></div></div></div></>};
const Mesa:React.FC<{a:number}>=()=><OffthreadVideo muted playbackRate={.8} src={staticFile('mesa.mp4')} style={{position:'absolute',top:-330,left:0,width:W}}/>;

const Posters:React.FC<{h:any,f:number,fim:number}>=({h,f,fim})=><><Painel f={f} fim={fim} id="post"><div style={{position:'absolute',inset:0,height:PH,overflow:'hidden'}}><Parede f={f} w={230} cols={6}/></div><AbsoluteFill style={{height:PH,background:`linear-gradient(to top, ${AZ.noite} 8%, ${AZ.noite}c0 32%, ${AZ.azul}30 70%)`}}/></Painel>
 <div style={{position:'absolute',top:PH-268,left:0,right:0,height:170,display:'flex',alignItems:'center',justifyContent:'center'}}><SerieTit h={h} f={f-7} fim={fim-7}/></div></>;

const Legenda:React.FC=()=>{const f=useCurrentFrame(),t=f/FPS;const b:any=(D.blocos as any[]).find(b=>t>=b.ini-.06&&t<b.fim-.06);if(!b)return null;
 if((D.H as any[]).some(h=>h.hide&&b.ini<h.b-.2&&b.fim>h.a+.35))return null;
 return <div style={{position:'absolute',left:125,right:125,top:1345,height:180,display:'flex',alignItems:'center',justifyContent:'center'}}><div style={{textAlign:'center',fontFamily:'Prompt',fontWeight:600,fontSize:50,lineHeight:1.22,color:'#fff',textShadow:sombra,textWrap:'balance' as any}}>
 {b.ws.map((w:any,i:number)=>{const p=ip(f,fr(w.t)-3,fr(w.t)+5);return <React.Fragment key={i}><span style={{display:'inline-block',opacity:p,transform:`translateY(${(1-p)*12}px)`}}>{w.w}</span>{' '}</React.Fragment>})}</div></div>};

// transição: três horizontes varrem a tela
const Trans:React.FC=()=>{const f=useCurrentFrame()-13;const cam=(d:number,cor:string,i:number)=>{const a=ip(f,-10+d,2+d*.4,HH+260,-20,io),z=ip(f,4+(2-i)*2.2,19+(2-i)*2,0,1,io);
 const top=a-z*0,bot=HH+40-z*(HH+360);return <path key={i} d={`M0,${top} Q${W/2},${top-230} ${W},${top} V${Math.max(top,bot)} Q${W/2},${Math.max(top,bot)-230*Math.min(1,z*4)} 0,${Math.max(top,bot)} Z`} fill={cor}/>};
 return <AbsoluteFill><svg width={W} height={HH}>{cam(0,AZ.luz,2)}{cam(2,AZ.azul,1)}{cam(4,AZ.navy,0)}</svg></AbsoluteFill>};

const Video:React.FC=()=>{const f=useCurrentFrame();const S=D.segs as any[];let i=0;while(i<S.length-1&&f>=S[i+1].t0)i++;const s=S[i],k=(f-s.t0)/s.nf;const t=f/FPS;
 const H=(D.H as any[]).filter(h=>t>=h.a-.02&&t<h.b+.02);
 const pn=(D.H as any[]).find(h=>['serie','site','posters'].includes(h.tipo)&&f>=fr(h.a)&&f<fr(h.b)); const e=pn?pe(f-fr(pn.a),pn.hold?9999:fr(pn.b)-fr(pn.a)):0;
 const zoom=(i%2?1.045-.045*k:1+.045*k);
 const g:number=(D.H as any[]).reduce((m,h)=>Math.max(m,h.tipo==='titulo'?ip(f,fr(h.a)-6,fr(h.a)+12,0,1,io)*(1-ip(f,fr(h.b)-10,fr(h.b)+4,0,1,io)):0),0);
 return <AbsoluteFill style={{background:AZ.noite}}>
 <OffthreadVideo muted src={staticFile('base.mp4')} style={{width:W,height:HH,transform:`translateY(${e*s.dy}px) scale(${zoom+g*.055})`,transformOrigin:'50% 36%'}}/>
 <AbsoluteFill style={{background:'linear-gradient(to top, rgba(0,16,34,.62) 0%, rgba(0,16,34,.38) 24%, transparent 42%)'}}/>
 <Grad o={g}/>
 {H.map((h,j)=>{const ff=f-fr(h.a),fim=fr(h.b)-fr(h.a);return <AbsoluteFill key={h.a}>{h.tipo==='titulo'?<div style={{position:'absolute',top:1050,height:270,left:0,right:0,display:'flex',alignItems:'center',justifyContent:'center'}}><Bloco {...h} f={ff} fim={fim}/></div>:h.tipo==='serie'?<Serie h={h} f={ff} fim={fim}/>:h.tipo==='fita'?<Fita f={ff} fim={fim}/>:h.tipo==='site'?<Sequence from={fr(h.a)} layout="none">{ff<fim&&<Site h={h} f={ff} fim={9999}/>}</Sequence>:<Posters h={h} f={ff} fim={fim}/>}</AbsoluteFill>})}
 <Legenda/>
 {S.map((x,j)=>x.sec==='vinheta'||x.sec==='fim'?<Sequence key={j} from={x.t0} durationInFrames={x.nf}><Vinheta n={x.nf} final={x.sec==='fim'}/></Sequence>:null)}
 {(D.trans as number[]).map(t=><Sequence key={t} from={t-13} durationInFrames={38}><Trans/></Sequence>)}
 </AbsoluteFill>};
registerRoot(()=><Composition id="V" component={Video} width={W} height={HH} fps={FPS} durationInFrames={D.total}/>);
