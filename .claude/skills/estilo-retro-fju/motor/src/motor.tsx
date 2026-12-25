// MOTOR DAS MINI HISTÓRIAS: um renderizador só, com luz de cinema em pixel (frio, foco, clarão, mosaico). Cada história é {monta, q}.
import React from 'react';import * as T from 'three';import {useCurrentFrame} from 'remotion';
import {Pix,it,passo,rnd} from './lib';import {Malha,tela,hex} from './mundo';import {criaBoneco,Tipo,Pose,andar,sentado} from './boneco';
export type V=[number,number,number];
export const sv=(x:number)=>x*x*(3-2*x),pop=(x:number)=>1-Math.pow(1-x,3),m3=(a:V,b:V,k:number):V=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
export const ki=(f:number,a:number,b:number)=>it(f,[a,b],[0,1]);
// fr = frio em volta de ct | foco = escuro em volta de ct (raio) | cl = clarão | px = mosaico | tom = cor da luz
export type Luz={fr?:number;ct?:V|[number,number];foco?:number;raio?:number;cl?:number;px?:number;tom?:V;corCl?:V};
export type Cena3={s:T.Scene;ce:T.Group;mS:T.MeshBasicMaterial;ceu:(a:string,b:string,c:string,n:number)=>void;bon:Record<string,T.Group>;u:any;dome:T.Mesh};
export type Tomada={cam:V;ol:V;fov?:number;luz?:Luz};
export type Hist={monta:()=>Cena3;q:(f:number,k:Cena3)=>Tomada;por?:(c:CanvasRenderingContext2D,f:number)=>void;k?:Cena3};
let R:any=null;
const motor=()=>{if(R)return R;const r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(480,270,false);r.outputColorSpace=T.LinearSRGBColorSpace;T.ColorManagement.enabled=false;const cam=new T.PerspectiveCamera(50,16/9,.3,1400);
 const alvo=new T.WebGLRenderTarget(480,270,{minFilter:T.NearestFilter,magFilter:T.NearestFilter}),ps=new T.Scene(),pc=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const pm=new T.ShaderMaterial({uniforms:{m:{value:alvo.texture},fr:{value:0},ct:{value:new T.Vector2(.5,.5)},foco:{value:0},raio:{value:.5},cl:{value:0},px:{value:1},tom:{value:new T.Vector3(1,1,1)},cc:{value:new T.Vector3(1,.96,.86)}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position,1.);}',
 fragmentShader:'uniform sampler2D m;uniform float fr,foco,raio,cl,px;uniform vec2 ct;uniform vec3 tom,cc;varying vec2 u;float B2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}float B4(vec2 a){return B2(.5*a)*.25+B2(a);}void main(){vec2 g=vec2(480.,270.),w=px>1.01?(floor(u*g/px)+.5)*px/g:u;vec3 c=texture2D(m,clamp(w,0.,1.)).rgb*tom;float q=dot(c,vec3(.3,.55,.15)),d=length((u-ct)*vec2(1.6,1.)),v=smoothstep(.16,.62,d);vec3 frio=mix(mix(c,vec3(q),.45),vec3(q)*vec3(.30,.40,.85),v*.92)*(1.-.45*v);c=mix(c,frio,fr);c*=1.-foco*smoothstep(raio*.55,raio*1.25,d);c=mix(c,cc,cl);float L=12.;gl_FragColor=vec4(floor(c*L+B4(gl_FragCoord.xy))/L,1.);}'});
 ps.add(new T.Mesh(new T.PlaneGeometry(2,2),pm));return R={r,cam,alvo,ps,pc,pm}};
export const cria=(ceu:[string,string,string,number?],f:(k:Cena3,S:Malha,L:Malha)=>void):Cena3=>{motor();const s=new T.Scene(),ce=new T.Group();s.add(ce);const u:any={a:{value:new T.Color()},b:{value:new T.Color()},c:{value:new T.Color()},n:{value:0}};
 const dome=new T.Mesh(new T.SphereGeometry(900,24,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:u,vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 a,b,c;uniform float n;varying vec3 v;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}void main(){vec3 d=normalize(v);float y=clamp(d.y*1.9,0.,1.);vec3 k=y<.4?mix(c,b,y/.4):mix(b,a,(y-.4)/.6);vec2 g=floor(vec2(atan(d.x,-d.z)*70.,d.y*70.));k+=step(.982,h(g))*n*step(.1,d.y);gl_FragColor=vec4(k,1.);}'}));dome.renderOrder=-1;s.add(dome);
 const mS=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});const k:Cena3={s,ce,mS,bon:{},u:{},dome,ceu:(a,b,c,n)=>{u.a.value.setRGB(...hex(a));u.b.value.setRGB(...hex(b));u.c.value.setRGB(...hex(c));u.n.value=n}};k.ceu(ceu[0],ceu[1],ceu[2],ceu[3]??0);
 const S=new Malha(),L=new Malha();f(k,S,L);ce.add(new T.Mesh(S.geo(),mS),new T.Mesh(L.geo(),mS));return k};
