import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { pessoa, mats } from './pessoa.js';
const D = Math.PI/180;
// interpolação periódica Catmull-Rom não uniforme simples
export function ciclo(keys, p){ p=((p%1)+1)%1; const n=keys.length; let i=0; while(i<n-1&&keys[i+1][0]<=p) i++; const k=j=>{const q=((j%n)+n)%n; return [keys[q][0]+Math.floor(j/n), keys[q][1]]}; if(p<keys[0][0]) i=-1; const [a,b,c,d]=[k(i-1),k(i),k(i+1),k(i+2)]; const h=c[0]-b[0], u=(p-b[0])/h; const m0=(c[1]-a[1])/(c[0]-a[0])*h, m1=(d[1]-b[1])/(d[0]-b[0])*h; const u2=u*u,u3=u2*u; return (2*u3-3*u2+1)*b[1]+(u3-2*u2+u)*m0+(-2*u3+3*u2)*c[1]+(u3-u2)*m1; }
const HIP=[[0,38],[.13,14],[.3,-30],[.45,-14],[.62,38],[.78,66],[.9,54]];
const KNEE=[[0,20],[.13,40],[.3,14],[.45,88],[.6,118],[.76,88],[.9,30]];
const ANK=[[0,-6],[.13,-20],[.3,38],[.45,40],[.65,12],[.85,-6]];
export function poseCorrida(ph, k=1){ const l=ph, r=ph+.5; const leg=p=>[ciclo(HIP,p)*k,ciclo(KNEE,p)*k,ciclo(ANK,p)]; const [hl,kl,al]=leg(l),[hr,kr,ar]=leg(r); const s=Math.cos((ph-.0)*2*Math.PI); // s=1: perna E na frente
  const armL=-s, armR=s; const arm=a=>a>0?-58*a:-52*a; // graus em x (neg = frente)
  return { drop:-.045+.05*Math.cos((ph-.40)*4*Math.PI)*k, pelvis:[6*D, -8*s*D, 0], spine:[8*D, 7*s*D,0], chest:[5*D,15*s*D,0], neck:[-5*D,-8*s*D,0], head:[-6*D,-6*s*D,0],
    lHip:[-hl*D-6*D,0,.02], lKn:[kl*D,0,0], lAn:[al*D,0,0], rHip:[-hr*D-6*D,0,-.02], rKn:[kr*D,0,0], rAn:[ar*D,0,0],
    lSh:[arm(armL)*D,0,.16], lEl:[(-98-14*armL)*D,-.25,0], lWr:[0,0,0], rSh:[arm(armR)*D,0,-.16], rEl:[(-98-14*armR)*D,.25,0], rWr:[0,0,0] }; }
