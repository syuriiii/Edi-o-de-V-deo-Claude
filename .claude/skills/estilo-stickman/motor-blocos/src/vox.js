import * as THREE from 'three';
export const hash=(x,y=0,z=0)=>{let h=(x*374761393+y*668265263+z*2147483647+1274126177)|0;h=Math.imul(h^(h>>>13),1274126177);h^=h>>>16;return (h>>>0)/4294967296;};
const sm=t=>t*t*(3-2*t);
export function noise(x,y,z=0){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),a=sm(x-X),b=sm(y-Y),c=sm(z-Z);let r=0;
 for(let i=0;i<2;i++)for(let j=0;j<2;j++)for(let k=0;k<2;k++)r+=hash(X+i,Y+j,Z+k)*(i?a:1-a)*(j?b:1-b)*(k?c:1-c);return r;}
export const dec=(x,y,z,a=.08,k=.7)=>a+noise(x*.17+11,y*.17+5,z*.17+3)*k+hash(x,y,z)*.09;
const K=(x,y,z)=>(x+512)*1048576+(y+512)*1024+(z+512);
// modos: 0 fixo (cor A->B), 1 aparece, 2 cai/some, 3 balança com o vento, 4 folha (cai flutuando)
export class Vox{constructor(){this.m=new Map();}
 set(x,y,z,c,o){this.m.set(K(x,y,z),{x,y,z,c,...o});return this;}
 get(x,y,z){return this.m.get(K(x,y,z));}
 del(x,y,z){this.m.delete(K(x,y,z));}
 box(x0,x1,y0,y1,z0,z1,c,o){for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)this.set(x,y,z,typeof c==='function'?c(x,y,z):c,typeof o==='function'?o(x,y,z):o);return this;}}
