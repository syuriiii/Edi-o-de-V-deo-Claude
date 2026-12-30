import {W,H,cl,lerp,ex,eio,back,rng,mk,font,seq} from './util.js';import {gl} from './gl.js';
const B=60/140*4,b=B/4;export const DUR=8.9;let G,bg,X,ov,O,V={},SK=[];
// passe unico: fundo + ecos coloridos + pessoa em xerox + sobreposicao, com falha digital por cima
const frag=`
uniform sampler2D BG,P,E1,E2,E3,E4,OV;uniform float t,m,gl,px,thr,eco,inv,seed,sort_,zm;uniform vec2 off;uniform vec3 c1,c2,c3,c4;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float bay(vec2 p){ivec2 i=ivec2(mod(p,4.));int k=i.x+i.y*4;int B4[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);return(float(B4[k])+.5)/16.;}
vec4 s(sampler2D T,vec2 r){vec2 p=(r-off)/1080./zm+vec2(.5,1.);if(p.x<0.||p.x>1.||p.y<0.||p.y>1.)return vec4(0);return texture(T,p);}
vec4 cena(vec2 r){
 vec3 col=texture(BG,r/vec2(1080.,1920.)).rgb;vec2 q=px>1.?(floor(r/px)+.5)*px:r;
 if(eco>0.){vec2 e=q;float a;a=s(E4,e-vec2(0.)).a;col=mix(col,c4,step(.5,a));a=s(E3,e).a;col=mix(col,c3,step(.5,a));a=s(E2,e).a;col=mix(col,c2,step(.5,a));a=s(E1,e).a;col=mix(col,c1,step(.5,a));}
 vec4 p=s(P,q);float l=dot(p.rgb,vec3(.3,.6,.1));float g=(n2(r*.42+seed*7.)+n2(r*.9-seed*3.)*.6-.8)*.34;float v;
 if(px>1.)v=step(bay(floor(r/px)),smoothstep(thr-.26,thr+.34,l));else v=smoothstep(-.012,.012,l+g-thr);
 vec3 pc=mix(vec3(.03),vec3(.96),v);if(inv>1.5)pc=mix(vec3(.035),vec3(.25,.23,.29),v);else if(inv>.5)pc=1.-pc;float al=smoothstep(.45,.55,p.a);col=mix(col,pc,al);
 vec4 o4=texture(OV,r/vec2(1080.,1920.));col=mix(col,o4.rgb,o4.a);return vec4(col,1.);}
void main(){vec2 r=uv*vec2(1080.,1920.);
 float ln=floor(r.y/ (18.+60.*h(vec2(seed,3.))));float k=h(vec2(ln,seed));float d=(k>1.-gl*.75?(h(vec2(ln,seed+9.))-.5)*520.*gl:0.);
 vec2 bl=floor(r/vec2(180.,90.));if(h(bl+seed*1.7)<gl*.22)r+=(vec2(h(bl+seed),h(bl-seed))-.5)*vec2(400.,160.);
 r.x+=d;float ca=gl*34.+1.6;
 if(sort_>0.){float cx=floor(r.x/9.);float hh=h(vec2(cx,7.));float edge=1920.*(1.-sort_*(.55+.9*hh));if(r.y>edge)r.y=edge-fract((r.y-edge)/2400.)*18.;}
 r=clamp(r,vec2(0.),vec2(1079.,1919.));
 vec3 col;col.r=cena(r+vec2(ca,0)).r;col.g=cena(r).g;col.b=cena(r-vec2(ca,0)).b;
 float dust=step(.9965,h(floor(uv*vec2(540.,960.))+floor(seed*3.)));col=mix(col,1.-col,dust*.7);
 col*=.93+.07*sin(uv.y*1920.*1.5708);
 o=vec4(col,1.);}`;
const BR='#F4F1EA',PT='#09090A';
export async function init(){G=gl(W,H,frag);bg=mk();X=bg.getContext('2d');ov=mk();O=ov.getContext('2d',{willReadFrequently:true});await font('V','ViraisGrotesk-BlackItalic.ttf');await font('A','Archivo-900.ttf');await font('M','Monocraft-400.ttf')}
const PAL=[['#FF6FE0','#35E6FF'],['#B7FF2A','#8E6BFF'],['#FFE600','#FF4FA3'],['#35E6FF','#FF7A2F']];const hx=s=>[1,3,5].map(i=>parseInt(s.substr(i,2),16)/255);
const JAN=[ // pessoa por trecho: [clipe, quadro inicial, zoom, offx, offy]
 ];
export async function prep(n){const t=n/30;let nm='trio',i=(t)*30+24,N=192,e=0;if(t>=2*B&&t<4*B){nm='danca';N=288;i=(t-2*B)*30+(t<3*B?58:112);e=1}else if(t>=4*B){i=(t-4*B)*30+20}else if(t>=B)i=(t-B)*30+92;
  G.tex('P',await seq(nm+'_c',i,N,'webp'));for(let k=1;k<5;k++)G.tex('E'+k,await seq(nm+'_c',Math.max(0,i-(e?k*5:0)),N,'webp'))}
