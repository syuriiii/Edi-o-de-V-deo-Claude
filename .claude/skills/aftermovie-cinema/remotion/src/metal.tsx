// letras e logo da Virada da Honra em metal 3D: contornos em glifos.json (Cinzel fina/forte, numeros do mostrador, logo oficial)
import React,{useMemo} from 'react';
import * as THREE from 'three';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {useThree} from '@react-three/fiber';
import G from './glifos.json';
import {ouro,useTex,pub,cl,mix} from './cena';
type S={o:number[][];h:number[][][]};
const forma=(s:S,k:number,dx=0)=>{const v=(c:number[][])=>c.map(p=>new THREE.Vector2(p[0]*k+dx,p[1]*k));const f=new THREE.Shape(v(s.o));s.h.forEach(h=>f.holes.push(new THREE.Path(v(h))));return f};
const extr=(f:THREE.Shape[],esp:number,ch:number)=>{const g=new THREE.ExtrudeGeometry(f,{depth:esp,bevelEnabled:true,bevelThickness:ch,bevelSize:ch*.55,bevelOffset:-ch*.4,bevelSegments:2,curveSegments:1});g.translate(0,0,-esp);const q=toCreasedNormals(g,.3),P=q.attributes.position;q.computeBoundingBox();const y0=q.boundingBox!.min.y,y1=q.boundingBox!.max.y,c=new Float32Array(P.count*3),a=new THREE.Color(0xd4803e),b=new THREE.Color(0xfff1d6),m=new THREE.Color();for(let i=0;i<P.count;i++){m.copy(a).lerp(b,(P.getY(i)-y0)/(y1-y0));c[i*3]=m.r;c[i*3+1]=m.g;c[i*3+2]=m.b}q.setAttribute('color',new THREE.BufferAttribute(c,3));return q};
// metal escovado: riscos finos e manchas quebram o reflexo liso
let esc:THREE.Texture|null=null;const escovado=()=>{if(esc)return esc;const N=256,d=new Uint8Array(N*N*4);let q=11;const R=()=>(q=(q*16807)%2147483647)/2147483647;const l=Array.from({length:N},()=>R()),g=Array.from({length:64},()=>R());for(let y=0;y<N;y++)for(let x=0;x<N;x++){const k=(y*N+x)*4,u=x/32,v=y/32,i=Math.floor(u)%8,j=Math.floor(v)%8,f=u%1,h=v%1,s=(t:number)=>t*t*(3-2*t),G=(a:number,b:number)=>g[(b%8)*8+a%8],m=mix(mix(G(i,j),G(i+1,j),s(f)),mix(G(i,j+1),G(i+1,j+1),s(f)),s(h));const w=.40+.20*l[y]+.05*R()+.02*m;d[k]=128;d[k+1]=255*w;d[k+2]=255;d[k+3]=255}esc=new THREE.DataTexture(d,N,N);esc.wrapS=esc.wrapT=THREE.RepeatWrapping;esc.repeat.set(.1,.45);esc.minFilter=THREE.LinearMipmapLinearFilter;esc.magFilter=THREE.LinearFilter;esc.generateMipmaps=true;esc.needsUpdate=true;return esc};
const cache:Record<string,any>={};
export type Est='fina'|'forte'|'dial';
// palavra com w = largura total (ou alt = tamanho do corpo); devolve letras ja posicionadas, centrada em x=0, base em y=0
export const palavra=(x:string,est:Est,{w,corpo,tr=0,esp=.12}:{w?:number;corpo?:number;tr?:number;esp?:number})=>{const id=[x,est,w,corpo,tr,esp].join('|');if(cache[id])return cache[id];const F=(G as any)[est];
  let L=0;x.split('').forEach((c,i)=>{L+=c==' '?.3:F[c].a;if(i<x.length-1)L+=tr});const k=corpo??(w!/L),T=L*k;let p=-T/2;const l:any[]=[];
  x.split('').forEach(c=>{if(c==' '){p+=(.3+tr)*k;return}const a=F[c].a*k,ks=c+est+k.toFixed(4)+esp;const g=cache[ks]??(cache[ks]=extr(F[c].s.map((s:S)=>forma(s,k,-a/2)),esp*k,.018*k*(est=='fina'?.6:1)));l.push({c,g,x:p+a/2,a});p+=a+tr*k});
  return cache[id]={l,w:T,k,cap:.7*k}};