export const uniforms={uTime:{value:0}};
const PRE=`attribute vec3 aC;attribute vec3 aB;attribute vec3 aT;attribute vec3 aE;uniform vec3 uD;uniform float uTime;uniform float uG;varying vec3 vE;varying vec3 vMx;
float dval(){return aT.z<.5?uD.x:(aT.z<1.5?uD.y:uD.z);}
vec3 anim(vec3 p){float D=dval();float r=fract(sin(dot(aC,vec3(12.9,78.2,37.7)))*43758.5);
 if(aT.y>.5&&aT.y<1.5){float k=smoothstep(aT.x,aT.x+.07,D);k=k*(1.+.25*sin(k*3.14159));return aC+(p-aC)*k;}
 if(aT.y>1.5&&aT.y<2.5){float k=clamp((D-aT.x)/.13,0.,1.);float h=max(aC.y-uG,0.);float s=1.-smoothstep(.8,1.,k);
  return aC+(p-aC)*s+vec3((r-.5)*9.*k,-h*k*k+3.*k*(1.-k),(1.5+r*5.)*k);}
 if(aT.y>2.5&&aT.y<3.5){float a=max(p.y-uG,0.)*.05;return p+vec3(sin(uTime*1.7+aC.x*.25+aC.z*.2)*a,0.,cos(uTime*1.3+aC.x*.2)*a*.5);}
 if(aT.y>3.5){float k=clamp((D-aT.x)/.3,0.,1.);float h=max(aC.y-uG,0.);float s=1.-smoothstep(.85,1.,k);
  vec3 q=p+vec3(sin(uTime*1.5+aC.y*.3+aC.x*.2)*.22,cos(uTime*1.2+aC.z*.3)*.14,0.);
  return aC+(q-aC)*s+vec3(k*(6.+r*12.)+sin(k*14.+r*6.)*2.*k,-h*k,k*(r*8.));}
 return p;}
`;
function patch(mat,U,color){mat.onBeforeCompile=s=>{s.uniforms.uD=U.uD;s.uniforms.uTime=uniforms.uTime;s.uniforms.uG=U.uG;
 s.vertexShader=PRE+s.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=anim(position);`+(color?`vE=aE;float mk=aT.y==1.?1.:smoothstep(aT.x,aT.x+.1,dval());vMx=mix(color,aB,mk);`:''));
 if(color)s.fragmentShader='varying vec3 vE;varying vec3 vMx;\n'+s.fragmentShader.replace('#include <color_fragment>',`
  vec2 q=min(vE.xy,1.-vE.xy);float ed=min(q.x,q.y);float fw=max(fwidth(vE.x),fwidth(vE.y));
  float st=.17*clamp(1.-fw*2.6,0.,1.);
  diffuseColor.rgb=vMx*mix(.42,1.,vE.z)*(1.-st*(1.-smoothstep(.0,.06+fw,ed)));`);};return mat;}
const N=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
const T1=[[0,1,0],[0,1,0],[0,0,1],[0,0,1],[1,0,0],[1,0,0]],T2=[[0,0,1],[0,0,1],[1,0,0],[1,0,0],[0,1,0],[0,1,0]];
const col=new THREE.Color();
export function build(v,{s=[1,1,1],jit=.07,ground=0,skipBottom=true,minY=-999}={}){
 const P=[],NO=[],C=[],B=[],CC=[],TT=[],E=[],I=[];let n=0;
 const occ=(x,y,z)=>{const q=v.get(x,y,z);return q&&(!q.m||q.m===0)?1:0;};
 for(const q of v.m.values()){const {x,y,z}=q,m=q.m||0,j=1+(hash(x,y,z)-.5)*2*(q.j??jit);
  col.set(q.c);const c=[col.r*j,col.g*j,col.b*j];col.set(q.b??q.c);const b=[col.r*j,col.g*j,col.b*j];
  for(let f=0;f<6;f++){const [a,e,g]=N[f];if(m===0?occ(x+a,y+e,z+g):false)continue;if(m===0&&f===3&&skipBottom&&y<=minY)continue;
   const u=T1[f],w=T2[f],ao=[];const cor=[[-1,-1],[1,-1],[1,1],[-1,1]];
   for(const [i,k] of cor){let o=1;if(m===0||m===2){const px=x+a,py=y+e,pz=z+g;
     const s1=occ(px+u[0]*i,py+u[1]*i,pz+u[2]*i),s2=occ(px+w[0]*k,py+w[1]*k,pz+w[2]*k),s3=occ(px+u[0]*i+w[0]*k,py+u[1]*i+w[1]*k,pz+u[2]*i+w[2]*k);
     o=(s1&&s2)?0:(3-s1-s2-s3)/3;}ao.push(o);
    const p=[x+a*.5+(u[0]*i+w[0]*k)*.5,y+e*.5+(u[1]*i+w[1]*k)*.5,z+g*.5+(u[2]*i+w[2]*k)*.5];
    P.push(p[0]*s[0],p[1]*s[1],p[2]*s[2]);NO.push(a,e,g);C.push(...c);B.push(...b);CC.push(x*s[0],y*s[1],z*s[2]);TT.push(q.t??9,m,q.ch||0);E.push((i+1)/2,(k+1)/2,o);}
   // orientação: garante frente para fora
   const cr=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const ok=cr[0]*a+cr[1]*e+cr[2]*g>0;
   const [A,Bq,Cq,D]=[n,n+1,n+2,n+3];const fl=ao[0]+ao[2]<ao[1]+ao[3];
   const tri=fl?[Bq,Cq,D,Bq,D,A]:[A,Bq,Cq,A,Cq,D];
   if(ok)I.push(...tri);else I.push(tri[0],tri[2],tri[1],tri[3],tri[5],tri[4]);n+=4;}}
 const ge=new THREE.BufferGeometry(),F=(a,k)=>new THREE.BufferAttribute(new Float32Array(a),k);
 ge.setAttribute('position',F(P,3));ge.setAttribute('normal',F(NO,3));ge.setAttribute('color',F(C,3));ge.setAttribute('aB',F(B,3));ge.setAttribute('aC',F(CC,3));ge.setAttribute('aT',F(TT,3));ge.setAttribute('aE',F(E,3));ge.setIndex(I);
 return ge;}
export function mesh(v,U,o={}){const g=build(v,o);const mat=patch(new THREE.MeshLambertMaterial({vertexColors:true}),U,true);
 const me=new THREE.Mesh(g,mat);me.castShadow=me.receiveShadow=true;me.frustumCulled=false;
 me.customDepthMaterial=patch(new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking}),U,false);return me;}
export const mkU=(g=0)=>({uD:{value:new THREE.Vector3()},uG:{value:g}});
export function box(w,h,d,c,o={}){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),o.basic?new THREE.MeshBasicMaterial({color:c}):new THREE.MeshLambertMaterial({color:c}));m.castShadow=!o.basic;m.receiveShadow=!o.basic;return m;}
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k);};
export const eo=k=>1-Math.pow(1-cl(k),3);
export const back=k=>{k=cl(k);const c=1.5;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2);};