export const proj=(p:V):[number,number]=>{const v=new T.Vector3(...p).project(R.cam);return[v.x/2+.5,v.y/2+.5]};
export const desenha=(k:Cena3,t:Tomada,cv:CanvasRenderingContext2D)=>{const m=motor(),l=t.luz??{},u=m.pm.uniforms;m.cam.fov=t.fov??48;m.cam.position.set(...t.cam);m.cam.lookAt(new T.Vector3(...t.ol));m.cam.updateProjectionMatrix();m.cam.updateMatrixWorld();k.dome.position.copy(m.cam.position);
 const ct=l.ct?(l.ct.length==3?proj(l.ct as V):l.ct as [number,number]):[.5,.5];u.ct.value.set(ct[0],ct[1]);u.fr.value=l.fr??0;u.foco.value=l.foco??0;u.raio.value=l.raio??.5;u.cl.value=l.cl??0;u.px.value=Math.max(1,l.px??1);u.tom.value.set(...(l.tom??[1,1,1]));u.cc.value.set(...(l.corCl??[1,.96,.86]));
 m.r.setRenderTarget(m.alvo);m.r.render(k.s,m.cam);m.r.setRenderTarget(null);m.r.render(m.ps,m.pc);cv.drawImage(m.r.domElement,0,0)};