// ---- ações: ph vai de 0 a 1 e fecha em laço. vel = velocidade do cenário; quadros = duração do laço; giro = quanto o rosto vira para a câmera
const S1=x=>Math.sin(x*2*Math.PI), C1=x=>Math.cos(x*2*Math.PI);
const emPe=(r=0)=>({drop:-.004+r*.004, lHip:[0,0,.06],rHip:[0,0,-.06],lAn:[0,.12,-.06],rAn:[0,-.12,.06], chest:[r*.012,0,0], lSh:[.03,0,.13+r*.01],rSh:[.03,0,-.13-r*.01],lEl:[-.22,0,0],rEl:[-.22,0,0]});
const andarHip=[[0,24],[.25,4],[.5,-20],[.62,-8],[.8,26],[.92,28]], andarKn=[[0,4],[.13,14],[.35,4],[.5,30],[.66,58],[.85,18]], andarAn=[[0,-14],[.12,4],[.4,-10],[.55,22],[.7,4],[.88,-8]];
export const ACOES={
 correr:{vel:1,quadros:18,giro:.42,vento:1,f:ph=>({pose:poseCorrida(ph),rosto:{sobr:.5,tris:-.55,olhar:[.05,0],aberto:.15},boca:[.42+.2*S1(ph*2),.75]})},
 andar:{vel:.36,quadros:36,giro:.5,vento:.35,f:ph=>{const l=p=>[ciclo(andarHip,p),ciclo(andarKn,p),ciclo(andarAn,p)],[a,b,c]=l(ph),[d,e,g]=l(ph+.5),s=C1(ph);return{pose:{drop:-.03+.018*Math.cos((ph-.27)*4*Math.PI),pelvis:[0,-5*s*D,0],spine:[2*D,4*s*D,0],chest:[0,8*s*D,0],neck:[0,-5*s*D,0],lHip:[-a*D,0,.03],lKn:[b*D,0,0],lAn:[c*D,0,0],rHip:[-d*D,0,-.03],rKn:[e*D,0,0],rAn:[g*D,0,0],lSh:[24*s*D,0,.12],rSh:[-24*s*D,0,-.12],lEl:[(-18+8*s)*D,0,0],rEl:[(-18-8*s)*D,0,0]},maos:[.25,.25],rosto:{sobr:.15},boca:[0,.7]}}},
 parado:{vel:0,quadros:72,giro:.85,vento:.12,f:ph=>({pose:{...emPe(S1(ph)),head:[0,.10*S1(ph),.02*C1(ph)]},maos:[.25,.25],rosto:{sobr:.1,pisca:Math.max(0,1-Math.abs(ph-.55)*16)},boca:[0,.6]})},
 falar:{vel:0,quadros:72,giro:.85,vento:.12,f:ph=>{const g=.5+.5*S1(ph*2);return{pose:{...emPe(S1(ph)),chest:[0,.08*S1(ph),0],head:[.05*S1(ph*3),.09*S1(ph+.1),.04*S1(ph*2)],lSh:[-.52-.22*g,0,.30],lEl:[-1.25-.35*g,.5,0],rSh:[-.18-.12*S1(ph*2+.3),0,-.22],rEl:[-1.05-.2*S1(ph+.4),-.3,0]},maos:[0,.25],rosto:{sobr:.25+.35*S1(ph*2+.2)},boca:[Math.max(0,.10+.5*Math.abs(S1(ph*4+.07))*(.6+.4*S1(ph+.2))),.55]}}},
 comemorar:{vel:0,quadros:36,giro:.95,vento:.45,f:ph=>{const u=ph%1,ar=Math.max(0,Math.sin((u-.18)/.62*Math.PI))*(u>.18&&u<.8?1:0),ag=u<=.18?S1(u/.36):u>=.8?S1((u-.8)/.4):0;const k=.75*ag+.35*ar;return{pose:{drop:-.17*ag+.17*ar,lHip:[-k,0,.1],rHip:[-k*.9,0,-.1],lKn:[2*k,0,0],rKn:[1.9*k,0,0],lAn:[-k+.7*ar,0,0],rAn:[-k*.9+.7*ar,0,0],spine:[.10*ag,0,0],head:[-.16,0,0],lSh:[-2.75+.35*ag,0,.28],rSh:[-2.75+.35*ag,0,-.28],lEl:[-.35-.5*ag,0,0],rEl:[-.35-.5*ag,0,0]},maos:[1,1],rosto:{sobr:.7,aberto:.2},boca:[.85,1]}}},
 orar:{vel:0,quadros:72,giro:.62,vento:.08,f:ph=>({pose:{...emPe(S1(ph)),spine:[.03,0,0],neck:[.16,0,0],head:[.30+.02*S1(ph),0,0],lSh:[-.55,-.42,.10],rSh:[-.55,.42,-.10],lEl:[-1.78,-.62,0],rEl:[-1.78,.62,0]},maos:[1,1],rosto:{sobr:.15,pisca:1.25},boca:[0,.45]})},
 triste:{vel:0,quadros:72,giro:.7,vento:.05,f:ph=>({pose:{...emPe(S1(ph)),spine:[.13,0,0],chest:[.16+.015*S1(ph),0,0],neck:[.22,0,0],head:[.24+.03*S1(ph),.05*S1(ph),0],lSh:[-.12,0,.05],rSh:[-.12,0,-.05],lEl:[-.12,0,0],rEl:[-.12,0,0],lHip:[-.05,0,.03],rHip:[-.05,0,-.03]},maos:[.25,.25],rosto:{sobr:.25,tris:.8,olhar:[0,-.3],pisca:.45},boca:[0,-.8]})},
};
export function corredor({pele=0x9c6240,camisa=0xffc21a,cachecol=true}={}){
  const m=mats(); m.pele.color.set(pele); m.cabelo.color.set(0x24140d); m.camisa.color.set(camisa);
  const h=pessoa({curl:1}); const {j}=h; m.pele.sheen=.2;
  for(const k of ['l','r']){ // mangas compridas
    j[k+'Sh'].children.forEach(c=>{ if(c.isMesh&&c.material===m.pele) {c.material=m.camisa; c.scale.multiplyScalar(1.32); c.scale.y=1;} });
    j[k+'El'].children.forEach(c=>{ if(c.isMesh&&c.material===m.pele){ c.material=m.camisa; const e=c.geometry.type==='SphereGeometry'?1.38:1.4; c.scale.set(e,1,e);} });
    const cu=new THREE.Mesh(new THREE.TorusGeometry(.034,.011,14,32),m.camisa); cu.rotation.x=Math.PI/2; cu.position.y=-.262; j[k+'El'].add(cu);
    // meia branca
    const me=new THREE.Mesh(new THREE.CylinderGeometry(.044,.042,.08,32),m.branco); me.position.y=-.43; j[k+'Kn'].add(me); }
  // capuz + barra
  const cap=new THREE.Mesh(new THREE.SphereGeometry(.125,40,28),m.camisa); cap.scale.set(1.12,.8,.8); cap.position.set(0,.315,-.11); j.chest.add(cap);
  const barra=new THREE.Mesh(new THREE.TorusGeometry(.142,.026,16,48),m.camisa); barra.rotation.x=Math.PI/2; barra.scale.set(1.3,1.08,1.4); barra.position.y=-.105; j.spine.add(barra); const cint=new THREE.Mesh(new THREE.CylinderGeometry(.176,.192,.24,48),m.camisa); cint.scale.z=.84; cint.position.y=.0; j.spine.add(cint);
  const verm=new THREE.MeshPhysicalMaterial({color:0xe23a2e,roughness:.8,side:THREE.DoubleSide});
  let fita=null, anel=null, NS=26;
  if(cachecol){ anel=new THREE.Mesh(new THREE.TorusGeometry(.082,.034,18,40),verm); anel.rotation.x=Math.PI/2-.15; anel.position.set(0,.4,-.005); j.chest.add(anel);
    fita=[0,1].map(()=>{ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(new Float32Array((NS+1)*2*3),3)); const ix=[]; for(let i=0;i<NS;i++){const a=i*2; ix.push(a,a+1,a+2,a+1,a+3,a+2);} g.setIndex(ix); const o=new THREE.Mesh(g,verm); o.castShadow=true; o.frustumCulled=false; h.root.add(o); return o; }); }
  h.root.traverse(o=>{ if(o.isMesh) o.castShadow=o.receiveShadow=true; });
  h.verm=verm;
  h.corre=ph=>h.agir('correr',ph);
  h.agir=(nome,ph)=>{ const A=ACOES[nome]; if(!A) throw new Error('ação desconhecida: '+nome); const e=A.f(ph), vento=A.vento; h.setPose(e.pose); h.maos(...(e.maos||[1,1])); h.rosto(e.rosto||{}); h.setMouth(...(e.boca||[0,.4]));
    if(fita){ h.root.updateMatrixWorld(true); const inv=h.root.matrixWorld.clone().invert(); const base=new THREE.Vector3(0,.4,-.085).applyMatrix4(j.chest.matrixWorld).applyMatrix4(inv);
      fita.forEach((o,q)=>{ const P=o.geometry.attributes.position, L=q?.62:.82; for(let i=0;i<=NS;i++){ const u=i/NS, a=u*L, w=2*Math.PI*(ph*(vento>.5?2:1)-u*1.15+q*.35), am=.25+.75*vento, ang=(1-vento)*1.42, F=a*.96, ex=(1-vento)*.09*Math.min(1,u*5); const y=base.y+.02+(u*(.10-q*.13)*vento)+Math.sin(w)*.085*u*am-F*Math.sin(ang); const z=base.z-F*Math.cos(ang)-ex; const x=base.x+(q?.05:-.02)*(1+(1-vento)*1.2)+Math.cos(w+1)*.04*u*am; const hw=.045+.02*u; const tw=.5*Math.sin(w+1); P.setXYZ(i*2,x-Math.sin(tw)*hw,y+Math.cos(tw)*hw,z); P.setXYZ(i*2+1,x+Math.sin(tw)*hw,y-Math.cos(tw)*hw,z); } P.needsUpdate=true; o.geometry.computeVertexNormals(); }); } };
  return h; }
