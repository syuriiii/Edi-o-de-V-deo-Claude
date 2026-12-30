import {W,H,cl,lerp,ex,eio,back,mk,font,seq,grao} from './util.js';import {gl} from './gl.js';
const B=60/123*4,b=B/4;export const DUR=8.6;let G,c,x,V={},gr=[],TX;
const frag=`
uniform sampler2D D,P;uniform float t,m,mix_,z,pul,q;uniform vec2 cen;
const vec3 K=vec3(.03,.03,.04),C=vec3(.96,.94,.89),A=vec3(.09,.13,1.),R=vec3(1.,.27,.56),Y=vec3(1.,.83,.05);
float aa(float v){float w=fwidth(v)*.9;return smoothstep(-w,w,v);}
vec4 pes(vec2 p){if(p.x<0.||p.x>1.||p.y<0.||p.y>1.)return vec4(0);return texture(P,p);}
vec3 poster(vec3 c,vec3 a,vec3 d,vec3 e){float l=dot(c,vec3(.3,.6,.1));l=smoothstep(.02,.8,l);return l<.5?mix(a,d,l*2.):mix(d,e,l*2.-1.);}
void main(){vec2 r=vec2(uv.x*1080.,uv.y*1920.);vec2 d=(r-cen)/1080.;float R_=length(d),an=atan(d.y,d.x);vec3 col;
 if(m<.5){ // aneis que saem da silhueta
  float s=texture(D,uv).r*4.;float f=mix(s,R_*1080.,smoothstep(150.,900.,s)*.55);float v=sin(f/21.-t*13.);col=mix(K,C,aa(v));
  vec4 p=pes(vec2(r.x/1080.,(r.y-840.)/1080.));col=mix(col,poster(p.rgb,K,vec3(.45),C),p.a);}
 else if(m<1.5){ // espiral
  float l=log(R_+.0001);float v=sin(an*4.+l*17.-t*12.);vec3 f1=mix(A,C,aa(v));float v2=sin(an*4.+l*17.-t*12.+1.1);col=mix(f1,K,(1.-aa(v))*aa(v2)*.999);
  float s=(1.+.05*pul)*z;vec2 pp=(r-vec2(540.,1920.))/s/1080.+vec2(.5,1.);vec4 e=pes(pp+vec2(.0,.0));
  for(int i=3;i>0;i--){float k=float(i);vec2 o=(r-vec2(540.,1920.))/(s*(1.+.13*k*(.6+.4*pul)))/1080.+vec2(.5,1.);float al=pes(o).a;col=mix(col,i==3?C:(i==2?R:K),al);}
  col=mix(col,poster(e.rgb,vec3(.05,.02,.25),R,C),e.a);}
 else if(m<2.5){ // caleidoscopio de rostos
  float n=8.;float a2=an+t*.5;float rr=R_;float k=floor(log(rr/.16)/log(1.72)-q);float ring=.16*pow(1.72,k+q+.5);float dir=mod(k,2.)*2.-1.;a2=an+dir*t*.7+k*.39;float seg=6.2832/n;float id=floor(a2/seg);a2=mod(a2,seg)-seg*.5;vec2 pc=vec2(cos(a2),sin(a2))*rr-vec2(ring,0.);float rad=ring*.212;vec2 lp=vec2(-pc.y,-pc.x)*-1.;lp=vec2(pc.y,-pc.x)/rad;
  float par=mod(id+k,2.);float v=sin(an*16.+dir*t*2.);col=mix(A,vec3(.05,.07,.75),aa(v));float dc=length(pc)/rad;col=mix(col,K,1.-aa(dc-1.16));col=mix(col,par<.5?R:Y,1.-aa(dc-1.));
  vec2 pu=lp*vec2(.33,.33)+vec2(.5,.37);vec4 p=pes(pu);if(dc<1.)col=mix(col,par<.5?poster(p.rgb,vec3(.1,0.,.3),vec3(1.,.12,.5),C):poster(p.rgb,K,vec3(1.,.55,0.),C),p.a);
  float cd=R_/.115;col=mix(col,K,1.-aa(cd-1.1));col=mix(col,C,1.-aa(cd-1.));}
 else { // fila infinita vindo na direcao da camera
  float hy=.36;vec2 g=(r-vec2(540.,hy*1080.))/1080.;float R2=length(g),a2=atan(g.y,g.x);float l=log(R2+.0001);col=mix(A,K,aa(sin(a2*14.+l*5.-t*9.)));col=mix(col,C,1.-aa(R2-.055-.02*pul));
  float ph=fract(q);for(int i=0;i<10;i++){float s=2.3*pow(1.8,float(i)-8.+ph);float idx=mod(float(i)-floor(q)+400.,4.);vec2 pp=vec2(g.x/s+.5,(g.y-.86*s)/s);
   vec3 br=idx<1.?R:idx<2.?C:idx<3.?A:Y;float ol=0.;for(int j=0;j<10;j++){float w=float(j)*.62832;ol=max(ol,pes(pp+.017*vec2(cos(w),sin(w))).a);}if(pp.y>.96)ol=max(ol,step(abs(pp.x-.5),.5));
   vec4 p=pes(vec2(pp.x,min(pp.y,.995)));if(pp.y>1.)p.a*=1.;vec3 pc=poster(p.rgb,vec3(.05,.03,.14),idx<1.?vec3(.8,.08,.42):idx<2.?vec3(.42):idx<3.?vec3(.08,.12,.85):vec3(.95,.5,0.),idx<1.?vec3(1.,.72,.84):idx<2.?C:idx<3.?vec3(.62,.78,1.):vec3(1.,.95,.6));
   float fade=smoothstep(.02,.07,s);col=mix(col,br,ol*fade);col=mix(col,pc,p.a*fade);}
 }
 o=vec4(col,1.);}`;
