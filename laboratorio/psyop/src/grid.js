import {W,H,cl,lerp,eo,ex,eio,back,rng,mk,font,seq,grao} from './util.js';
const B=60/122*4,b=B/4;export const DUR=8.6;
const P='#ECE8DF',K='#0D0D0E',A='#FF4314';const S=360,CX=3,CY=7;
const N={riso:150,rua:240,taxi:240,skate:240,tenis:192,duelo:216,danca:288,basq:216,ator:180};
let c,x,G=[],V={};
export async function init(){c=mk();x=c.getContext('2d');await font('T','Archivo-900.ttf');await font('m','JetBrainsMono-700.ttf');for(let i=0;i<6;i++)G.push(grao(i+1,95))}
// ---------- formas (célula 1x1, origem no centro)
const F={
 cheio(x,s,u,a,bg){},
 semi(x,s,u,a){x.rotate(Math.round(u.r)*Math.PI/2+(ex(u.f*1.6)-1)*Math.PI/2);x.fillStyle=a;x.beginPath();x.arc(-s/2,0,s/2,-Math.PI/2,Math.PI/2);x.fill();x.beginPath();x.arc(0,0,s/2,-Math.PI/2,Math.PI/2);x.fill()},
 quarto(x,s,u,a){x.rotate(u.r*Math.PI/2+(ex(u.f*1.6)-1)*Math.PI/2);x.fillStyle=a;x.beginPath();x.moveTo(-s/2,-s/2);x.arc(-s/2,-s/2,s,0,Math.PI/2);x.fill()},
 disco(x,s,u,a,bg){x.fillStyle=a;const k=.5+.5*back(u.f*1.7);x.beginPath();x.arc(0,0,s*.41*k,0,7);x.fill()},
 tri(x,s,u,a){x.rotate(u.r*Math.PI/2+(ex(u.f*1.6)-1)*Math.PI/2);x.fillStyle=a;x.beginPath();x.moveTo(-s/2,s/2);x.lineTo(0,-s/2);x.lineTo(s/2,s/2);x.fill()},
 sol(x,s,u,a){x.fillStyle=a;x.rotate(u.t*.9);const n=18;for(let i=0;i<n;i++){x.rotate(2*Math.PI/n);x.beginPath();x.moveTo(-s*.012,-s*.1);x.lineTo(-s*.034,-s*.45);x.lineTo(s*.034,-s*.45);x.lineTo(s*.012,-s*.1);x.fill()}},
 helice(x,s,u,a){x.fillStyle=a;x.rotate(-u.t*.7);for(let i=0;i<12;i++){x.rotate(Math.PI/6);x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(s*.16,-s*.22,s*.02,-s*.46);x.quadraticCurveTo(-s*.03,-s*.25,0,0);x.fill()}},
 aneis(x,s,u,a){x.strokeStyle=a;x.lineWidth=s*.028;x.beginPath();x.rect(-s/2,-s/2,s,s);x.clip();const p=(u.t/b/2)%1;for(let i=0;i<9;i++){const r=(i+p)*s*.0575;if(r>s*.46)continue;x.beginPath();x.arc(0,0,r,0,7);x.stroke()}},
 setas(x,s,u,a){x.beginPath();x.rect(-s/2,-s/2,s,s);x.clip();x.rotate(u.r*Math.PI/2);x.fillStyle=a;const w=s/4,p=((u.t/b)%1);for(let i=-1;i<5;i++){const X=-s/2+(i+ex(p*1.3))*w;x.beginPath();x.moveTo(X,-s/2);x.lineTo(X+w,0);x.lineTo(X,s/2);x.fill()}},
 xadrez(x,s,u,a){x.fillStyle=a;const q=s/4,o=Math.floor(u.t/b+1e-3)%2;for(let i=0;i<4;i++)for(let j=0;j<4;j++)if((i+j+o)%2)x.fillRect(-s/2+i*q,-s/2+j*q,q+.5,q+.5)},
 barras(x,s,u,a){x.fillStyle=a;for(let i=0;i<6;i++){const h=.25+.7*Math.abs(Math.sin(u.t*5.2+i*1.3+u.r));x.fillRect(-s/2+i*s/6,s/2-s*h,s/6+.5,s*h)}},
 petala(x,s,u,a){x.fillStyle=a;x.rotate((ex(u.f*1.5)-1)*Math.PI/2);for(let i=0;i<4;i++){x.rotate(Math.PI/2);x.beginPath();x.moveTo(0,0);x.arc(0,-s/2,s/2,Math.PI/2,Math.PI);x.arc(-s/2,0,s/2,-Math.PI/2,0);x.fill()}},
};
const FS=['semi','quarto','disco','tri','sol','helice','aneis','setas','xadrez','petala','barras'];const VS=['riso','rua','taxi','skate','tenis','duelo','danca'];
const cor=[[P,K],[K,P],[A,K],[P,A],[K,A],[A,P]];
function estado(k,i,j){ // que peça há na célula no tempo k
  // cada célula muda no próprio passo
  const r0=rng(i*31+j*97+5)();const passo=r0<.35?1:r0<.75?2:3;const kk=Math.floor((k+Math.floor(r0*7))/passo);
  const r=rng(kk*131+i*17+j*53+11);const u=r();const vid=(i+j*2+kk)%3===0;
  return{id:kk,ini:(kk*passo-Math.floor(r0*7)),vid,kind:vid?VS[Math.floor(u*VS.length)]:FS[(i*4+j*3+kk*5+Math.floor(u*2))%FS.length],cor:cor[(i+j*2+kk+Math.floor(r()*2))%6],r:Math.floor(r()*4),dir:Math.floor(r()*4),off:Math.floor(r()*120)}}
