import * as THREE from 'three';
import {box,lerp,cl} from './vox.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),UP=V(0,1,0);
export class Boy{
 constructor({hoodie=0x2f62c9,dark=0x2450a8,hair=0x17171b,skin=0xf4f1ea,limb=0x1b1b20,style=0}={}){
  const g=this.g=new THREE.Group();this.parts={};
  const T=this.torso=new THREE.Group();g.add(T);
  const add=(p,w,h,d,c,x,y,z)=>{const m=box(w,h,d,c);m.position.set(x,y,z);p.add(m);return m;};
  add(T,6,7.4,3.8,hoodie,0,3.9,0);add(T,6.3,1,4.1,dark,0,.6,0);add(T,3.6,2.1,.5,dark,0,2.4,2);
  add(T,4.8,1.1,4.5,dark,0,7.6,-.1);add(T,4.4,2.4,1.5,hoodie,0,7,-2.4);this.str=[add(T,.35,2.2,.3,0xe9edf6,-.9,6,2),add(T,.35,2.2,.3,0xe9edf6,.9,6,2)];
  add(T,1.7,1.4,1.7,skin,0,8.3,0);
  const H=this.head=new THREE.Group();H.position.set(0,8.8,0);T.add(H);
  add(H,10.4,10,10,skin,0,5,0);
  this.eyes=[-2.35,2.35].map(x=>{const e=box(1.65,1.95,.12,0x111114);e.position.set(x,4.5,5.04);e.castShadow=false;H.add(e);return e;});
  const hs=style===1?[[0,10.4,-1,11,2,9]]:[[0,10.5,-.1,10.2,1.5,10]];for(const [x,y,z,w,h,d] of hs)add(H,w,h,d,hair,x,y,z);
  const tufts=style===2?[[-3,9,4.6,4,3,1.4],[3,9.6,4.6,4,1.8,1.4],[0,11.8,0,5,1.6,5]]:style===1?[[-5,6,-1,1.4,8,8],[5,6,-1,1.4,8,8],[0,5,-5,10,9,1.4],[0,9.6,4.7,9.8,1.8,1.4]]:
   [[-3.4,9.7,4.7,1.9,1.9,1.4],[-1.5,9.2,4.9,1.9,2.8,1.4],[.4,8.6,5,1.8,3.8,1.4],[2.2,9.3,4.8,1.8,2.5,1.4],[3.9,9.9,4.5,1.6,1.6,1.4],[-4.9,9.2,2,1.4,2.4,2.6],[4.9,9.4,1.6,1.4,2,2.6],[-2,11.9,.5,2,1.6,2],[1.6,12.1,-1,2,1.8,2],[.2,11.7,2.4,2,1.4,2],[3.2,11.6,1.6,1.6,1.3,1.7],[-3.4,11.6,-2.2,1.8,1.4,1.8]];
  if(style!==1)tufts.push([0,7.2,-5.1,10.6,6.8,1.3],[-3.6,3.3,-5.05,2.2,1.6,1.2],[-.6,3.5,-5.05,2.4,1.2,1.2],[2.9,3.1,-5.05,2.6,2,1.2],[-5,8,-3.4,1.2,4.6,3.4],[5,8,-3.4,1.2,4.6,3.4],[-5,9.2,-.6,1.2,2.2,2.6],[5,9.2,-.6,1.2,2.2,2.6]);
  for(const [x,y,z,w,h,d] of tufts)add(H,w,h,d,hair,x,y,z);
  const seg=(w,c)=>{const m=box(w,1,w,c);g.add(m);return m;};
  this.arm=[0,1].map(()=>({a:seg(1.75,hoodie),b:seg(1.6,hoodie),h:(()=>{const m=box(1.7,1.9,1.7,limb);g.add(m);return m;})()}));
  this.leg=[0,1].map(()=>({a:seg(1.6,limb),b:seg(1.5,limb),f:(()=>{const q=new THREE.Group();const m=box(2.3,1.5,3.8,0xf2efe8);m.position.set(0,.75,.6);const s=box(2.5,.5,4,0xcfcac0);s.position.set(0,.25,.6);q.add(m,s);g.add(q);return q;})()}));
  this.L=[4.4,4.4,4.6,4.6];this.reset();}
 reset(){this.p={hip:[0,9.6,0],lean:0,roll:0,yaw:0,hp:0,hy:0,hr:0,hands:[[-4.6,8.6,.8],[4.6,8.6,.8]],feet:[[-1.6,0,0],[1.6,0,0]],toe:[0,0],blink:0,elbow:-1,knee:1};this.g.visible=true;this.g.position.set(0,0,0);this.g.rotation.set(0,0,0);this.g.scale.setScalar(1);return this.p;}
 link(m,a,b){const d=b.clone().sub(a),l=d.length()||.01;m.position.copy(a).addScaledVector(d,.5);m.scale.y=l+.5;m.quaternion.setFromUnitVectors(UP,d.multiplyScalar(1/l));}
 ik(a,t,l1,l2,pole){const d=t.clone().sub(a);let L=d.length();const M=l1+l2-.02;if(L>M){d.multiplyScalar(M/L);L=M;}const T=a.clone().add(d),u=d.clone().normalize();
  const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));const p=pole.clone().addScaledVector(u,-pole.dot(u));p.normalize();return [a.clone().addScaledVector(u,x).addScaledVector(p,h),T];}
 apply(){const p=this.p,T=this.torso;T.position.set(...p.hip);T.rotation.set(p.lean,p.yaw,p.roll,'YXZ');this.head.rotation.set(p.hp,p.hy,p.hr,'YXZ');T.updateMatrix();
  this.eyes.forEach(e=>{e.scale.y=lerp(1,.1,p.blink);e.position.y=4.5-p.blink*.3;});
  for(const i of [0,1]){const s=i?1:-1;const S=V(s*3.5,6.7,0).applyMatrix4(T.matrix),t=V(...p.hands[i]);
   const [e,h]=this.ik(S,t,this.L[0],this.L[1],V(s*.6,-.5,p.elbow));const A=this.arm[i];this.link(A.a,S,e);this.link(A.b,e,h);A.h.position.copy(h);A.h.quaternion.copy(A.b.quaternion);
   const Hp=V(s*1.6,.4,0).applyMatrix4(T.matrix),f=V(...p.feet[i]);const an=f.clone().add(V(0,1.3,0));
   const [k,q]=this.ik(Hp,an,this.L[2],this.L[3],V(s*.12,.15,p.knee));const G=this.leg[i];this.link(G.a,Hp,k);this.link(G.b,k,q);G.f.position.copy(q).add(V(0,-1.3,0));G.f.rotation.set(p.toe[i],s*.12,0);}}
 // caminhada: ph em ciclos; S = passada. Velocidade do corpo = 2*S por ciclo.
 walk(ph,S=6,amp=1){const p=this.p;for(const i of [0,1]){let q=(ph+(i?.5:0))%1;if(q<0)q+=1;let z,y,to=0;if(q<.5){z=lerp(S/2,-S/2,q*2);y=0;}else{const k=(q-.5)*2;z=lerp(-S/2,S/2,k*k*(3-2*k));y=Math.sin(k*Math.PI)*1.9;to=Math.sin(k*Math.PI*1.2+.2)*.5;}
   p.feet[i]=[(i?1:-1)*1.4,y,z];p.toe[i]=to;p.hands[1-i]=[(i?-1:1)*4.7,8.9+Math.abs(z)*.12,z*.75*amp+.6];}
  p.hip=[0,9.3+Math.cos(ph*4*Math.PI)*-.32,0];p.lean=.06;p.yaw=Math.sin(ph*2*Math.PI)*.07;p.hr=Math.sin(ph*2*Math.PI)*.03;}
 breathe(t,k=1){const p=this.p,b=Math.sin(t*2.1)*.12*k;p.hip[1]+=b*.4;p.hp+=Math.sin(t*2.1+.6)*.012*k;p.hr+=Math.sin(t*.9)*.014*k;}
 blinkAt(t,...ts){for(const x of ts){const d=Math.abs(t-x);if(d<.09)this.p.blink=Math.max(this.p.blink,1-d/.09);}}
}