export async function init(){G=gl(W,H,frag);c=mk();x=c.getContext('2d');await font('T','Archivo-900.ttf');await font('m','JetBrainsMono-700.ttf');for(let i=0;i<6;i++)gr.push(grao(i+21,70))}
export async function prep(n){const t=n/30;const i=t<B?n*1.25:n+10;V.p=await seq('ator_c',i,180,'webp');V.p&&G.tex('P',V.p);let k=((Math.round(i)%358)+358)%358;if(k>179)k=358-k;G.half('D',new Uint16Array(await(await fetch(`/f/ator_d/${String(k+1).padStart(4,'0')}.bin`)).arrayBuffer()),270,480)}
function txt(s,y,w,f,cor='#F5F0E3',ct='#08080A'){if(f<=0)return;x.save();x.font='900 100px T';const m=x.measureText(s).width;const fs=100*w/m;x.font=`900 ${fs}px T`;x.textAlign='center';x.textBaseline='alphabetic';x.translate(W/2,y);x.scale(lerp(1.7,1,ex(f)),lerp(1.7,1,ex(f)));x.globalAlpha=cl(f*5);x.lineJoin='round';x.lineWidth=fs*.17;x.strokeStyle=ct;x.strokeText(s,0,fs*.34);x.fillStyle=cor;x.fillText(s,0,fs*.34);x.restore()}
export async function render(t){const u=t/b,f=u-Math.floor(u+1e-5),pul=Math.pow(1-f,3);let m,q=0,z=1,cy=1290;const F=4*B;
 if(t<B){m=0;cy=1290}else if(t<2*B){m=1;z=1;cy=1130}else if(t<3*B){m=2;cy=960;q=(t-2*B)*.42+.0}else{m=3;cy=960;const v=t-3*B;q=v*1.45+v*v*.4}
 x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;
 if(t>=F){ // fim seco
  const e=t-F;x.fillStyle='#08080A';x.fillRect(0,0,W,H);const r=lerp(1300,0,ex(e/.35));if(r>40){x.fillStyle='#F5F0E3';x.beginPath();x.ellipse(W/2,H/2,1300,r*.8,0,0,7);x.fill()}txt('PISCOU,',830,900,(e-.05)/.25);txt('NÉ?',1100,520,(e-.05)/.25,'#FF4590');return c}
 G.f('t',t);G.f('m',m);G.f('z',z);G.f('pul',pul);G.f('q',q);G.f('cen',540,cy);G.draw();x.drawImage(G.c,0,0);
 if(m===0){txt('NÃO',330,560,(t-0+.06)/.3);txt('PISCA',610,860,(t-b)/.3,'#FF4590')}
 if(m===2){const L=['OLHA','PRA','CÁ','!'];const k=Math.floor((t-2*B)/b+1e-4);txt(L[k],W?960:0,k===3?70:190,(t-2*B-k*b)/.18,'#08080A','#F5F0E3')}
 // palpebra: pisca na troca para o tunel
 for(const T0 of [3*B]){const d=Math.abs(t-T0)/.13;if(d<1){const h=(1-d)*H*.56;x.fillStyle='#08080A';x.beginPath();x.moveTo(0,0);x.lineTo(W,0);x.lineTo(W,h);x.quadraticCurveTo(W/2,h*1.0+120*(1-d),0,h);x.fill();x.beginPath();x.moveTo(0,H);x.lineTo(W,H);x.lineTo(W,H-h);x.quadraticCurveTo(W/2,H-h-120*(1-d),0,H-h);x.fill()}}
 return c}
export function post(a,n){a.save();a.globalCompositeOperation='overlay';a.globalAlpha=.2;a.drawImage(gr[n%6],0,0,W,H);a.restore()}