function peca(e,X,Y,s,t){x.save();x.beginPath();x.rect(X-s/2-.4,Y-s/2-.4,s+.8,s+.8);x.clip();x.translate(X,Y);
  if(e.vid){const z=1.12+.05*Math.sin(t+e.off);x.drawImage(V[e.kind+e.off]||V[e.kind],-s*z/2,-s*z/2,s*z,s*z);if(e.dir===0){x.globalCompositeOperation='multiply';x.fillStyle=A;x.fillRect(-s,-s,2*s,2*s)}}
  else{x.fillStyle=e.cor[0];x.fillRect(-s/2-1,-s/2-1,s+2,s+2);F[e.kind](x,s,{t,r:e.r,f:cl((t-e.ini*b)/b)},e.cor[1],e.cor[0])}
  x.restore()}
const T3=3*B; // título
export async function prep(n){const t=n/30;V={};for(const v of VS)V[v]=await seq(v,n*1+40,N[v]);
  for(let i=0;i<9;i++)for(let j=0;j<14;j++){}
  V.basq=await seq('basq',(t-2*B)*30+26,N.basq);V.big=await seq('danca',(t-2.5*B)*30+70,N.danca);V.ator=await seq('ator',n,N.ator)}
function celula(i,j,X,Y,s,t,k){const e=estado(k,i,j),p=estado(e.ini-1,i,j);const at=Math.hypot(i-1,j-3)*.028;const f=ex((t-e.ini*b-at)/.3);
  if(f<1){peca(p,X,Y,s,t);x.save();x.beginPath();const w=s*f,d=e.dir;if(d===0)x.rect(X-s/2,Y-s/2,w,s);else if(d===1)x.rect(X+s/2-w,Y-s/2,w,s);else if(d===2)x.rect(X-s/2,Y-s/2,s,w);else x.rect(X-s/2,Y+s/2-w,s,w);x.clip();peca(e,X,Y,s,t);x.restore()}else peca(e,X,Y,s,t)}
