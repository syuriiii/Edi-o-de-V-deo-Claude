import React,{useLayoutEffect,useRef} from 'react';
import {AbsoluteFill,Img,OffthreadVideo,staticFile,useCurrentFrame,interpolate,continueRender,delayRender} from 'remotion';
export const C={noite:'#140B33',roxo:'#3A1D8A',violeta:'#6B2BD9',magenta:'#F0298B',laranja:'#FF7A1A',sol:'#FFD21F',ciano:'#22D3E6',creme:'#FFF0D9',verm:'#E0202E',navy:'#14224F',lima:'#B9E02B'};
export const FPS=30,BATIDA=FPS*60/115; export const b=(n:number)=>Math.round(n*BATIDA);
export const passo=(f:number,n=2)=>Math.floor(f/n)*n;
export const it=(f:number,a:number[],c:number[])=>interpolate(f,a,c,{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
export const sai=(x:number)=>1-Math.pow(1-x,3);
export const quica=(x:number)=>{const s=1.9;x=x-1;return x*x*((s+1)*x+s)+1};
const fontes:[string,string][]=[['Chango','chango'],['Jersey','jersey-10'],['Marca','permanent-marker']];
if(typeof document!=='undefined'){const h=delayRender('fontes');Promise.all(fontes.map(([n,a])=>new FontFace(n,`url(${staticFile(`fonts/${a}-latin-400-normal.woff2`)})`).load().then(x=>(document.fonts as any).add(x)))).then(()=>continueRender(h))}
export const rnd=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const B4=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];export const bayer=(x:number,y:number)=>(B4[(y&3)*4+(x&3)]+.5)/16;
type D=(c:CanvasRenderingContext2D,w:number,h:number)=>void;
// Tela em baixa resolução ampliada sem suavizar: pixel de verdade
export const Pix:React.FC<{w?:number;h?:number;esc?:number;draw:D;style?:React.CSSProperties}>=({w=480,h=270,esc=4,draw,style})=>{const r=useRef<HTMLCanvasElement>(null);
 useLayoutEffect(()=>{const c=r.current!.getContext('2d')!;c.clearRect(0,0,w,h);c.imageSmoothingEnabled=false;draw(c,w,h)});
 return <canvas ref={r} width={w} height={h} style={{position:'absolute',left:0,top:0,width:w*esc,height:h*esc,imageRendering:'pixelated',...style}}/>};
const cache:Record<string,HTMLCanvasElement>={};
export const ceu=(c:CanvasRenderingContext2D,cores:string[],y0:number,y1:number,w=480)=>{const k=cores.join()+y0+y1+w;if(!cache[k]){const o=document.createElement('canvas');o.width=w;o.height=y1-y0;const x=o.getContext('2d')!;for(let j=0;j<y1-y0;j++){const t=j/(y1-y0)*(cores.length-1),i=Math.floor(t),fr=t-i;for(let q=0;q<w;q++){x.fillStyle=cores[Math.min(cores.length-1,i+(fr>bayer(q,j)?1:0))];x.fillRect(q,j,1,1)}}cache[k]=o}c.drawImage(cache[k],0,y0)};
export const linha=(c:CanvasRenderingContext2D,x0:number,y0:number,x1:number,y1:number)=>{const n=Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0)))||1;for(let i=0;i<=n;i++)c.fillRect(Math.round(x0+(x1-x0)*i/n),Math.round(y0+(y1-y0)*i/n),1,1)};
export const grade=(c:CanvasRenderingContext2D,f:number,hor:number,cor:string,w=480,h=270)=>{c.fillStyle=cor;for(let i=-16;i<=16;i++)linha(c,w/2+i*9,hor,w/2+i*62,h);for(let k=0;k<14;k++){const z=(k+1-((f/9)%1));if(z<=.05)continue;const y=hor+(h-hor)*1.15/z;if(y<h)c.fillRect(0,Math.round(y),w,1)}};
export const Cenario:React.FC<{cores?:string[];chao?:string;linhaCor?:string;hor?:number;sol?:string[]}>=({cores=[C.noite,C.noite,'#2A1466',C.violeta,C.magenta],chao='#1D0F4A',linhaCor=C.magenta,hor=168,sol})=>{const f=passo(useCurrentFrame());return <Pix draw={(c,w,h)=>{ceu(c,cores,0,hor);
 for(let i=0;i<70;i++){const l=(f/6+i*3)%14;c.fillStyle=l<2?C.creme:i%5?'#7B55D9':C.ciano;const s=l<1&&i%4==0?2:1;c.fillRect(Math.floor(rnd(i)*w),Math.floor(rnd(i+99)*hor*.8),s,s)}
 if(sol)for(let y=-46;y<46;y++){const r=Math.sqrt(46*46-y*y),faixa=y>2&&((y+Math.floor(f/4))%9)<(y/9);if(faixa||hor-14+y>hor)continue;for(let x=-Math.floor(r);x<r;x++){c.fillStyle=(y+46)/92>bayer(x&3,y&3)?sol[1]:sol[0];c.fillRect(w/2+x,hor-14+y,1,1)}}
 c.fillStyle=chao;c.fillRect(0,hor,w,h-hor);grade(c,f,hor,linhaCor)}}/>};
