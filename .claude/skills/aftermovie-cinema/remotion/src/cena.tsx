import React,{useMemo} from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {useVideoConfig,continueRender,delayRender,staticFile} from 'remotion';
// Luz de estudio procedural: e ela que faz o metal parecer metal
export const estudio=(gl:THREE.WebGLRenderer)=>{
  const s=new THREE.Scene();const cx=(w:number,h:number,p:number[],c:number,i:number)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(p[0],p[1],p[2]);m.lookAt(0,0,0);s.add(m)};
  s.background=new THREE.Color(0x01030a);
  cx(14,1.6,[0,9,4],0xfff0d8,16);cx(2,14,[-10,1,3],0xffc98a,7);cx(1.2,12,[10,2,-2],0x6f9dff,5);cx(16,3,[0,-9,2],0x14306e,3);cx(5,5,[3,4,12],0xffe2bd,2.2);cx(8,.6,[-3,2,-11],0xffffff,9);
  const g=new THREE.PMREMGenerator(gl);const t=g.fromScene(s,.015).texture;return t;
};
export const Ambiente:React.FC<{i?:number}>=({i=1})=>{const {gl,scene}=useThree();useMemo(()=>{scene.environment=estudio(gl);(scene as any).environmentIntensity=i},[gl]);return null};
export const ouro=(o:Partial<THREE.MeshPhysicalMaterialParameters>={})=>new THREE.MeshPhysicalMaterial({color:0xe39a52,metalness:1,roughness:.2,clearcoat:.6,clearcoatRoughness:.12,...o});
export const Tela:React.FC<{children:React.ReactNode;fov?:number;fundo?:string}>=({children,fov=32,fundo})=>{const {width,height}=useVideoConfig();
  return <ThreeCanvas width={width} height={height} gl={{antialias:true,alpha:!fundo,preserveDrawingBuffer:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.1}} camera={{fov,near:.05,far:400,position:[0,0,40]}} style={{position:'absolute',inset:0,background:fundo}}>{children}</ThreeCanvas>};
export const Camera:React.FC<{p:number[];a:number[];giro?:number;fov?:number}>=({p,a,giro=0,fov})=>{const {camera}=useThree();camera.position.set(p[0],p[1],p[2]);camera.up.set(Math.sin(giro),Math.cos(giro),0);camera.lookAt(a[0],a[1],a[2]);if(fov){(camera as any).fov=fov;(camera as any).updateProjectionMatrix()}camera.updateMatrixWorld();return null};
const cacheT:Record<string,THREE.Texture>={};
export const Carrega:React.FC<{l:string[];children:React.ReactNode}>=({l,children})=>{const [ok,so]=React.useState(l.every(x=>cacheT[x]));React.useLayoutEffect(()=>{if(ok)return;const h=delayRender('fotos');Promise.all(l.map(s=>new Promise<void>(r=>{const im=new Image();im.onload=()=>{const x=new THREE.Texture(im);x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;x.needsUpdate=true;cacheT[s]=x;r()};im.src=s}))).then(()=>{so(true);requestAnimationFrame(()=>requestAnimationFrame(()=>continueRender(h)))})},[]);return ok?<>{children}</>:null};
export const useTex=(src:string|null)=>{const [t,st]=React.useState<THREE.Texture|null>(src?cacheT[src]??null:null);
  React.useLayoutEffect(()=>{if(!src)return;if(cacheT[src]){st(cacheT[src]);return}const h=delayRender(src);const im=new Image();im.onload=()=>{const x=new THREE.Texture(im);x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;x.wrapS=x.wrapT=THREE.MirroredRepeatWrapping;x.needsUpdate=true;cacheT[src]=x;st(x);requestAnimationFrame(()=>requestAnimationFrame(()=>continueRender(h)))};im.src=src},[src]);return t};
export const pub=(s:string)=>staticFile(s);
export const cl=(x:number,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const sm=(x:number)=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)};
export const eo=(x:number)=>1-Math.pow(1-cl(x),3);
export const mix=(a:number,b:number,u:number)=>a+(b-a)*u;
export const Poeira:React.FC<{t:number;n?:number;r?:number;al?:number;z?:[number,number]}>=({t,n=420,r=26,al=1,z=[-14,22]})=>{
  const g=useMemo(()=>{const g=new THREE.BufferGeometry();const p=new Float32Array(n*3),s=new Float32Array(n);let q=7;const R=()=>(q=(q*16807)%2147483647)/2147483647;for(let i=0;i<n;i++){p[i*3]=(R()-.5)*r*2;p[i*3+1]=(R()-.5)*r*1.3;p[i*3+2]=z[0]+R()*(z[1]-z[0]);s[i]=R()}g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('s',new THREE.BufferAttribute(s,1));return g},[]);
  const m=useMemo(()=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,premultipliedAlpha:true,uniforms:{t:{value:0},al:{value:1}},vertexShader:`attribute float s;varying float v;varying float d;uniform float t;void main(){vec3 p=position;p.x+=sin(t*.35+s*40.)*.7;p.y+=mod(t*(.15+.4*s)+s*30.,34.)-17.;p.y=mod(p.y+17.,34.)-17.;vec4 q=modelViewMatrix*vec4(p,1.);d=-q.z;v=.35+.65*pow(sin(t*(.8+s*2.)+s*60.),2.);gl_PointSize=clamp((.35+s*.9)*90./max(d,1.),1.5,46.);gl_Position=projectionMatrix*q;}`,fragmentShader:`varying float v;varying float d;uniform float al;void main(){float r=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,.0,r);float k=smoothstep(1.,6.,d);float I=a*a*v*al*k*mix(.25,1.,smoothstep(4.,14.,d));gl_FragColor=vec4(vec3(1.,.72,.42)*I,I*.5);}`}),[]);
  m.uniforms.t.value=t;m.uniforms.al.value=al;return <points geometry={g} material={m}/>};