function mesa(t,fn){const k=Math.floor(t/b+1e-4);for(let j=0;j<CY;j++)for(let i=0;i<CX;i++){const X=(i+.5)*S,Y=H/2+(j-3)*S;fn(i,j,X,Y,k)}}
function retro(im,X,Y,w,h,z=1,oy=.5){const s=Math.max(w/im.width,h/im.height)*z;x.save();x.beginPath();x.rect(X,Y,w,h);x.clip();x.drawImage(im,X+w/2-im.width*s/2,Y+(h-im.height*s)*oy,im.width*s,im.height*s);x.restore()}
export async function render(t){x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.fillStyle=K;x.fillRect(0,0,W,H);
 if(t<B){ // 1: abre do centro para fora
  const st=[2.62,1.9,1.38,1.12,1];const k=Math.floor(t/b),f=ex((t-k*b)/.36);const z=lerp(k?st[k-1]:2.9,st[k],f);
  x.save();x.translate(W/2,H/2);x.scale(z,z);x.translate(-W/2,-H/2);
  mesa(t,(i,j,X,Y,k)=>{const d=Math.max(Math.abs(i-1),Math.abs(j-3));const ap=d===0?-1:(d-.5)*b*.9+(Math.abs(i-1)+Math.abs(j-3))*.03;const g=ex((t-ap)/.34);if(g<=0)return;
   x.save();x.translate(X,Y);x.scale(i===1?1:g,j===3&&i!==1?1:g);x.translate(-X,-Y);
   if(d===0){retro(V.ator,X-S/2,Y-S/2,S,S,1.16,.25);x.save();x.translate(X,Y);x.fillStyle=A;for(let q=0;q<12;q++){x.rotate(Math.PI/6);const l=30*(1-((t/b)%1));x.fillRect(-4,-168,8,l)}x.restore()}
   else celula(i,j,X,Y,S,t,k);x.restore()});x.restore()}
 else if(t<2*B){const k=Math.floor(t/b);const f=ex((t-B)/.5);x.save();x.translate(W/2,H/2);const z=lerp(1.16,1,f);x.scale(z,z);x.translate(-W/2,-H/2);
  mesa(t,(i,j,X,Y,k)=>{// colunas deslizam na batida 2 e 4
   const q=t-B;const an=(q>b?ex((q-b)/.4):0)+(q>3*b?ex((q-3*b)/.4):0);const dy=(i%2?1:-1)*an*S;let jj=j,yy=Y+dy;const alt=CY*S;const base=H/2-3.5*S;yy=((yy-base)%alt+alt)%alt+base;
   celula(i,j,X,yy,S,t,k);if(yy+S/2>base+alt)celula(i,j,X,yy-alt,S,t,k);if(yy-S/2<base)celula(i,j,X,yy+alt,S,t,k)});x.restore()}
 else if(t<T3){const q=t-2*B;
  if(q<2*b){ // 3a: jogador gigante com faixas de setas
   const f=ex(q/.4),g=q>b?ex((q-b)/.35):0;x.fillStyle=P;x.fillRect(0,0,W,H);const top=420;
   x.save();const hh=1080;retro(V.basq,lerp(W,0,f),top,W,hh,1.05+.03*q,0);x.restore();
   if(g>0){x.save();x.globalCompositeOperation='multiply';x.fillStyle=A;x.beginPath();x.rect(0,top,W*g,hh);x.clip();x.fillRect(0,top,W,hh);x.restore()}
   for(const [Y,h,d,bg,fg] of [[0,210,1,K,P],[210,210,-1,A,K],[1500,210,1,K,A],[1710,210,-1,P,K]]){x.fillStyle=bg;x.fillRect(0,Y,W,h);x.fillStyle=fg;const w=105,m=(t/b*1.0),p=(Math.floor(m)+ex((m%1)*1.3))%1000;for(let i=-3;i<13;i++){let X=(i+(p%2)*1)*w*1; if(d<0)X=W-X;x.beginPath();if(d>0){x.moveTo(X,Y);x.lineTo(X+w*.86,Y+h/2);x.lineTo(X,Y+h)}else{x.moveTo(X,Y);x.lineTo(X-w*.86,Y+h/2);x.lineTo(X,Y+h)}x.fill()}}
   x.save();x.translate(W/2,top+hh*.36);for(let i=0;i<20;i++){x.rotate(Math.PI/10);const p=(q/b)%1,r=430+170*eo(p),l=95*(1-eo(p));x.fillStyle=g>0?P:A;x.fillRect(-9,-r,18,l)}x.restore()}
  else{ // 3b: dançarino, formas grandes girando ao redor
   const u=q-2*b,f=ex(u/.4),g=u>b?ex((u-b)/.38):0;x.fillStyle=g>0?K:A;x.fillRect(0,0,W,H);
   x.save();x.translate(W/2,H/2);x.save();x.rotate(u*.55+g*Math.PI/4);x.fillStyle=g>0?A:K;for(let i=0;i<20;i++){x.rotate(Math.PI/10);x.beginPath();x.moveTo(0,0);x.lineTo(-90,-1400);x.lineTo(90,-1400);x.fill()}x.restore();
   const r=lerp(100,lerp(455,500,g),back(u/.45));x.beginPath();x.arc(0,0,r+26,0,7);x.fillStyle=P;x.fill();x.save();x.beginPath();x.arc(0,0,r,0,7);x.clip();const s=1080*1.02;x.drawImage(V.big,-s/2,-s/2,s,s);x.restore();x.restore();
   for(const [i,j] of [[0,0],[2,0],[0,6],[2,6]]){const X=(i+.5)*S,Y=H/2+(j-3)*S*.8667;const e={vid:false,kind:['quarto','semi','tri','petala'][(i+j)/2%4|0],cor:g>0?[A,P]:[P,K],r:(i+j)%4,dir:0,ini:u>b?11:10};x.save();const z=ex((u-.06*(i+j))/.35);x.translate(X,Y);x.scale(z,z);x.translate(-X,-Y);peca(e,X,Y,S,t);x.restore()}}}
 else titulo(t);
 return c}