// entra em mosaico (vem do mapa) nos primeiros quadros
export const Cena3D:React.FC<{h:Hist;entra?:boolean}>=({h,entra=true})=>{const f=useCurrentFrame();return <Pix draw={c=>{h.k??=h.monta();const g=passo(f),t=h.q(g,h.k);if(entra&&g<10)t.luz={...t.luz,px:Math.max(t.luz?.px??1,[24,16,10,6,3][g/2])};desenha(h.k,t,c);h.por?.(c,g)}}/>};
// ---------- gente
export const JOV:Tipo={pele:'#9A5F3C',cabelo:'#1B1016',camisa:'#5A626C',calca:'#262C44',corte:'capuz'},JOV2:Tipo={...JOV,corte:'curto',gola:'#3E444C'},JOV3:Tipo={...JOV,corte:'curto',camisa:'#14224F',manga:'#FFFFFF',gola:'#E0202E',peito:'FJU'};
export const AMIGA:Tipo={pele:'#C98A5E',cabelo:'#3A1D14',camisa:'#14224F',manga:'#FFFFFF',gola:'#E0202E',calca:'#1B2040',corte:'longo',peito:'FJU'},AMIGO:Tipo={pele:'#E0AC85',cabelo:'#6B3A1C',camisa:'#D8202E',gola:'#A01520',calca:'#1B2040',corte:'topete',peito:'FJU'},NOVO:Tipo={pele:'#C98A5E',cabelo:'#2A1712',camisa:'#2E5AA8',calca:'#262C44',corte:'capuz'};
const PELE=['#C98A5E','#9A5F3C','#6B4129','#E0AC85'],COR:Tipo['corte'][]=['curto','longo','topete','coque'];
export const tp=(i:number,cam=['#D8202E','#14224F','#F4EFE6','#D8202E','#F0A818','#6B2BD9'],fju=false):Tipo=>({pele:PELE[i%4],cabelo:i%3?'#1B1016':'#4A2A1A',camisa:cam[i%cam.length],calca:i%2?'#1B2040':'#2E3A6A',corte:COR[(i*3)%4],peito:fju&&i%2==0?'FJU':undefined});
export const bn=(k:Cena3,ch:string,t:Tipo)=>{if(!k.bon[ch]){k.bon[ch]=criaBoneco(t);k.s.add(k.bon[ch])}k.bon[ch].visible=true;return k.bon[ch]};
export const poe=(k:Cena3,ch:string,t:Tipo,p:Pose)=>{const g=bn(k,ch,t);g.userData.poe(p);return g};
export const some=(k:Cena3,...L:string[])=>L.forEach(c=>{if(k.bon[c])k.bon[c].visible=false});
export const limpa=(k:Cena3)=>Object.values(k.bon).forEach(g=>{g.visible=false});
// ---------- poses
export const festa=(f:number,i=0,v=1):Pose=>{const a=Math.sin(f*.36*v+i*1.7);return{y:Math.max(0,a)*.75,bE:[-2.75+.25*Math.sin(f*.5+i),-.15,.28],bD:[-2.75-.25*Math.sin(f*.5+i),-.15,.28],cb:-.12,boca:i%2?1:2}};
export const parado=(f:number,i=0):Pose=>({tr:Math.sin(f/14+i)*.03,cy:Math.sin(f/23+i*2)*.12,bE:[.05,-.1],bD:[.05,-.1]});
export const falando=(f:number,i=0):Pose=>({...parado(f,i),bD:[-1.0+.35*Math.sin(f/5+i),-1.0,.12],bE:[-.4+.2*Math.sin(f/6+i),-.8,.1],boca:(Math.floor(f/4+i)%3) as 0|1|2,cb:.06*Math.sin(f/6)});
export const ajoelhado=(f:number,i=0):Pose=>({q:1.22,pE:[-.05,1.6],pD:[-.05,1.6],tr:.16,cb:.5,bE:[-1.35,-1.35,-.32],bD:[-1.35,-1.35,-.32],pisca:true});
export const rindo=(f:number,i=0):Pose=>({tr:.12*Math.sin(f*.55+i),cb:-.2+.1*Math.sin(f*.8+i),boca:1,pisca:Math.floor(f/8+i)%3==0,bE:[-.5,-1.3,-.1],bD:[-.5,-1.3,-.1]});
export {andar,sentado};
// ---------- peças de cenário
export const piso=(S:Malha,x:number,z:number,nx:number,nz:number,t:number,a:string,b:string,y=0)=>{for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)S.caixa(x+(i-(nx-1)/2)*t,y-.4,z+(j-(nz-1)/2)*t,t,.4,t,(i+j)%2?a:b)};
export const arv=(S:Malha,x:number,z:number,e:number,v=['#3F8A48','#58A85A','#6BBB62'])=>{S.caixa(x,0,z,.6*e,3*e,.6*e,'#6B4226');S.caixa(x,2.4*e,z,3.8*e,2.4*e,3.6*e,v[0]);S.caixa(x+.4*e,4.4*e,z-.2*e,2.6*e,1.8*e,2.6*e,v[1]);S.caixa(x-1*e,3.6*e,z+1.3*e,1.6*e,1.4*e,1.4*e,v[2])};
export const palma=(S:Malha,x:number,z:number,h:number,v=['#2FA05A','#38B868'])=>{for(let k=0;k<5;k++)S.caixa(x+k*k*.09,k*h/5-.2,z,.9-.06*k,h/5+.1,.9-.06*k,k%2?'#8A5A34':'#7A4A28');for(let i=0;i<8;i++){const a=i/8*6.283;for(let q=0;q<3;q++)S.caixa(x+1.7+Math.cos(a)*(1+q*1.35),h+.3-q*q*.34,z+Math.sin(a)*(1+q*1.35),1.7,.34,.9-.14*q,v[q%2],-a)}};
export const poste=(S:Malha,L:Malha|null,x:number,z:number,h=10)=>{S.caixa(x,0,z,.4,h,.4,'#3A3548');S.caixa(x,0,z,.9,.8,.9,'#2A2638');S.caixa(x,h,z,1.5,.3,1.5,'#3A3548');L?.caixa(x,h-1.1,z,1,1.1,1,'#FFE9A0')};
export const predios=(S:Malha,L:Malha|null,z:number,cor:string[],luz='#FFD98A',n=46,alt=30)=>{for(let k=0;k<n;k++){const h=8+rnd(k*3+1)*alt,w=8+rnd(k)*5,x=(k-n/2)*10;S.caixa(x,0,z-rnd(k+2)*26,w,h,8,cor[k%cor.length]);if(L)for(let y=2;y<h-3;y+=3.4)for(let q=-1;q<2;q++)if(rnd(k*17+y*5+q)>.45)L.caixa(x+q*2.4,y,z-rnd(k+2)*26+4.05,1.2,1.5,.1,luz)}};
export const nuvens=(S:Malha,cor='#FFFFFF',n=12,y=44,z=-210)=>{for(let k=0;k<n;k++){const x=-190+k*400/n+rnd(k)*16,h=y+rnd(k+3)*34;S.caixa(x,h,z,18+rnd(k)*18,3.4,5,cor);S.caixa(x+3,h+3.2,z,10+rnd(k)*6,3.2,5,cor)}};
export const placa=(k:Cena3,w:number,h:number,W:number,H:number,p:V,f:(c:CanvasRenderingContext2D)=>void,o:{li?:boolean;ry?:number;pai?:T.Object3D}={})=>{const t=tela(W,H,f);if(o.li)t.magFilter=T.LinearFilter;const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,alphaTest:.4,side:T.DoubleSide}));m.position.set(...p);if(o.ry)m.rotation.y=o.ry;(o.pai??k.ce).add(m);return m};
export const letreiro=(t:string,W:number,H:number,cor:string,tam:number,fonte='Jersey',borda?:string)=>(c:CanvasRenderingContext2D)=>{c.textAlign='center';c.textBaseline='middle';let q=tam;c.font=`${q}px ${fonte}`;q=Math.min(q,q*(W-16)/c.measureText(t).width);c.font=`${q}px ${fonte}`;if(borda){c.lineJoin='round';c.lineWidth=q*.16;c.strokeStyle=borda;c.strokeText(t,W/2,H/2+2)}c.fillStyle=cor;c.fillText(t,W/2,H/2+2)};
// malha solta (objeto que se mexe)
export const obj=(k:Cena3,ch:string,f:(m:Malha)=>void)=>{if(!k.u[ch]){const b=new Malha();f(b);const g=new T.Group();g.add(new T.Mesh(b.geo(),k.mS));k.s.add(g);k.u[ch]=g}const g=k.u[ch] as T.Group;g.visible=true;return g};
// torcida barata: corpo + cabeça em 3 grupos que pulam
export const torcida=(k:Cena3,ch:string,P:V[],cor:string[],e=1,ry=0,braco=.5)=>{for(let g=0;g<3;g++){const b=new Malha();P.forEach(([x,y,z],i)=>{if(i%3!=g)return;const p=PELE[(i*7)%4];b.caixa(x,y,z,1.5*e,2.6*e,1*e,cor[i%cor.length],ry);b.caixa(x,y+2.7*e,z,1.3*e,1.3*e,1.2*e,p,ry);b.caixa(x,y+3.5*e,z-.1*e,1.45*e,.7*e,1.3*e,i%3?'#1B1016':'#4A2A1A',ry);if(rnd(i)<braco)for(const q of[-1,1])b.caixa(x+q*1*e,y+2.2*e,z,.4*e,2.4*e,.4*e,p,ry)});const m=new T.Mesh(b.geo(),k.mS);k.ce.add(m);(k.u[ch]??=[]).push(m)}};
export const pula=(k:Cena3,ch:string,f:number,v=1,h=.8)=>(k.u[ch] as T.Mesh[]).forEach((m,g)=>{m.position.y=Math.abs(Math.sin(f*.2*v+g*1.1))*h});
export const feixe=(k:Cena3,ch:string,cor:string,h=40,r=4,op=.26)=>{if(!k.u[ch]){const g=new T.ConeGeometry(r,h,8,1,true);g.translate(0,-h/2,0);const m=new T.Mesh(g,new T.MeshBasicMaterial({color:new T.Color(...hex(cor)),transparent:true,opacity:op,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide}));k.s.add(m);k.u[ch]=m}k.u[ch].visible=true;return k.u[ch] as T.Mesh};
export const fogo=(k:Cena3,ch:string,x:number,y:number,z:number,e:number,f:number)=>{for(let q=0;q<3;q++){const c=ch+q;if(!k.u[c]){const m=new T.Mesh(new T.ConeGeometry(e*(1-.28*q),e*(2.2-.3*q),5),new T.MeshBasicMaterial({color:new T.Color(...hex(['#FF5A1A','#FF9A1A','#FFE96B'][q]))}));k.s.add(m);k.u[c]=m}k.u[c].position.set(x,y+e,z+q*.12);k.u[c].scale.set(1,1+.25*Math.sin(f/2.3+q*2+x),1)}};
export const cartao=(k:Cena3,ch='cartao')=>obj(k,ch,b=>{b.caixa(0,-.5,0,1.3,.95,.1,'#FFF6E0');b.caixa(-.2,-.02,.06,.3,.3,.06,'#F0283C');b.caixa(.2,-.02,.06,.3,.3,.06,'#F0283C');b.caixa(0,-.26,.06,.5,.3,.06,'#F0283C')});
export const coracao=(k:Cena3,ch='coracao')=>obj(k,ch,b=>{['.##.##.','#######','#######','.#####.','..###..','...#...'].forEach((l,j)=>[...l].forEach((v,i)=>{if(v=='#')b.caixa((i-3)*.36,(5-j)*.36,0,.36,.36,.36,j==1&&i==1?'#FFC0C8':'#F0283C')}))});
export const naMao=(k:Cena3,ch:string,o:T.Group,d:V=[0,0,0])=>{const g=k.bon[ch];g.updateMatrixWorld(true);const p=new T.Vector3(0,-1.25,0);g.userData.mao.localToWorld(p);o.position.set(p.x+d[0],p.y+d[1],p.z+d[2])};