// Acabamento por cima de tudo: papel, riscos, linhas de tubo e canto em retícula
export const Acabamento:React.FC=()=>{const f=useCurrentFrame(),g=Math.floor(f/3)%3;return <AbsoluteFill style={{pointerEvents:'none'}}>
 <Img src={staticFile(`tex/grao${g}.png`)} style={{position:'absolute',width:1920,height:1080,mixBlendMode:'overlay',opacity:.42}}/>
 <Img src={staticFile('tex/riscos.png')} style={{position:'absolute',width:1920,height:1080,opacity:.55,transform:`scale(${g%2?-1:1},${g==2?-1:1})`}}/>
 <AbsoluteFill style={{background:'repeating-linear-gradient(0deg,rgba(10,4,40,.20) 0 2px,transparent 2px 4px)'}}/>
 <Pix draw={(c,w,h)=>{const k='vin';if(!cache[k]){const o=document.createElement('canvas');o.width=w;o.height=h;const x=o.getContext('2d')!;x.fillStyle=C.noite;for(let j=0;j<h;j++)for(let q=0;q<w;q++){const d=Math.hypot((q-w/2)/(w/2),(j-h/2)/(h/2));if((d-1.27)*3>bayer(q,j))x.fillRect(q,j,1,1)}cache[k]=o}c.drawImage(cache[k],0,0)}} style={{opacity:.75}}/></AbsoluteFill>};