export const useLogo=()=>useMemo(()=>(G as any).logo.map((s:S)=>{const xs=s.o.map(p=>p[0]),c=(Math.min(...xs)+Math.max(...xs))/2;return {x:c,y:0,fina:Math.min(...s.o.map(p=>p[1]))>.0,g:extr([forma(s,1,-c)],.03,.0042)}}),[]);
export const useOuro=()=>useMemo(()=>{const R={vertexColors:true,roughnessMap:escovado(),bumpMap:escovado(),bumpScale:.08} as any,forte=ouro({...R,color:0xffe0b4,roughness:.52,clearcoat:.55,clearcoatRoughness:.22}),fina=ouro({...R,color:0xfff2dc,roughness:.5}),cobre=ouro({color:0xe8914a,roughness:.16});forte.emissive=new THREE.Color(0xff9a4a);forte.emissiveIntensity=.05;fina.emissive=new THREE.Color(0xffd9a8);fina.emissiveIntensity=.16;return {forte,fina,cobre}},[]);
// a luz do estudio gira: o reflexo corre pelas letras
export const LuzGira:React.FC<{y?:number;x?:number}>=({y=0,x=0})=>{const {scene}=useThree();(scene as any).environmentRotation.set(x,y,0);return null};
// buraco de uma letra (0, O) por onde a camera entra: mostra dentro o primeiro quadro do take seguinte
export const buraco=(c:string,est:Est,k:number)=>{const F=(G as any)[est][c],h=F.s[0].h[0] as number[][],a=F.a*k;const X=h.map(p=>p[0]*k-a/2),Y=h.map(p=>p[1]*k);const cx=(Math.min(...X)+Math.max(...X))/2,cy=(Math.min(...Y)+Math.max(...Y))/2,W=Math.max(...X)-Math.min(...X),H=Math.max(...Y)-Math.min(...Y);
  let lw=W*.9;for(let i=0;i<40;i++){const u=lw/W,v=lw*9/16/H;if(u*u+v*v<.94)break;lw*=.985}return {h,cx,cy,lw,a,H}};
// a foto cobre o buraco inteiro e vai se ajustando ate bater exata com a tela no fim do mergulho (hv = altura visivel na distancia atual)
export const enche=(tx:THREE.Texture,lw:number,H:number,hv:number,W=0)=>{const L=Math.max(lw,16/9*Math.min(H,hv),Math.min(W,hv*16/9));tx.center.set(.5,.5);tx.repeat.set(lw/L,lw/L);tx.updateMatrix()};
export const vis=(r:number,fov:number)=>2*r*Math.tan(fov*Math.PI/360);
export const Porta:React.FC<{c:string;est:Est;k:number;x:number;y:number;img:string;z?:number;op?:number;hv:number}>=({c,est,k,x,y,img,z=0,op=1,hv})=>{const tx=useTex(pub(img));const g=useMemo(()=>{const b=buraco(c,est,k),q=new THREE.ShapeGeometry(new THREE.Shape(b.h.map(p=>new THREE.Vector2((p[0]*k-b.a/2-b.cx)*1.01,(p[1]*k-b.cy)*1.01)))),p=q.attributes.position,u=new Float32Array(p.count*2);for(let i=0;i<p.count;i++){u[i*2]=p.getX(i)/b.lw+.5;u[i*2+1]=p.getY(i)/(b.lw*9/16)+.5}q.setAttribute('uv',new THREE.BufferAttribute(u,2));return {q,b}},[c,k]);
  if(tx)enche(tx,g.b.lw,g.b.H*1.02,hv);return tx?<mesh geometry={g.q} position={[x+g.b.cx,y+g.b.cy,z]}><meshBasicMaterial map={tx} toneMapped={false} transparent opacity={op}/></mesh>:null};
// distancia em que a largura lw preenche a tela
export const dist=(lw:number,fov:number)=>lw*9/16/(2*Math.tan(fov*Math.PI/360));
// camera mergulha de A ate preencher o buraco, com velocidade que cresce (log na distancia)
export const mergulho=(u:number,A:number[],alvo:number[],d:number)=>{const e=Math.pow(cl(u),2.2),D0=A[2]-alvo[2],r=Math.exp(mix(Math.log(D0),Math.log(d),e)),k=(D0-r)/(D0-d);return [mix(A[0],alvo[0],k),mix(A[1],alvo[1],k),alvo[2]+r]};