function faixas(t,cor,fundo,tx,alt,al=1){X.fillStyle=fundo;X.fillRect(0,0,W,H);X.save();X.globalAlpha=al;X.fillStyle=cor;X.font=`900 ${alt}px V`;X.textBaseline='alphabetic';const w=X.measureText(tx).width;const lh=alt*.86;for(let r=0;r<H/lh+1;r++){const d=r%2?1:-1;let x=((d*t*330+r*170)%w+w)%w-w;for(;x<W;x+=w)X.fillText(tx,x,(r+.82)*lh)}X.restore()}
function pix(s,y,w,cor,q=6){ // texto em bitmap grosso
  O.save();O.font='100px M';const m=O.measureText(s).width;const c2=mk(Math.ceil(w/q),Math.ceil(w/m*150/q)),z=c2.getContext('2d');const fs=100*w/m/q;z.font=`${fs}px M`;z.textBaseline='middle';z.fillStyle=cor;z.fillText(s,0,c2.height/2);const d=z.getImageData(0,0,c2.width,c2.height);for(let i=3;i<d.data.length;i+=4)d.data[i]=d.data[i]>110?255:0;z.putImageData(d,0,0);O.imageSmoothingEnabled=false;O.drawImage(c2,(W-w)/2,y-c2.height*q/2,c2.width*q,c2.height*q);O.restore()}
function selo(tx,x,y,rot,cor,ct,f){if(f<=0)return;const s=back(f);O.save();O.translate(x,y);O.rotate(rot);O.scale(s,s);O.font='900 58px V';const w=O.measureText(tx).width+56;O.fillStyle=cor;O.fillRect(-w/2,-48,w,96);O.fillStyle=ct;O.textAlign='center';O.textBaseline='middle';O.fillText(tx,0,5);O.restore()}
export async function render(t){const u=t/b+1e-5,k=Math.floor(u),f=u-k;const P={m:0,gl:0,px:0,thr:.34,eco:0,inv:0,sort_:0,zm:1.78,ox:540,oy:2120};O.clearRect(0,0,W,H);
 const p=PAL[k%4];
 if(t<B){faixas(t,BR,PT,'SEM FILTRO ',210,.9);P.thr=.42;P.gl=(k%2?.5:.16)*Math.pow(1-f,2)+.03;P.zm=lerp(1.65,1.9,t/B);if(k===3){P.gl=.3+.7*f;P.sort_=ei(f)*.5}}
 else if(t<2*B){const v=t-B;X.fillStyle=p[0];X.fillRect(0,0,W,H);X.fillStyle=p[1];const r=rng(k+3);for(let i=0;i<26;i++){const q=36;X.fillRect(Math.floor(r()*30)*q,Math.floor(r()*54)*q,q*(1+Math.floor(r()*9)),q*(1+Math.floor(r()*2)))}
   X.fillStyle=PT;X.save();X.font='900 640px V';X.textBaseline='alphabetic';const wd=['SEM','FIL','TRO','!!!'][k-4];const w=X.measureText(wd).width;X.translate(W/2,H*.31);X.scale(Math.min(1.35,1010/w),1.0+.5*(1-ex(f*1.6)));X.textAlign='center';X.fillText(wd,0,0);X.restore();
   P.thr=.27;P.gl=.62*Math.pow(1-f,4);P.zm=1.62+.13*Math.pow(1-f,3)+v*.05;P.oy=2230;P.inv=k===6?1:0;selo('SEM RETOQUE',300,1590,-.12,PT,p[0],(v-b)/.25);selo('100% REAL',800,1745,.08,BR,PT,(v-2*b)/.25)}
 else if(t<3*B){const v=t-2*B;X.fillStyle=PT;X.fillRect(0,0,W,H);X.fillStyle='#1c1c1f';for(let y=0;y<H;y+=48)for(let x=((y/48)%2)*24;x<W;x+=48){X.fillRect(x-3,y-3,6,6)}P.eco=1;P.px=6;P.thr=.36;P.zm=1.16+.03*v;P.ox=540;P.oy=1590;P.gl=.35*Math.pow(1-f,5);P.c=['#35E6FF','#8E6BFF','#FF4FA3','#FFE600'];
   pix('SEM',300,900,BR,9);if(v>=2*b)pix('FILTRO',1745,980,BR,9)}
 else if(t<4*B){const v=t-3*B;faixas(-t*1.25,p[1],p[0],'SEM FILTRO ',330,1);P.eco=1;P.thr=.4;P.zm=1.3+.06*v;P.oy=1660;P.gl=.5*Math.pow(1-f,4);P.c=[BR,p[1]===PAL[0][1]?'#FF4FA3':'#35E6FF',PT,BR];if(k===15){P.sort_=eio(f)*1.1;P.gl=f*.8}}
 else{const v=t-4*B;X.fillStyle=PT;X.fillRect(0,0,W,H);X.fillStyle='#19191c';for(let y=0;y<H;y+=48)for(let x=((y/48)%2)*24;x<W;x+=48)X.fillRect(x-3,y-3,6,6);P.zm=1.9+.05*v;P.oy=2120;P.px=9;P.thr=.4;P.inv=2;const g=ex(v/.3);const CC=['#FF4FA3','#35E6FF','#FFE600'];for(let i=3;i>0;i--){O.globalAlpha=1;pix('SEM',745+i*13*g,980,CC[i-1],10);pix('FILTRO',1175+i*13*g,980,CC[i-1],10)}pix('SEM',745,980,BR,10);pix('FILTRO',1175,980,BR,10);P.gl=Math.max(.85*Math.pow(1-cl(v/.4),2),(Math.floor(v*30)%23<2)?.3:0,v>B*1.0&&v<B*1.0+.1?.5:0);P.sort_=(1-ex(v/.45))*.9}
 G.tex('BG',bg);G.tex('OV',ov);G.f('t',t);for(const q of ['gl','px','thr','eco','inv','sort_','zm'])G.f(q,P[q]);G.f('off',P.ox,P.oy);const s=Math.floor(t*30/2);G.f('seed',(s*.137)%1*9+1);const c=P.c||['#000000','#000000','#000000','#000000'];c.forEach((v,i)=>G.f('c'+(i+1),...hx(v)));
 return G.draw()}
const ei=x=>cl(x)**2;