// Letreiro de blocos
const G:Record<string,string>={R:'111110110011110011111110111100110110110011',E:'111111110000110000111110110000110000111111',T:'111111111111001100001100001100001100001100',O:'011110110011110011110011110011110011011110',F:'111111111111110000111110110000110000110000',J:'001111001111000110000110110110110110011100',U:'110011110011110011110011110011111111011110',' ':'0'.repeat(42)};
export const Blocos:React.FC<{txt:string;x:number;y:number;cel:number;ini:number;cores:[string,string,string,string];vel?:number}>=({txt,x,y,cel,ini,cores,vel=.45})=>{const f=passo(useCurrentFrame())-ini;
 return <Pix w={1920} h={1080} esc={1} draw={c=>{const L:[number,number,number,number][]=[];let n=0;[...txt].forEach((ch,ci)=>{const g=G[ch]||'';for(let r=6;r>=0;r--)for(let q=0;q<6;q++)if(g[r*6+q]=='1')L.push([ci*7+q,r,(ci*9+(6-r)*3+rnd(n)*5)*vel,n++])});
  const P=L.map(([q,r,t,i])=>{const p=it(f,[t,t+6],[0,1]);return{px:x+q*cel,py:y+r*cel-(1-p*p)*900,p,i,r}}).filter(o=>o.p>0);
  for(let e=16;e>0;e-=2){c.fillStyle=e>12?C.noite:cores[3];P.forEach(o=>c.fillRect(o.px+e-1,o.py+e-1,cel+2,cel+2))}
  c.fillStyle=C.noite;P.forEach(o=>c.fillRect(o.px-5,o.py-5,cel+10,cel+10));
  P.forEach(o=>{const s=cel,e=Math.max(3,Math.round(s*.13));c.fillStyle=o.r<2?cores[0]:o.r<5?cores[1]:cores[2];c.fillRect(o.px,o.py,s,s);
   c.fillStyle='rgba(255,255,255,.62)';c.fillRect(o.px,o.py,s,e);c.fillRect(o.px,o.py,e,s);c.fillStyle='rgba(120,30,20,.38)';c.fillRect(o.px,o.py+s-e,s,e);c.fillRect(o.px+s-e,o.py,e,s);
   for(let k=0;k<4;k++){c.fillStyle=k%2?'rgba(120,40,10,.35)':'rgba(255,255,230,.5)';c.fillRect(o.px+e+rnd(o.i*7+k)*(s-3*e),o.py+e+rnd(o.i*5+k+3)*(s-3*e),e*(k?.8:2),e*.8)}});
 }}/>};
// Palavra forte: contorno creme, extrusão dura e retícula por dentro
export const Forte:React.FC<{txt:string;tam:number;tex?:string;ext?:string;prof?:number;contorno?:string;ini?:number;vel?:number;style?:React.CSSProperties}>=({txt,tam,tex='ret_fogo',ext=C.verm,prof=9,contorno=C.creme,ini=0,vel=1.3,style})=>{const f=passo(useCurrentFrame())-ini,sw=tam*.13;
 const base:React.CSSProperties={gridArea:'1/1',fontFamily:'Chango',fontSize:tam,lineHeight:1,whiteSpace:'pre',letterSpacing:'-.01em',paintOrder:'stroke',WebkitTextStrokeLinejoin:'round'} as any;
 const letras=(s:React.CSSProperties)=>[...txt].map((ch,i)=>{const p=it(f,[i*vel,i*vel+5],[0,1]);return <span key={i} style={{display:'inline-block',whiteSpace:'pre',transform:`translateY(${(1-quica(p))*-.55*tam}px) scale(${p?1+(1-p)*.5:0})`,...s}}>{ch}</span>});
 return <div style={{display:'grid',...style}}>
  {Array.from({length:prof},(_,k)=>prof-k).map(k=><div key={k} style={{...base,transform:`translate(${k*tam*.012}px,${k*tam*.014}px)`}}>{letras({color:k>prof-2?C.noite:ext,WebkitTextStroke:`${sw+(k>prof-2?6:0)}px ${k>prof-2?C.noite:ext}`})}</div>)}
  <div style={base}>{letras({color:contorno,WebkitTextStroke:`${sw}px ${contorno}`})}</div>
  <div style={base}>{letras({color:'transparent',backgroundImage:`url(${staticFile(`tex/${tex}.png`)})`,backgroundSize:`auto ${tam}px`,WebkitBackgroundClip:'text'})}</div></div>};
