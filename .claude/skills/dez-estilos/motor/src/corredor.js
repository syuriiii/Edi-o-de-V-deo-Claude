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
  h.corre=(ph,k=1)=>{ h.setPose(poseCorrida(ph,k)); h.maos(1,1); h.rosto({sobr:.5,tris:-.55,olhar:[.05,0],aberto:.15}); h.setMouth(.42+.2*Math.sin(ph*4*Math.PI),.75);
    if(fita){ h.root.updateMatrixWorld(true); const inv=h.root.matrixWorld.clone().invert(); const base=new THREE.Vector3(0,.4,-.085).applyMatrix4(j.chest.matrixWorld).applyMatrix4(inv);
      fita.forEach((o,q)=>{ const P=o.geometry.attributes.position, L=q?.62:.82; for(let i=0;i<=NS;i++){ const u=i/NS; const a=u*L; const w=2*Math.PI*(ph*2 - u*1.15+q*.35); const y=base.y+.02+u*(.10-q*.13)+Math.sin(w)*.085*u; const z=base.z-a*.96; const x=base.x+(q?.05:-.02)+Math.cos(w*.5*2+1)*.04*u; const hw=.045+.02*u; const tw=.5*Math.sin(w+1); P.setXYZ(i*2,x-Math.sin(tw)*hw,y+Math.cos(tw)*hw,z); P.setXYZ(i*2+1,x+Math.sin(tw)*hw,y-Math.cos(tw)*hw,z); } P.needsUpdate=true; o.geometry.computeVertexNormals(); }); } };
  return h; }
