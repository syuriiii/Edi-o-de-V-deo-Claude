import * as THREE from 'three';import {makeExt} from './ext.js';import {makeRoom} from './room.js';import {makeBed,makeFju} from './sets2.js';import {Boy} from './boy.js';
import {box,cl,lerp,ss,eo,back,hash} from './vox.js';
export async function init(){const J=await (await fetch('tempo.json')).json();const V=t=>t+J.lead+J.pausas.reduce((s,[p,d])=>s+(t>p?d:0),0);
 const X=makeExt(),R=makeRoom(),Q=makeBed(),F=await makeFju(),B=new Boy();
 const v3=(...a)=>new THREE.Vector3(...a);
 // casinha acesa no peito (cena final)
 const heart=new THREE.Group();{const c=0xffd27a;const P=['...1...','..111..','.11111.','1111111','.11111.','.11.11.','.11.11.'];P.forEach((r,j)=>[...r].forEach((q,i)=>{if(q==='1'){const m=box(.56,.56,.35,j<4?0xffe3a0:c,{basic:1});m.position.set((i-3)*.56,(3-j)*.56,0);heart.add(m);}}));heart.position.set(0,4.1,2.45);B.torso.add(heart);}
 const cam=(c,p,q,f,roll=0)=>{c.position.set(...p);c.fov=f;c.up.set(Math.sin(roll),Math.cos(roll),0);c.lookAt(...q);};
 const L3=(a,b,k)=>a.map((x,i)=>lerp(x,b[i],k));
 const put=(S,x,y,z,ry=0,s=1)=>{if(B.g.parent!==S)S.add(B.g);B.reset();heart.visible=false;B.str.forEach(q=>q.visible=true);B.g.position.set(x,y,z);B.g.rotation.y=ry;B.g.scale.setScalar(s);return B.p;};
 const off=()=>{if(B.g.parent)B.g.parent.remove(B.g);};
 const ruin=(k=1)=>{X.U.uD.value.set(k,k,k);[.12,.3,.55,.06,.2,.42].forEach((a,i)=>X.setShut(i,lerp(1,a,ss(.15+i*.07,.5+i*.07,k)),(i===1?.16:i===4?-.13:0)*ss(.5,.7,k)));};
 const roomRuin=(d,c=d,p=d)=>{R.U.uD.value.set(d,c,p);R.pudU.uD.value.set(p,p,p);};
 const COLD={sun:.7,sunC:0xc2d2e4,hemi:1.15,hemiC:0xa9bace,fill:.6,fillC:0xaabdd6,win:30,winC:0xb8cbe0,beam:.16,beamC:0xb8cbe0,sky:[0x7d8c9a,0x9aa6ac,0xa7b0b2]};
 const WARM={sun:3.0,hemi:1.0,fill:.45,win:60,beam:.36};
 const mixL=(a,b,k)=>{const o={};const cA=new THREE.Color(),cB=new THREE.Color();const mc=(x,y)=>cA.set(x).lerp(cB.set(y),k).getHex();for(const q of ['sun','hemi','fill','win','beam'])o[q]=lerp(a[q],b[q],k);const D={sunC:0xffcf92,hemiC:0xfff1de,fillC:0xffe8cc,winC:0xffdcae,beamC:0xffcf8a};for(const q in D)o[q]=mc(a[q]??D[q],b[q]??D[q]);const s0=[0xbfe0f7,0xfff0cf,0xffe0a8];o.sky=[0,1,2].map(i=>mc((a.sky??s0)[i],(b.sky??s0)[i]));return o;};
 const S=[];const sh=(a,b,run,o={})=>S.push({a:V(a),b:V(b),run,...o});
 const sit=(ph=0)=>{const p=put(R.S,-14,.5,21,Math.PI/2-.5,1.08);p.hip=[0,9.3,0];p.lean=-.02;p.feet=[[-2,2.6,6.4],[2,2.6,6.4]];p.toe=[-.1,-.1];p.hands=[[-1.8,13,6],[1.8,13,6]];p.hp=.3;return p;};
 const phoneInHands=(on=1,dy=0)=>{B.apply();B.g.updateMatrixWorld(true);const q=B.g.localToWorld(v3(0,14.0+dy,6.4));R.phone.visible=true;R.phone.position.copy(q);R.phone.scale.setScalar(1.45);R.phone.rotation.set(0,B.g.rotation.y+Math.PI,0);R.phone.rotateX(.45);R.phone.userData.ps.material.color.set(on>.5?0x9fd4ff:0x15181c);const l=B.g.localToWorld(v3(0,14.6+dy,5.2));R.pt.position.copy(l);R.pt.color.set(0x8cc8ff);R.pt.intensity=26*on;};

 // 1 a bola vem e NÃO encosta
 sh(-9,4.22,(t,c)=>{X.reset();X.setSmoke(t,1);off();const A=.45,ap=V(1.9),T=3.5;X.ball.visible=true;X.ball.position.set(61,93,16);const th=-A*Math.cos((t-ap)/T*2*Math.PI);X.ballArm.rotation.z=th;X.ballArm.rotation.y=.05*Math.sin(t*2);
  const k=ss(V(2.2),V(4.4),t)*.75+.25*cl(t/V(4.2));const near=Math.exp(-Math.pow((t-ap)/.3,2));cam(c,[lerp(4,-10,k),lerp(19,16,k),lerp(186,146,k)],[lerp(8,1,k),lerp(20,17,k),0],37,near*.006*Math.sin(t*40));X.clouds.forEach((q,i)=>q.position.x=q.userData.x+t*1.2);return {scene:X.S};});
 // 2 ele larga o regador e vai embora
 sh(4.22,6.4,(t,c)=>{const u=t-V(4.22),D=V(6.4)-V(4.22);X.reset();X.mood('day','cold',.25*u/D,cl(1-ss(.72,.9,u/D)));X.setSmoke(t,1-u/D);X.can.visible=true;X.can.position.set(-6,X.hgt(-6,46)+.5,46);X.can.rotation.y=.5+.12*Math.exp(-u*5)*Math.sin(u*22);X.can.scale.setScalar(1.05);
  const d=Math.max(0,u-.15)*7.4;const z=43+d*.94,x=-.5+d*.36;put(X.S,x,0,z,.38,.5);const y0=X.hgt(0,Math.floor(z)),y1=X.hgt(0,Math.floor(z)+1);B.g.position.y=lerp(y0,y1,ss(.3,1,z%1))+.5;B.walk(d/5.8,5.8,1);B.p.hp=.2;B.p.hy=lerp(-.55,.05,ss(.1,.6,u));B.apply();
  cam(c,[lerp(-6,-4,u/D),lerp(8,7,u/D),lerp(97,95,u/D)],[lerp(-1.2,0,u/D),lerp(9.5,8.5,u/D),20],38);return {scene:X.S};});
 // 3 rachadura
 sh(6.4,9.3,(t,c)=>{R.reset();off();const u=(t-V(6.4))/(V(9.3)-V(6.4));const cr=Math.pow(cl((t-V(7.0))/(V(9.0)-V(7.0))),.85);R.U.uD.value.set(.12*u,cr*1.02,0);R.light({...WARM,sun:2.4,win:14,hemi:1.15});R.setCrumb(t,V(7.15),1.6);R.setMotes(t,.45);R.shelf.visible=false;R.plant.visible=false;R.shut.forEach(q=>q.visible=false);
  const y=lerp(41,29,ss(.1,1,u));cam(c,[lerp(20,18.5,u),y-3,lerp(47,42,u)],[14.6,y-1.5,0],38,cr>0&&cr<1?.0025*Math.sin(t*61):0);return {scene:R.S};});
 // 4 goteira
 sh(9.3,11.18,(t,c)=>{R.reset();off();const u=(t-V(9.3))/(V(11.18)-V(9.3));R.U.uD.value.set(.2,1,.05);const h=[V(9.7),V(10.16),V(10.52),V(10.92)];const g=h.reduce((s,q)=>s+ss(q,q+.3,t)*.25,0);R.pudU.uD.value.set(g,g,g);R.drip(t,h);R.light({...WARM,sun:1.6,hemi:.95,win:30,beam:.2});R.rug.visible=R.table.visible=R.book.visible=R.bookDust.visible=false;
  cam(c,[lerp(17,14,u),lerp(12,14,u),lerp(46,42,u)],[4.8,lerp(4.4,3.6,u),9],38);return {scene:R.S};});
 // 5 poeira nos móveis
 sh(11.18,13.52,(t,c)=>{R.reset();off();const u=(t-V(11.18))/(V(13.52)-V(11.18));const k=lerp(.05,1.02,ss(.0,.95,u));R.U.uD.value.set(lerp(.2,.4,u),1,k);R.pudU.uD.value.set(1,1,1);R.light(mixL(WARM,COLD,lerp(.15,.55,u)));R.setMotes(t,.85,0xe8dcc4);
  cam(c,[lerp(20,14,u),lerp(33,30,u),lerp(92,80,u)],[lerp(-2.5,-1.5,u),lerp(13,14,u),16],39);return {scene:R.S};});
 // 6 do bonito ao irreconhecível
 sh(13.52,18.95,(t,c)=>{X.reset();off();const u=(t-V(13.52))/(V(18.95)-V(13.52));const d=cl((t-V(15.95))/(V(18.2)-V(15.95)));const D=ss(0,1,d)*.45+d*.55;ruin(D);X.mood('day','cold',ss(.1,.75,d),1-ss(.1,.2,d));const sw=t*.5+D*7;X.setSmoke(t,1-ss(0,.25,d));X.sunPos(lerp(-120,70,D),95+30*Math.sin(D*3.14),110);X.clouds.forEach((q,i)=>q.position.x=((q.userData.x+t*1.2+D*230+170)%340)-170);
  const k=ss(0,1,u);cam(c,[lerp(16,-6,k),lerp(13,19,k),lerp(128,152,k)],[lerp(1,0,k),lerp(17,16,k),0],37);return {scene:X.S,sat:lerp(1.08,.86,D)};});
 // 7 a bola nunca precisou ser usada
 sh(18.95,22.2,(t,c)=>{X.reset();off();const u=(t-V(18.95))/(V(22.2)-V(18.95));ruin(1);X.mood('cold','cold',0,0);X.sunPos(-60,150,90);X.ball.visible=true;X.ball.position.set(25,86.5,48);X.ballArm.rotation.z=.018*Math.sin(t*1.3);X.ballArm.rotation.x=.012*Math.sin(t*1.1);X.clouds.forEach(q=>q.position.x=q.userData.x+t*1.5);
  const k=ss(0,1,u);cam(c,[lerp(33,17,k),lerp(13,15,k),lerp(92,116,k)],[lerp(18,6,k),lerp(16.5,17,k),20],38);return {scene:X.S,sat:.9,exp:1.18};});
 // 8 um jovem
 sh(22.2,24.62,(t,c)=>{X.reset();const u=(t-V(22.2))/(V(24.62)-V(22.2));ruin(1);X.mood('cold','day',.12,0);X.sunPos(-70,110,120);const p=put(X.S,2,X.hgt(2,58)+.5,58,-.12,.5);const k=ss(V(22.7),V(23.5),t);p.hp=lerp(.42,-.03,k);p.hy=lerp(-.35,.02,k);p.hr=lerp(.06,0,k);B.breathe(t);B.blinkAt(t,V(23.1),V(24.25));p.hands=[[-4.7,8.4,.9],[4.7,8.4,.9]];B.apply();const y=B.g.position.y;
  cam(c,[lerp(-5,-1,u),y+11,lerp(113,101,u)],[lerp(1.6,2.1,u),y+lerp(8,7.6,u),58],35);return {scene:X.S,sat:.95};},{tr:.5});
 // 9 manhã comum: acorda
 sh(24.62,27.86,(t,c)=>{Q.reset();const u=(t-V(24.62))/(V(27.86)-V(24.62));const k=back(ss(V(24.95),V(25.9),t))*.98;const p=put(Q.S,4,0,0,Math.PI/2,1);p.hip=[0,10.6,0];p.lean=lerp(-1.2,-.03,k);p.feet=[[-1.8,9.2,9],[1.8,9.2,9]];p.toe=[-1.2,-1.2];
  const st=ss(V(26.1),V(26.55),t)*(1-ss(V(27.05),V(27.5),t));const up=[[-8.6,23.6,-1.5],[8.6,23.6,-1.5]],rest=[[-4.6,lerp(12.6,13.6,k),lerp(-3,4.6,k)],[4.6,lerp(12.6,13.6,k),lerp(-3,4.6,k)]];p.hands=rest.map((r,i)=>L3(r,up[i],st));p.hy=lerp(-.35,-.7,k);p.hp=lerp(0,.05,k)-st*.22;p.hr=.12*st;p.blink=1-ss(V(25.0),V(25.45),t);if(st>.4)p.blink=Math.max(p.blink,ss(.4,.8,st));B.blinkAt(t,V(26.0));B.breathe(t);B.apply();
  Q.flap.rotation.z=-Math.PI*.985*cl(k);cam(c,[lerp(28,24,u),lerp(29,27,u),lerp(70,64,u)],[2,lerp(16.5,17.5,u),0],37);return {scene:Q.S};});
 // 10 adiar: soneca
 sh(27.86,30.74,(t,c)=>{Q.reset();Q.light(1);const u=(t-V(27.86))/(V(30.74)-V(27.86));const h1=V(29.36),h2=V(30.12);const p=put(Q.S,4,0,3,Math.PI/2,1);p.hip=[0,10.6,0];p.lean=-1.2;p.feet=[[-1.8,9.2,9],[1.8,9.2,9]];p.toe=[-1.2,-1.2];p.hy=-.62;p.hr=.1;p.blink=lerp(1,.4,ss(V(28.5),V(28.8),t)*(1-ss(V(30.3),V(30.5),t)));
  const hit=q=>Math.exp(-Math.pow((t-q)/.075,2)),H=Math.max(hit(h1),hit(h2));const reach=back(ss(V(28.55),V(29.15),t));p.roll=.0;p.hip[0]=-3*reach;B.g.updateMatrixWorld(true);const tgt=B.g.worldToLocal(v3(-3.2,17.3-1.3*H,13.6));p.hands=[L3([-5.5,12.4,-2],[tgt.x,tgt.y,tgt.z],reach),[4.4,12.4,-3]];B.apply();
  Q.time(t<h1+.03?'0600':t<h2+.03?'0610':'0620');const ring=(t<h1?1:t>h1+.42&&t<h2?1:0);Q.clock.rotation.z=ring*.055*Math.sin(t*75);Q.btn.position.y=6.3-.45*H;
  cam(c,[lerp(-1,-3,u),lerp(24,23,u),lerp(62,55,u)],[lerp(-5,-5.6,u),lerp(12.5,13,u),8],36);return {scene:Q.S,exp:1.1};});
 // 11 oração
 sh(30.74,32.28,(t,c)=>{Q.reset();Q.light(2);Q.flap.visible=false;const u=(t-V(30.74))/(V(32.28)-V(30.74));const n=ss(V(31.42),V(31.55),t);const p=put(Q.S,25.5,.5,3,-Math.PI/2+.55,1);p.hip=[0,5.6,0];p.lean=.1;p.feet=[[-1.8,.2,-4.6],[1.8,.2,-4.6]];p.toe=[1.2,1.2];const g=ss(V(31.62),V(31.95),t);p.hands=[L3([-.8,10.6,6],[-2.4,9.6,5.4],g),L3([.8,10.6,6],[2.6,10.8,7],g)];p.hp=lerp(.34,.12,g);p.hy=lerp(0,.1,g);p.blink=1-g;B.breathe(t);B.apply();
  Q.phone.visible=true;Q.phone.position.set(10,13.4,4);Q.phone.rotation.set(-1.25,0,.25+Math.sin(t*90)*.03*n*(1-ss(V(31.9),V(32),t)));Q.phone.scale.setScalar(1.6);Q.ps.material.color.set(n>.5?0xa9dcff:0x15181c);Q.pt.position.set(12,18,6);Q.pt.intensity=48*n;
  cam(c,[lerp(8,10,u),lerp(24,23,u),lerp(72,66,u)],[18,11.5,2],35);return {scene:Q.S,exp:1.35};});
 // 12 Bíblia
 sh(32.28,33.72,(t,c)=>{R.reset();const u=(t-V(32.28))/(V(33.72)-V(32.28));const k=ss(V(32.62),V(33.22),t);R.light(mixL(WARM,COLD,.25));R.U.uD.value.set(.12,0,0);R.bookDust.visible=false;R.book.position.set(4.5,10.5,25);const q=k*k*(3-2*k);R.book.set(q);
  const p=put(R.S,5,.5,13.5,0,1.1);p.lean=.22;p.hip[2]=-.8;const a=Math.PI*q;const ex=4.5-Math.cos(a)*5.6,ey=11.6+Math.sin(a)*5.4+lerp(0,2.9,q);B.g.updateMatrixWorld(true);const o=1-ss(V(33.28),V(33.6),t);const tg=B.g.worldToLocal(v3(ex,ey+.8,23.5));p.hands=[L3([-4.6,11,3],[tg.x,tg.y,tg.z],o),[4.9,9.5,2]];p.hp=.34;p.hy=lerp(-.05,.45,ss(V(33.25),V(33.55),t));B.apply();
  cam(c,[lerp(10,8,u),lerp(35,33.5,u),lerp(84,78,u)],[4.4,lerp(11.6,12.2,u),19],35.5);return {scene:R.S};});
 // 13 domingo na FJU
 sh(33.72,35.42,(t,c)=>{const u=(t-V(33.72))/(V(35.42)-V(33.72)),s=t-V(33.72);F.kids.forEach(({b,x,z,p})=>{const P=b.reset();b.g.scale.setScalar(.62);if(p<0){b.g.position.set(x,1.5,z);b.g.rotation.y=.12;P.hands=[[-4.7,8.6,.8],[7.2+Math.sin(s*13)*1.7,21.5,1.5]];P.hr=.08*Math.sin(s*6);P.hp=-.05;b.breathe(s*2);b.apply();return;}
   const d=(s+p)*8.5,zz=z-d;b.g.position.set(lerp(x,x*.55,cl(d/20)),zz<9.5?1.5:.5,zz);b.g.rotation.y=Math.PI+.25*(x>5?1:-.6);b.walk(d/7.2+p,5.8);b.apply();});
  const d=s*8.2;const p=put(F.S,-8+d*1.0,.5,50,Math.PI/2-.3,.62);B.walk(d/7.2+.1,5.8,.6);p.hands[1]=[1.7,13,5.6];p.hands[0]=[-1.7,12.8,5.6];const lk=ss(.0,.25,s)*(1-ss(.62,1,s));p.hp=lerp(.3,.02,lk);p.hy=1.15*lk;B.apply();
  cam(c,[lerp(4,1,u),lerp(17,16,u),lerp(142,136,u)],[lerp(.5,0,u),14.5,0],38);return {scene:F.S};});
 // 14 sempre havia uma próxima oportunidade: dias passando
 sh(35.42,38.05,(t,c)=>{R.reset();const u=cl((t-V(35.42))/(V(38.05)-V(35.42)));const cy=u*3.0;const day=.5+.5*Math.cos(cy*2*Math.PI);const nd=ss(.15,.85,day);const NIGHT={sun:.25,sunC:0x8ea9ff,hemi:.75,hemiC:0x8fa4e0,fill:.5,fillC:0x9eb2ea,win:18,winC:0x7f9cff,beam:.08,beamC:0x8ea9ff,sky:[0x0f1a3c,0x1d2c58,0x33457a]};R.light(mixL(NIGHT,mixL(WARM,COLD,u*.7),nd));R.sun.position.x=lerp(-40,30,(cy%1+.5)%1);roomRuin(lerp(.12,.72,u),lerp(0,.8,u),lerp(.05,.9,u));
  const p=sit();p.hp=.3;p.hands[1][1]+=.35*Math.max(0,Math.sin(t*9));p.hr=.05*Math.sin(u*9);B.blinkAt(t,V(36.3),V(37.4));phoneInHands(1);B.apply();
  cam(c,[lerp(22,19,u),lerp(29,28,u),lerp(92,85,u)],[-8,lerp(18,18.5,u),14],37);return {scene:R.S,exp:1.05};});
 // 15 percebeu
 sh(38.05,42.75,(t,c)=>{R.reset();const u=(t-V(38.05))/(V(42.75)-V(38.05));R.light({...COLD,hemi:1.2,win:44});R.setShut(.32);roomRuin(1,1.02,1);R.setMotes(t,.45,0xc8d2dc);R.drip(t,[V(38.6),V(39.7),V(40.75),V(41.75)]);
  const lo=ss(V(38.5),V(39.0),t),lk=ss(V(38.85),V(39.5),t);const p=sit();p.hp=lerp(.3,-.06,lk);const a=ss(V(39.6),V(40.3),t),b=ss(V(40.9),V(41.6),t);p.hy=lerp(lerp(0,.75,a),-.1,b);p.hp+=-.14*a*(1-b)+.36*b;p.hands=[L3([-1.8,13,6],[-2.4,11,5],lo),L3([1.8,13,6],[2.4,11,5],lo)];p.lean=lerp(-.02,.14,b);B.blinkAt(t,V(39.1),V(40.5),V(41.2));B.breathe(t,1.5);phoneInHands(1-ss(V(38.45),V(38.6),t),-2.2*lo);
  const k=ss(.05,1,u);cam(c,[lerp(10,9,k),lerp(23,31,k),lerp(66,104,k)],[lerp(-12,-2.5,k),lerp(20,23,k),lerp(20,10,k)],lerp(35,40,k));return {scene:R.S,sat:.92,exp:1.12};});
 // 16 a luz encontra a casa
 sh(42.75,45.45,(t,c)=>{X.reset();off();const u=(t-V(42.75))/(V(45.45)-V(42.75));ruin(1);const k=ss(.12,.95,u);X.mood('cold','gold',k*.42,0);X.sunPos(-80,100,110);X.ray.material.uniforms.k.value=k*.95;X.clouds.forEach((q,i)=>q.position.x=q.userData.x+t*1+k*(i%2?26:-26));
  cam(c,[lerp(-12,-4,u),lerp(6,13,ss(0,1,u)),lerp(104,122,u)],[0,lerp(15,19,ss(0,1,u)),0],37);return {scene:X.S,sat:lerp(.86,1,k),exp:1.05};},{tr:.55,dir:'c'});
 // 17 alguém abre as janelas
 sh(45.45,49.0,(t,c)=>{R.reset();const u=(t-V(45.45))/(V(49.0)-V(45.45));const op=back(cl((t-V(47.78))/.62)),o1=cl(op);R.frame.visible=false;R.shut.forEach((q,i)=>{q.position.z=-1.6;q.rotation.y=i?Math.PI-op*1.85:op*1.85;});roomRuin(1,1.02,1);const D={sun:0,sunC:0xffe0b0,hemi:1.7,hemiC:0xa3b4d0,fill:.8,fillC:0x9db0d0,win:0,beam:0,sky:[0xbfe0f7,0xfff0cf,0xffe0a8]};R.light(mixL(D,{...WARM,sun:3.8,hemi:1.05,win:80,beam:.6},o1));R.setMotes(t,.25+.75*o1);
  const w=cl((t-V(45.4))/1.45),walk=w-(1-w)*0;const d=14*ss(0,1,walk);const p=put(R.S,0,.5,24-d,Math.PI,1.1);const st=ss(.86,1,walk);B.walk(d/6.4,5.8,.7);if(st>0){const n=[[-1.6,0,0],[1.6,0,0]];p.feet=p.feet.map((f,i)=>L3(f,n[i],st));p.toe=[0,0];}const h=ss(V(46.85),V(47.35),t),push=o1;const base=p.hands.map(q=>[...q]);p.hands=[L3(base[0],[lerp(-2.6,-5.4,push),lerp(22,21.6,push),lerp(5,7,push)],h),L3(base[1],[lerp(2.6,5.4,push),lerp(22,21.6,push),lerp(5,7,push)],h)];p.hp=lerp(0,-.2,h);p.lean=lerp(p.lean,lerp(-.05,.16,push),h);B.apply();
  cam(c,[lerp(24,15,ss(0,1,u)),lerp(27,29,u),lerp(84,78,ss(0,1,u))],[lerp(1,0,u),lerp(20,24,u),4],38);return {scene:R.S,bloom:.32+.2*o1*(1-ss(V(48.5),V(49),t)),exp:1.08};});
 // 18 tira a poeira
 sh(49.0,50.32,(t,c)=>{R.reset();const u=(t-V(49.0))/(V(50.32)-V(49.0));const k=ss(V(49.05),V(49.85),t);R.light({...WARM,beam:.45});R.setMotes(t,.9);R.U.uD.value.set(lerp(.62,.4,u),1,1-k*1.02);R.pudU.uD.value.set(0,0,0);
  const p=put(R.S,4.5,.5,13.2,0,1.12);p.lean=.3;p.hip[2]=-1;const hx=lerp(-6,15.5,k);B.g.updateMatrixWorld(true);const tg=B.g.worldToLocal(v3(hx,lerp(12.4,14.9,Math.sin(k*3.14)),23));p.hands=[[-4.8,9.4,2],[tg.x,tg.y,tg.z]];p.yaw=lerp(-.4,.25,k);p.hp=.26;p.hy=lerp(-.05,.1,k);B.apply();
  R.fly.forEach((m,i)=>{const x0=-4+hash(i,1)*17,t0=V(49.05)+.8*(.2+.6*cl((x0+6)/21))+hash(i,6)*.08,a=t-t0;m.visible=a>0&&a<1.1;if(m.visible){m.position.set(x0+a*(8+hash(i,2)*16),11.5+hash(i,3)*3+a*(8+hash(i,4)*10)-13*a*a,19+hash(i,5)*11+a*(4+hash(i,7)*12));m.rotation.set(a*4,i,a*3);m.scale.setScalar((1-a/1.1)*(.6+hash(i,8)*.8));}});
  cam(c,[lerp(12,10,u),lerp(30,28,u),lerp(90,84,u)],[4.4,lerp(16.5,17,u),18],35);return {scene:R.S};});
 // 19 reconstrói bloco a bloco
 sh(50.32,52.0,(t,c)=>{X.reset();off();const u=(t-V(50.32))/(V(52.0)-V(50.32));const D=1-ss(.02,.98,u)*1;ruin(D);X.mood('cold','gold',lerp(.42,1,ss(0,.8,u)),ss(.5,.85,u));X.sunPos(-110,95,110);X.ray.material.uniforms.k.value=.95*(1-u);const k=ss(0,1,u);cam(c,[lerp(22,8,k),lerp(12,15,k),lerp(118,126,k)],[0,17,0],37);return {scene:X.S};});
 // 20 a janela dele se abre
 sh(52.0,55.42,(t,c)=>{X.reset();const u=(t-V(52.0))/(V(55.42)-V(52.0));X.mood('gold','gold',0);X.sunPos(-70,75,130);const op=back(cl((t-V(53.92))/.7));X.setShut(0,op*.98);X.setShut(1,op*.98);X.glass[0].visible=false;const p=put(X.S,-12,-.2,lerp(6.2,8.2,cl(op)),0,.52);p.hands=[[lerp(-2.2,-6.2,cl(op)),14.8,lerp(5,6.5,cl(op))],[lerp(2.2,6.2,cl(op)),14.8,lerp(5,6.5,cl(op))]];const a=ss(V(54.5),V(55.0),t);p.hands=p.hands.map((h,i)=>L3(h,[(i?1:-1)*4.2,12.4,5.6],a));p.hp=lerp(.1,-.14,ss(V(54.1),V(54.9),t));p.hr=.05*Math.sin(t*1.4);p.blink=(1-ss(V(54.0),V(54.4),t))*.9;B.blinkAt(t,V(54.95));B.apply();X.pt.position.set(-12,14,16);X.pt.color.set(0xffd9a0);X.pt.intensity=30*cl(op);
  cam(c,[lerp(-17,-12.8,ss(0,1,u)),lerp(9.5,11,u),lerp(58,43,ss(0,1,u))],[-12,lerp(11.6,11.2,u),12],35);return {scene:X.S,bloom:.3+.14*cl(op)};});
 // 21 morada em você
 sh(55.42,99,(t,c)=>{X.reset();const a=V(55.42),u=(t-a)/(J.dur-a);X.mood('gold','gold',0);X.sunPos(-80,70,120);X.setSmoke(t,1);X.clouds.forEach(q=>q.position.x=q.userData.x+t*1.1);const p=put(X.S,1.5,X.hgt(2,58)+.5,58,-.1,.5);const y=B.g.position.y;const h=ss(V(56.45),V(57.05),t),g=back(cl((t-V(57.36))/.6)),dn=ss(V(57.5),V(58.2),t);
  p.hands=[[-4.7,8.4,.9],L3(L3([4.7,8.4,.9],[1.0,13.8,4.6],h),[4.7,8.6,1.2],dn)];p.hp=lerp(-.08,.2,h)-.3*ss(V(58.0),V(58.7),t);p.hy=.03*Math.sin(t);p.blink=ss(V(56.6),V(56.9),t)*(1-ss(V(57.5),V(57.8),t));B.blinkAt(t,V(58.95),V(60.0));B.breathe(t,1.3);heart.visible=g>0;B.str.forEach(q=>q.visible=g<.05);heart.scale.setScalar(Math.max(.001,g*(1.08+.05*Math.sin(t*3.2))));B.apply();
  X.pt.position.set(1.5,y+6.6,62.6);X.pt.color.set(0xffc266);X.pt.intensity=cl(g)*(26+5*Math.sin(t*3.2));const k=ss(.1,1.02,u);
  cam(c,[lerp(-2,-4,k),lerp(y+9.5,y+12,k),lerp(92,126,k)],[lerp(1.4,.4,k),lerp(y+8.2,y+10.5,k),lerp(58,34,k)],lerp(33,37,k));return {scene:X.S,bloom:.32+.1*cl(g)};});
 return {dur:J.dur,caps:J.caps,shots:S,V};}