export const Px:React.FC<{children:React.ReactNode;tam?:number;cor?:string;style?:React.CSSProperties}>=({children,tam=56,cor=C.creme,style})=><div style={{fontFamily:'Jersey',fontSize:tam,lineHeight:.86,color:cor,letterSpacing:'.03em',whiteSpace:'nowrap',...style}}>{children}</div>;
export const digita=(t:string,f:number,v=1)=>t.slice(0,Math.max(0,Math.floor(f/v)));
export const Marca:React.FC<{children:React.ReactNode;tam?:number;cor?:string;style?:React.CSSProperties}>=({children,tam=60,cor=C.sol,style})=><div style={{fontFamily:'Marca',fontSize:tam,color:cor,whiteSpace:'nowrap',lineHeight:1,...style}}>{children}</div>;
export const Obj:React.FC<{n:string;x:number;y:number;l:number;rot?:number;ini?:number;de?:[number,number];fase?:number;vira?:boolean}>=({n,vira,x,y,l,rot=0,ini=0,de=[0,900],fase=0})=>{const f=passo(useCurrentFrame()),p=quica(it(f-ini,[0,12],[0,1])),o=Math.sin((f+fase*20)/16);
 return <Img src={staticFile(`obj/${n}.png`)} style={{position:'absolute',left:x,top:y,width:l,transform:`translate(${(1-p)*de[0]}px,${(1-p)*de[1]+o*9}px) rotate(${rot+o*2+(1-p)*50}deg) scaleX(${vira?-1:1})`,filter:`drop-shadow(5px 0 0 ${C.creme}) drop-shadow(-5px 0 0 ${C.creme}) drop-shadow(0 5px 0 ${C.creme}) drop-shadow(0 -5px 0 ${C.creme}) drop-shadow(14px 16px 0 ${C.noite})`}}/>};
export const Midia:React.FC<{src:string;style?:React.CSSProperties}>=({src,style})=>{const s:React.CSSProperties={width:'100%',height:'100%',objectFit:'cover',filter:'contrast(1.08) saturate(1.18)',...style};return src.endsWith('mp4')?<OffthreadVideo muted src={staticFile(src)} style={s}/>:<Img src={staticFile(src)} style={s}/>};
export const Linhas:React.FC=()=><><AbsoluteFill style={{background:'repeating-linear-gradient(0deg,rgba(8,2,40,.30) 0 2px,transparent 2px 5px)'}}/><AbsoluteFill style={{boxShadow:'inset 0 0 90px rgba(10,2,40,.65)'}}/></>;
// Janela de computador antigo
export const Janela:React.FC<{x:number;y:number;w:number;h:number;titulo:string;cor?:string;ini?:number;rot?:number;children:React.ReactNode}>=({x,y,w,h,titulo,cor=C.violeta,ini=0,rot=0,children})=>{const f=useCurrentFrame()-ini;if(f<0)return null;const e=[.12,.45,.8,1.05,1][Math.min(4,Math.floor(f/2))];
 return <div style={{position:'absolute',left:x,top:y,width:w,height:h,transform:`rotate(${rot}deg) scale(${e},${Math.min(1.03,e*1.02)})`,background:C.creme,border:`5px solid ${C.noite}`,boxShadow:`14px 14px 0 ${C.noite}, inset 5px 5px 0 #fff, inset -5px -5px 0 #C9A9B9`,padding:12,boxSizing:'border-box',display:'flex',flexDirection:'column',gap:8}}>
  <div style={{height:50,flex:'none',background:cor,border:`4px solid ${C.noite}`,display:'flex',alignItems:'center',padding:'0 10px',justifyContent:'space-between'}}><Px tam={44} cor={cor==C.sol||cor==C.lima||cor==C.ciano||cor==C.creme||cor==C.laranja?C.noite:C.creme}>{titulo}</Px><div style={{display:'flex',gap:6}}>{['_','□','×'].map((s,i)=><div key={i} style={{width:30,height:30,background:C.creme,border:`4px solid ${C.noite}`,position:'relative'}}>{i==0?<i style={{position:'absolute',left:4,right:4,bottom:3,height:5,background:C.noite}}/>:i==1?<i style={{position:'absolute',inset:4,border:`4px solid ${C.noite}`}}/>:<><i style={{position:'absolute',left:9,top:-1,width:4,height:24,background:C.noite,transform:'rotate(45deg)'}}/><i style={{position:'absolute',left:9,top:-1,width:4,height:24,background:C.noite,transform:'rotate(-45deg)'}}/></>}</div>)}</div></div>
  <div style={{flex:1,position:'relative',overflow:'hidden',border:`4px solid ${C.noite}`,background:C.noite}}>{children}<Linhas/></div></div>};