function titulo(t){const q=t-T3;x.fillStyle=P;x.fillRect(0,0,W,H);
  // fundo: peças que encolhem até virar moldura de título
  const L=['TUDO','SE','MOVE'];const alt=[600,600,600];const y0=60;
  const at=[0,b,2*b];const cores=[[K,P],[A,K],[P,K]];
  for(let l=0;l<3;l++){const f=ex((q-at[l])/.42);const Y=y0+l*600;
   if(l&&f<1){if(l===1){retro(V.big,0,Y,W,600,1.0,.62);x.save();x.globalCompositeOperation='multiply';x.fillStyle=A;x.fillRect(0,Y,W,600);x.restore()}else for(let i=0;i<4;i++)for(let j=0;j<2;j++)peca({vid:false,kind:['aneis','quarto','setas','semi','xadrez','sol','petala','tri'][i+j*4],cor:cor[(i+j*3)%6],r:i+j,ini:12},135+i*270,Y+150+j*300,j?300:300,t)}
   if(f<=0)continue;x.save();x.beginPath();x.rect(l%2?W*(1-f):0,Y,W*f,600);x.clip();x.fillStyle=cores[l][0];x.fillRect(0,Y,W,600);
   x.fillStyle=cores[l][1];x.textBaseline='alphabetic';x.font='900 100px T';const cap=.686;
   if(l===1){ // SE + formas
     x.save();x.translate(0,Y);const fs=600/cap*.86;x.font=`900 ${fs}px T`;const w=x.measureText('SE').width;const sx=560/w;x.translate(40,600-42+ (1-ex((q-at[1])/.5))*500);x.scale(sx,1);x.fillText('SE',0,0);x.restore();
     const e1={vid:false,kind:'aneis',cor:[K,P],r:1,ini:13},e2={vid:false,kind:'semi',cor:[P,A],r:1+Math.max(0,Math.floor((q)/b)-1),ini:12+Math.max(1,Math.min(6,Math.floor(q/b)))};
     const v={vid:true,kind:'danca',off:3,dir:1};peca(v,W-210,Y+150,300,t);x.save();x.beginPath();x.rect(W-420,Y,420,300);x.clip();retro(V.danca,W-420,Y,420,300,1.05,.5);x.restore();peca(e1,W-315+0,Y+450,300,t);x.fillStyle=P;x.fillRect(W-165-1,Y+300,166,300);x.save();x.beginPath();x.rect(W-165,Y+300,165,300);x.clip();x.translate(W-165,Y+300);x.fillStyle=A;const p=(t/b)%1,ph=ex(p*1.3);for(let i=-1;i<4;i++){x.beginPath();const yy=(i+ph)*100;x.moveTo(0,yy);x.lineTo(82,yy+92);x.lineTo(165,yy);x.fill()}x.restore();x.fillStyle=K;x.fillRect(W-465-0,Y+300,0,300)}
   else{const fs=600/cap*.86;x.font=`900 ${fs}px T`;const w=x.measureText(L[l]).width;const tot=1000;x.save();x.translate(40,Y+600-42);const k=q-at[l];
     let X=0;[...L[l]].forEach((ch,i)=>{const cw=x.measureText(ch).width*tot/w;const g=ex((k-.045*i)/.5);x.save();x.translate(X,(1-g)*(l?620:-620));x.scale(tot/w,1);x.fillText(ch,0,0);x.restore();X+=cw});x.restore()}
   x.restore()}
  x.fillStyle=K;x.fillRect(0,0,W,60);x.fillRect(0,1860,W,60);x.font='700 26px m';x.fillStyle=P;x.textBaseline='middle';const g=ex((q-3*b)/.4);x.globalAlpha=g;x.fillText('TESTE 01',40,32);x.textAlign='right';x.fillText('GRID EM MOVIMENTO',W-40,32);x.textAlign='left';x.globalAlpha=1}
export function post(a,n){a.save();a.globalCompositeOperation='overlay';a.globalAlpha=.26;a.drawImage(G[n%6],0,0,W,H);a.restore()}