export const Chiado:React.FC<{op?:number}>=({op=1})=>{const f=useCurrentFrame();return <Pix w={320} h={180} esc={6} draw={(c,w,h)=>{for(let y=0;y<h;y++){const k=rnd(y*.7+f*3)>.93;for(let x=0;x<w;x+=1+Math.floor(rnd(x+y*w+f)*3)){const r=rnd(x*3.1+y*77.7+f*13.3);c.fillStyle=k?C.creme:r>.66?C.creme:r>.4?C.violeta:C.noite;c.fillRect(x,y,2,1)}}}} style={{opacity:op}}/>};
// TV: tela em 325..1208 x 357..1037 de 1752x1314
export const TV:React.FC<{x:number;y:number;esc:number;rot?:number;canal?:string;children:React.ReactNode;trocas?:number[]}>=({x,y,esc,rot=0,canal,children,trocas=[0]})=>{const f=useCurrentFrame(),d=Math.min(...trocas.map(t=>f>=t?f-t:99));return <div style={{position:'absolute',left:x,top:y,width:1752,height:1314,transformOrigin:'766px 697px',transform:`scale(${esc}) rotate(${rot}deg)`}}>
 <div style={{position:'absolute',left:300,top:335,width:932,height:725,overflow:'hidden',background:C.noite}}><AbsoluteFill style={{transform:`translateX(${d<9?(rnd(f)-.5)*50:0}px)`}}>{children}</AbsoluteFill><Linhas/>{d<6&&<Chiado op={d<4?1:.5}/>}{canal&&<Px tam={74} cor={C.lima} style={{position:'absolute',left:70,top:62,textShadow:`4px 4px 0 ${C.noite}`}}>{canal}</Px>}
 <div style={{position:'absolute',left:60,top:-40,width:260,height:900,background:'rgba(255,255,255,.07)',transform:'rotate(18deg)'}}/></div>
 <Img src={staticFile('obj/tv.png')} style={{position:'absolute',inset:0,width:1752,height:1314}}/></div>};
// Passagens. meio = quadro do corte
export const Passagem:React.FC<{tipo:'mosaico'|'tetris'|'chiado'|'circulo';meio:number;cores?:string[];meia?:number}>=({tipo,meio,cores=[C.magenta,C.violeta,C.sol],meia=9})=>{const f=useCurrentFrame()-meio;if(f<-meia||f>meia)return null;
 if(tipo=='chiado')return Math.abs(f)>4?null:<Chiado op={Math.abs(f)>3?.6:1}/>;
 const p=1-Math.abs(f)/meia,ent=f<=0;
 return <Pix draw={(c,w,h)=>{const q=15;for(let y=0;y<h/q;y++)for(let x=0;x<w/q;x++){let t:number;if(tipo=='mosaico')t=rnd(x*13+y*7)*.55+(ent?x:32-x)/32*.35;else if(tipo=='circulo')t=Math.hypot(x-15.5,y-8.5)/18*.9*(ent?1:1);else t=(ent?18-y:y)/18*.6+rnd(Math.floor(x/2)*5+Math.floor(y/2)*3)*.3;
  if(tipo=='circulo'?(1-t)*.92<p*1.02:t<p){const k=Math.floor(rnd(tipo=='tetris'?Math.floor(x/2)*3+Math.floor(y/2)*11:x*3+y*11)*cores.length);c.fillStyle=cores[k];c.fillRect(x*q,y*q,q,q);if(tipo!='circulo'){c.fillStyle='rgba(255,255,255,.45)';c.fillRect(x*q,y*q,q,2);c.fillRect(x*q,y*q,2,q);c.fillStyle='rgba(20,11,51,.4)';c.fillRect(x*q,y*q+q-2,q,2);c.fillRect(x*q+q-2,y*q,2,q)}}}}}/>};
// Logo oficial da FJU em blocos: a silhueta é sempre a do arquivo, nunca redesenhada
const LG:Record<string,HTMLImageElement>={};
if(typeof document!=='undefined'){const h=delayRender('logo');Promise.all(['face','magenta','vinho','noite','fju'].map(n=>new Promise<void>((ok,er)=>{const i=new Image();i.onload=()=>{LG[n]=i;ok()};i.onerror=er;i.src=staticFile(`logo/${n}.png`)}))).then(()=>continueRender(h))}
export const LogoFJU:React.FC<{x:number;y:number;l:number;ini:number;vel?:number}>=({x,y,l,ini,vel=.45})=>{const f=passo(useCurrentFrame())-ini;return <Pix w={1920} h={1080} esc={1} draw={c=>{if(f<0)return;const W=1062,H=388,k=64,e=l/W;c.imageSmoothingEnabled=true;
 const T:[number,number,number][]=[];for(let j=0;j*k<H;j++)for(let i=0;i*k<W;i++){const t=(i*1.6+(6-j)*3.2+rnd(i*9+j)*6)*vel,p=it(f,[t,t+6],[0,1]);if(p>0)T.push([i*k,j*k,(1-p*p)*900])}
 const cam=(n:string,d:number)=>T.forEach(([a,b2,q])=>{const w=Math.min(k,W-a),h=Math.min(k,H-b2);c.drawImage(LG[n],a,b2,w,h,x+a*e+d,y+b2*e+d-q,w*e+.6,h*e+.6)});
 for(let d=20;d>14;d-=3)cam('noite',d);cam('noite',0);for(let d=14;d>0;d-=2)cam(d>8?'vinho':'magenta',d);cam('face',0)}}/>};
export const logoPix=(c:CanvasRenderingContext2D,x:number,y:number,w:number)=>{c.imageSmoothingEnabled=true;c.drawImage(LG.fju,x,y,w,w*194/531);c.imageSmoothingEnabled=false};
export const MarcaDagua:React.FC<{alto?:boolean}>=({alto})=><Img src={staticFile('logo/fju.png')} style={{position:'absolute',right:48,...(alto?{top:44}:{bottom:40}),width:170,opacity:.88,filter:`drop-shadow(4px 4px 0 ${C.noite})`}}/>;

// Cidade retrô em pixel: serra, prédios com janelas, ponte estaiada, nuvens riscadas e palmeiras. Ambienta a capa sem ícone nenhum.
const predios=(c:CanvasRenderingContext2D,sem:number,hor:number,alt:number,cor:string,luz:string[],f:number,dx:number,vao:number)=>{let x=-30-Math.floor(dx),i=0;while(x<500){const lg=12+Math.floor(rnd(i+sem)*17),meio=Math.abs(x+lg/2-240)/240,h=Math.round((8+rnd(i*3+sem)*alt)*(vao+(1-vao)*meio));c.fillStyle=cor;c.fillRect(x,hor-h,lg,h);if(rnd(i*7+sem)>.6)c.fillRect(x+Math.floor(lg/2),hor-h-7,1,7);if(rnd(i*5+sem)>.7)c.fillRect(x+3,hor-h-3,lg-6,3);
 for(let y=hor-h+3;y<hor-3;y+=4)for(let q=x+2;q<x+lg-2;q+=3){const r=rnd(q-x+y*31+i*97+sem);if(r>.52){c.fillStyle=luz[Math.floor(r*50)%luz.length];if(rnd(q*3+y+Math.floor(f/40)*.37+i)>.06)c.fillRect(q,y,1,2)}}x+=lg+(rnd(i*11+sem)>.6?2:0);i++}};
const palma=(c:CanvasRenderingContext2D,x:number,base:number,alt:number,inc:number,f:number,fase:number)=>{const v=Math.sin(f/26+fase)*1.6;let tx=x,ty=base;for(let k=0;k<=alt;k++){const u=k/alt;tx=x+inc*u*u+v*u*u;ty=base-k;const g=u<.12?4:u<.5?3:2;c.fillStyle='#0C0624';c.fillRect(Math.round(tx),Math.round(ty),g+1,1);if(k%5<2){c.fillStyle='#8E1F78';c.fillRect(Math.round(tx)+g,Math.round(ty),1,1)}}
 for(let i=0;i<11;i++){const a=-Math.PI*(-.06+i*.112),L=27+rnd(i+fase)*11;for(let k=0;k<=L;k++){const u=k/L,px=tx+1+Math.cos(a)*k*(1-.1*u)+v*u,py=ty+Math.sin(a)*k*.95+u*u*19;const fo=Math.round((1-Math.abs(u-.45)*1.5)*7);c.fillStyle='#0C0624';c.fillRect(Math.round(px),Math.round(py),2,2);if(k%2==0)c.fillRect(Math.round(px),Math.round(py),1,Math.max(1,fo));if(a<-1&&k%4==0){c.fillStyle='#C22B8C';c.fillRect(Math.round(px),Math.round(py)-1,2,1)}}}};
export const Cidade:React.FC<{ini?:number}>=({ini=0})=>{const f=passo(useCurrentFrame()),g=f-ini,s=(d:number)=>{const p=sai(it(g,[d,d+16],[0,1]));return Math.round((1-p)*120)};const hor=168;return <Pix draw={(c,w,h)=>{if(g<0)return;
 for(let k=0;k<11;k++){const y=78+k*8+Math.floor(rnd(k)*4),L=40+rnd(k+9)*90,x=((rnd(k+40)*620+f*(.05+rnd(k)*.07))%620)-90;c.fillStyle=k%3?'#F0298B':'#FF8A5B';for(let q=0;q<L;q++)if(bayer(Math.floor(x+q),y)<.75*Math.sin(q/L*Math.PI))c.fillRect(Math.floor(x+q),y,1,2)}
 c.save();c.beginPath();c.rect(0,0,w,hor);c.clip();
 c.translate(0,s(0));for(let x=0;x<w;x++){const y=Math.round(20+9*Math.sin(x/37)+6*Math.sin(x/13+2)+(Math.abs(x-240)/240)*12);c.fillStyle='#5A1D8C';c.fillRect(x,hor-y,1,y)}c.translate(0,-s(0));
 c.translate(0,s(5));predios(c,3,hor,58,'#3A1470',['#F0298B','#FF8A5B'],f,(f*.03)%9,.35);c.translate(0,-s(5));
 c.translate(0,s(10));predios(c,51,hor,44,'#1C0B4A',['#FFD21F','#FFF0D9','#22D3E6'],f,(f*.06)%7,.12);
 const px=388;c.fillStyle='#FFD21F';for(let k=0;k<62;k++){const d=Math.round((k-26)*.34);c.fillStyle=k%7<5?'#FFF0D9':'#F0298B';c.fillRect(px-d,hor-k,2,1);c.fillRect(px+d,hor-k,2,1)}for(let k=0;k<8;k++){c.fillStyle='#FFD21F';linha(c,px-12,hor-60+k*3,px-66+k*7,hor-5);linha(c,px+13,hor-60+k*3,px+67-k*7,hor-5)}c.fillStyle='#FFF0D9';c.fillRect(px-72,hor-5,146,2);c.translate(0,-s(10));c.restore();
 const e=s(14);palma(c,20-e,272,150,14,f,0);palma(c,-6-e,276,92,8,f,2);palma(c,456+e,272,158,-12,f,4);palma(c,486+e,276,98,-10,f,1)}}/>};
