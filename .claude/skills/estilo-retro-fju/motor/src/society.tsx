// TORNEIO NO SOCIETY: o jovem do moletom olha de fora da grade, falta um no time, ele veste a camisa (blocos), joga a final e ergue o troféu.
// A quadra copia a de verdade: à noite, tela por cima, alambrado, mureta azul, casa amarela, árvores acesas; azul x vermelho.
import * as T from 'three';import {it,rnd,quica} from './lib';import {Malha,tela,hex} from './mundo';import {Tipo,Pose,mistura} from './boneco';import {criaBola} from './historias';
import {V,Hist,Cena3,cria,sv,pop,m3,ki,JOV,poe,some,limpa,festa,parado,falando,andar,arv,predios,placa,obj,torcida,pula,feixe,naMao,Luz} from './motor';
const PI=Math.PI;const AZ='#2878E0',VM='#B81C2C';
export const HERO:Tipo={pele:'#9A5F3C',cabelo:'#1B1016',camisa:AZ,gola:'#EAF4FF',calca:'#141A30',corte:'curto',peito:'FJU'};
const CAP:Tipo={pele:'#E0AC85',cabelo:'#6B3A1C',camisa:AZ,gola:'#EAF4FF',calca:'#141A30',corte:'topete',peito:'FJU'};
const az=(i:number):Tipo=>({pele:['#C98A5E','#6B4129','#9A5F3C','#E0AC85'][i%4],cabelo:i%2?'#1B1016':'#2A1712',camisa:AZ,gola:'#EAF4FF',calca:'#141A30',corte:(['curto','coque','topete'] as const)[i%3],peito:'FJU'});
const vm=(i:number):Tipo=>({pele:['#9A5F3C','#C98A5E','#E0AC85','#6B4129'][i%4],cabelo:'#1B1016',camisa:VM,gola:'#17101A',calca:'#17101A',corte:(['topete','curto','curto'] as const)[i%3]});
const GOL:Tipo={pele:'#C98A5E',cabelo:'#1B1016',camisa:'#F2F0F8',gola:'#8A93A0',calca:'#17101A',corte:'curto'};
// ---------- tempos
export const A0=78,A1=188,A2=240,A3=384,A4=452,A5=524,dSociety=642;
const GX=42,GW=6.4,GH=6.2;          // gol da direita
const monta=()=>cria(['#04060F','#0A1230','#1E3058'],(k,S,L)=>{
 S.caixa(0,-1.2,0,700,.4,700,'#23262E');
 // gramado listrado, linhas
 for(let i=0;i<14;i++)S.caixa(-45.5+i*7,-.5,0,7,.5,58,i%2?'#3E9A3A':'#358A34');for(let i=0;i<260;i++)S.caixa((rnd(i)-.5)*96,-.02,(rnd(i+9)-.5)*56,1.1,.04,.3,i%2?'#4CAE46':'#2F7E30');
 const ln=(x:number,z:number,w:number,d:number)=>S.caixa(x,-.01,z,w,.07,d,'#F4FFF0');for(const q of[-1,1]){ln(0,q*25,84,.4);ln(q*GX,0,.4,50.4);ln(q*(GX-6),q*0+11,12,.35);ln(q*(GX-6),-11,12,.35);ln(q*(GX-12),0,.35,22.3)}ln(0,0,.4,50);for(let i=0;i<20;i++){const a=i/20*6.283;S.caixa(Math.cos(a)*7,-.01,Math.sin(a)*7,.35,.07,2.3,'#F4FFF0',-a)}ln(0,0,1,1);
 // traves
 for(const q of[-1,1]){for(const z of[-GW,GW])S.caixa(q*GX,0,z,.45,GH,.45,'#FFFFFF');S.caixa(q*GX,GH,0,.45,.45,GW*2+.45,'#FFFFFF');for(const z of[-GW,GW]){S.caixa(q*(GX+3),0,z,.2,.2,.2,'#D8D8E0');S.caixa(q*(GX+1.5),GH-.3,z,3,.2,.2,'#D8DCE6')}}
 for(let i=0;i<11;i++)S.caixa(-GX-3,0,-GW+i*1.28,.08,GH-1,.08,'#C8D4DC');for(let i=0;i<5;i++)S.caixa(-GX-3,.6+i*1.2,0,.08,.08,GW*2,'#C8D4DC');
 // mureta, alambrado, tela de cima
 const P='#8893A2';for(const q of[-1,1]){S.caixa(0,-.4,q*29.5,102,1.9,.8,'#35599A');S.caixa(0,1.5,q*29.5,102,.2,1,'#4A74BE');S.caixa(q*50.5,-.4,0,.8,1.9,59,'#35599A');for(let i=0;i<13;i++)S.caixa(-48+i*8,0,q*29.5,.32,21,.32,P);for(let i=0;i<8;i++)S.caixa(q*50.5,0,-28+i*8,.32,21,.32,P);S.caixa(0,10.5,q*29.5,101,.14,.14,P);S.caixa(q*50.5,10.5,0,.14,.14,59,P);S.caixa(0,21,q*29.5,101,.3,.3,P);S.caixa(q*50.5,21,0,.3,.3,59,P)}
 // tela (rede fina) por textura
 const rede=(w:number,h:number,p:V,rx:number,ry:number,op:number,nome:string,esc=1.6)=>{const t=tela(16,16,c=>{c.clearRect(0,0,16,16);c.fillStyle='#C4D0DE';for(let i=0;i<16;i++){c.fillRect(i,i,1,1);c.fillRect(15-i,i,1,1)}});t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(w/esc,h/esc);const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,opacity:op,depthWrite:false,side:T.DoubleSide}));m.position.set(...p);m.rotation.set(rx,ry,0);m.renderOrder=3;k.s.add(m);k.u[nome]=m};
 rede(101,19.5,[0,11.3,-29.5],0,0,.42,'gN');rede(101,19.5,[0,11.3,29.5],0,0,.5,'gS');rede(59,19.5,[50.5,11.3,0],0,PI/2,.42,'gL');rede(59,19.5,[-50.5,11.3,0],0,PI/2,.42,'gO');rede(101,59,[0,21,0],PI/2,0,.34,'gT',3.2);
 // refletores
 for(const x of[-34,0,34])for(const q of[-1,1]){S.caixa(x,0,q*31,.8,25,.8,'#6A7484');S.caixa(x,24,q*30.4,6,2.6,1,'#3A4252');for(let i=0;i<3;i++)L.caixa(x-1.9+i*1.9,24.3,q*29.8,1.5,2,.3,'#FFFBE4')}
 // rua: casa amarela, galpões, vans, árvores acesas
 S.caixa(0,-.8,-46,300,.5,26,'#2C2E38');S.caixa(0,-.6,-34,300,.7,3,'#5A5E6A');for(let i=0;i<14;i++)S.caixa(-90+i*14,-.28,-46,5,.05,.5,'#C8B050');
 S.caixa(-24,0,-68,44,15,16,'#C9A24A');S.caixa(-24,15,-68,46,1,17,'#E2C070');for(let i=0;i<5;i++){S.caixa(-41+i*8.6,0,-59.8,6,7.4,.4,i%2?'#7A5A2A':'#5A4426');L.caixa(-41+i*8.6,10,-59.8,3,2.6,.3,i%3?'#FFE2A0':'#6A5430')}
 S.caixa(24,0,-70,40,20,16,'#4A5A7A');S.caixa(24,20,-70,42,1,17,'#6A7A9A');for(let i=0;i<4;i++){L.caixa(10+i*9,0,-61.7,6.6,6,.3,i%2?'#BFE0F0':'#FFE9B8');L.caixa(10+i*9,12,-61.7,3.4,3,.3,i==2?'#33405A':'#FFD98A')}S.caixa(24,7,-61,38,1,2,'#C8402E');
 for(const [x,c]of[[-8,'#E8ECF2'],[14,'#E8ECF2'],[36,'#5A6A8A'],[-46,'#B8BEC8']] as [number,string][]){S.caixa(x,.6,-40,11,4.6,5,c);S.caixa(x-.4,3,-37.4,8.4,1.7,.2,'#1B2A4A');for(const q of[-3.4,3.4])S.caixa(x+q,-.3,-38,2,2,1.6,'#140B1E')}
 for(const [x,z,e]of[[-36,-36,1.7],[4,-35.5,1.9],[28,-36,1.5],[60,-14,2],[62,10,1.8],[-62,-8,2.1],[-61,16,1.7]] as V[])arv(S,x,z,e*1.5,['#5E8A2A','#8FB53A','#B8CE4A']);predios(S,L,-120,['#141C38','#1A2444','#101830'],'#FFD98A',34,20);
 for(const [x,z,e]of[[-26,44,2.6],[9,46,3],[30,43,2.4],[-8,52,2.6]] as V[])arv(S,x,z,e,['#5E8A2A','#8FB53A','#B8CE4A']);for(let i=0;i<9;i++){const h=12+rnd(i+3)*12;S.caixa(-64+i*16,0,64,15,h,10,['#8A6A3A','#4A5A7A','#6A4A5A','#3E4E6E'][i%4]);for(let y=4;y<h-3;y+=5)for(const q of[-4,0,4])(rnd(i*7+y+q)>.45?L:S).caixa(-64+i*16+q,y,58.8,2.2,2.4,.3,rnd(i*7+y+q)>.45?'#FFE2A0':'#2A2E48')}S.caixa(0,-.7,40,300,.6,18,'#4A4E5C');
 // plateia encostada na grade
 const Q:V[]=[];for(let i=0;i<34;i++)if(rnd(i*3)>.16)Q.push([-46+i*2.8,-.3,-31.6-(i%3)*.9]);torcida(k,'tor',Q,[AZ,'#F4EFE6',VM,AZ,'#2A2E3A',AZ],1,0,.55);
 const Q2:V[]=[];for(let i=0;i<18;i++)if(rnd(i*5)>.2)Q2.push([53+(i%3),-.3,-25+i*2.9]);torcida(k,'tor2',Q2,[AZ,'#F4EFE6',AZ,VM],1,-PI/2,.55);
 // rede do gol da direita: linhas que afundam onde a bola bate
 const N=15,M=8,pt=(i:number,j:number):V=>[GX+3-(j/M)*(j/M)*1.6,j/M*(GH-.1),-GW+i/N*GW*2];const pr:number[]=[];const li=(a:V,b:V)=>pr.push(...a,...b);for(let i=0;i<=N;i++)for(let j=0;j<=M;j++){if(i<N)li(pt(i,j),pt(i+1,j));if(j<M)li(pt(i,j),pt(i,j+1))}for(let i=0;i<=N;i+=1){const a=pt(i,M);li(a,[GX,GH,a[2]])}for(const z of[-GW,GW])for(let j=0;j<=M;j++)li([pt(0,j)[0],pt(0,j)[1],z],[GX,pt(0,j)[1],z]);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pr.slice(),3));k.s.add(new T.LineSegments(g,new T.LineBasicMaterial({color:new T.Color(.86,.92,.98)})));k.u.net={g,base:pr};
 const bo=criaBola(k.mS);k.s.add(bo);k.u.bola=bo;const so=new T.Mesh(new T.CircleGeometry(.8,10),new T.MeshBasicMaterial({color:0x061408,transparent:true,opacity:.5,depthWrite:false}));so.rotation.x=-PI/2;k.s.add(so);k.u.sb=so;
});
const estufa=(k:Cena3,p:V,q:number)=>{const {g,base}=k.u.net,a=g.attributes.position.array as Float32Array;for(let i=0;i<base.length;i+=3){const d=Math.hypot(base[i+1]-p[1],base[i+2]-p[2]),w=Math.max(0,(base[i]-GX)/3);a[i]=base[i]+q*2.4*w*Math.exp(-d*d/5);a[i+1]=base[i+1]+(p[1]-base[i+1])*q*.12*w*Math.exp(-d*d/8);a[i+2]=base[i+2]}g.attributes.position.needsUpdate=true};
const bola=(k:Cena3,p:V,f:number,e=1)=>{k.u.bola.visible=k.u.sb.visible=true;k.u.bola.position.set(...p);k.u.bola.scale.setScalar(e);k.u.bola.rotation.set(f*.21,f*.05,-f*.38);k.u.sb.position.set(p[0],.08,p[2]);k.u.sb.scale.setScalar(Math.max(.4,1-p[1]*.08))};
// caminho por pontos [quadro,x,z] e corrida virada para onde vai
type Pt=[number,number,number];
const cam=(g:number,P:Pt[]):[number,number]=>{if(g<=P[0][0])return[P[0][1],P[0][2]];for(let i=0;i<P.length-1;i++)if(g<=P[i+1][0]){const a=P[i],b=P[i+1],c=P[i-1]??a,d=P[i+2]??b,u=(g-a[0])/(b[0]-a[0]),h=(n:1|2)=>{const m0=(b[n]-c[n])/Math.max(1,b[0]-c[0])*(b[0]-a[0]),m1=(d[n]-a[n])/Math.max(1,d[0]-a[0])*(b[0]-a[0]);return(2*u*u*u-3*u*u+1)*a[n]+(u*u*u-2*u*u+u)*m0+(-2*u*u*u+3*u*u)*b[n]+(u*u*u-u*u)*m1};return[h(1),h(2)]}const z=P[P.length-1];return[z[1],z[2]]};
const corre=(k:Cena3,ch:string,t:Tipo,P:Pt[],g:number,olha:[number,number],ex:Pose={},i=0)=>{const a=cam(g,P),b=cam(g+2,P),dx=b[0]-a[0],dz=b[1]-a[1],v=Math.hypot(dx,dz)/2,mov=v>.06;const ry=mov?Math.atan2(dx,dz):Math.atan2(olha[0]-a[0],olha[1]-a[1]);const p:Pose=mov?{...andar(g+i*3,Math.min(2.1,.8+v*2.6)),tr:.12+Math.min(.2,v*.35)}:{q:1.8,tr:.1,pE:[-.3,.4],pD:[-.3,.4],...{bE:[-.4,-.5,.25],bD:[-.4,-.5,.25]}};return poe(k,ch,t,{...p,x:a[0],z:a[1],ry,boca:i%3==0?3:0,...ex})};
// ---------- troféu de verdade: duas colunas pretas, losango e placa em neon
const NEON=(c:CanvasRenderingContext2D,W:number,H:number)=>{c.textAlign='center';c.textBaseline='middle';const t=(s:string,y:number,q:number,cor:string)=>{c.font=`${q}px Jersey`;c.fillStyle='#000';c.fillText(s,W/2+2,y+2);c.fillStyle=cor;c.fillText(s,W/2,y)};return t};
export const trofeu=(k:Cena3)=>{if(!k.u.trof){const g=new T.Group(),b=new Malha(),pr='#17151F',p2='#2A2736';b.caixa(0,0,0,3.3,.4,1.5,pr);b.caixa(0,.4,0,3,.08,1.3,p2);for(const q of[-1,1]){b.caixa(q*.78,.4,0,.95,4.6,.55,pr);b.caixa(q*.78,.4,.29,.12,4.4,.03,'#4A4660')}b.caixa(0,1.5,.36,2.7,1.3,.14,'#0E1210');g.add(new T.Mesh(b.geo(),k.mS));
  const lo=new Malha();lo.caixa(0,-1.42,0,2.84,2.84,.42,pr);const l=new T.Mesh(lo.geo(),k.mS);l.rotation.z=PI/4;l.position.set(0,5.1,.05);g.add(l);
  const tx=tela(192,192,c=>{c.fillStyle='#141A16';c.save();c.translate(96,96);c.rotate(PI/4);c.fillRect(-62,-62,124,124);c.strokeStyle='#B9E02B';c.lineWidth=5;c.strokeRect(-62,-62,124,124);c.restore();const t=NEON(c,192,192);c.fillStyle='#FFD21F';for(const [x,h]of[[-9,7],[-3,11],[3,7]])c.fillRect(96+x,38-h,5,h);c.fillRect(87,38,17,4);t('TORNEIO',64,36,'#B9E02B');t('NO SOCIETY',89,32,'#FF5AB8');t('CAMPEÃO',117,40,'#D8F04A');t('2026',145,26,'#FFFFFF')});
  const pq=tela(160,72,c=>{c.fillStyle='#141A16';c.fillRect(0,0,160,72);c.strokeStyle='#F0298B';c.lineWidth=4;c.strokeRect(2,2,156,68);const t=NEON(c,160,72);t('CAMPEÃO',26,44,'#D8F04A');t('FJU 2026',54,28,'#22D3E6')});
  for(const [m,w,h,y,z]of[[tx,4.05,4.05,5.1,.3],[pq,2.6,1.17,2.14,.44]] as [T.Texture,number,number,number,number][]){m.magFilter=T.LinearFilter;const o=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:m,alphaTest:.4,side:T.DoubleSide}));o.position.set(0,y,z);g.add(o)}
  k.s.add(g);k.u.trof=g}k.u.trof.visible=true;return k.u.trof as T.Group};
export const confete=(k:Cena3,f:number,n:number,p:V,r:number,h=16)=>{for(let i=0;i<n;i++){const o=obj(k,'cf'+i,b=>b.caixa(0,0,0,.36,.36,.1,['#F0298B','#FFD21F','#22D3E6','#B9E02B','#FFF0D9','#2878E0'][i%6]));o.visible=f>=0;o.position.set(p[0]+(rnd(i)-.5)*r+Math.sin(f*.1+i)*.7,h-((f*.2+rnd(i+3)*h)%h),p[2]+(rnd(i+6)-.5)*r*.7);o.rotation.set(f*.2+i,f*.13+i,0)}};
const some2=(k:Cena3)=>{k.u.bola.visible=k.u.sb.visible=false;if(k.u.trof)k.u.trof.visible=false;for(let i=0;i<90;i++)if(k.u['cf'+i])k.u['cf'+i].visible=false;for(let i=0;i<46;i++)if(k.u['bl'+i])k.u['bl'+i].visible=false;for(let i=0;i<8;i++)if(k.u['ra'+i])k.u['ra'+i].visible=false};
const luzes=(k:Cena3,on:number[])=>[-34,0,34].forEach((x,i)=>[-1,1].forEach((q,j)=>{const m=feixe(k,'fx'+i+j,'#FFF6D0',30,9,.045);m.position.set(x,25,q*29);m.rotation.set(q*.62,0,0);m.visible=on[i]>.5}));
// ---------- a partida: quem passa para quem
const MB1:Pt[]=[[0,-15,3],[14,-13,3],[60,6,11],[110,17,15],[144,23,14]],MB2:Pt[]=[[0,-8,-13],[18,-1,-12],[46,11,-12],[80,20,-15],[144,31,-13]],MH:Pt[]=[[0,-4,9],[30,4,7],[62,14,2],[76,18,2.6],[88,22,8],[104,26.5,6.6],[126,30,1.5],[144,31.6,.6]];
const MR1:Pt[]=[[0,2,-16],[34,9,-10.5],[46,11.4,-10],[60,12,-6],[100,20,-4],[144,29,-5]],MR2:Pt[]=[[0,16,6],[50,23,4],[76,21.4,3],[88,20,4.4],[96,20.4,5],[144,28,7]],MR3:Pt[]=[[0,-9,5],[40,-2,5],[100,10,10],[144,17,11]];
const pas=(g:number):V=>{ // bola
 const no=(P:Pt[],d=1.3):V=>{const a=cam(g,P),b=cam(g+2,P),l=Math.hypot(b[0]-a[0],b[1]-a[1])+.001;return[a[0]+(b[0]-a[0])/l*(d+.45*Math.sin(g*.55)),.75,a[1]+(b[1]-a[1])/l*(d+.45*Math.sin(g*.55))]};
 const voa=(a:V,b:V,u:number,h:number):V=>[a[0]+(b[0]-a[0])*u,.75+Math.sin(u*PI)*h,a[2]+(b[2]-a[2])*u];const em=(P:Pt[],q:number):V=>{const a=cam(q,P);return[a[0]+1.2,.75,a[1]]};
 if(g<10)return no(MB1,1.2);if(g<24)return voa(em(MB1,10),em(MB2,24),(g-10)/14,.5);if(g<45)return no(MB2);if(g<64)return voa(em(MB2,45),em(MH,64),(g-45)/19,5.2);return no(MH)};
export const society:Hist={monta,q:(f,k)=>{limpa(k);some2(k);estufa(k,[0,3,0],0);k.u.gS.visible=false;pula(k,'tor',f,f>=A4?1.8:1,f>=A4?1.5:.7);pula(k,'tor2',f,f>=A4?1.8:1,f>=A4?1.5:.7);
  // 1. as luzes acendem, a câmera desce sobre a quadra
  if(f<A0){const on=[f>=8?1:0,f>=16?1:0,f>=24?1:0];luzes(k,on);const n=(on[0]+on[1]+on[2])/3,q=ki(f,0,A0),e=pop(ki(f,18,A0));k.u.gS.visible=false;const jg=(i:number,t:Tipo,x:number,z:number)=>corre(k,'j'+i,t,[[0,x,z],[40,x+(rnd(i)-.5)*9,z+(rnd(i+4)-.5)*7],[80,x+(rnd(i+2)-.5)*9,z+(rnd(i+6)-.5)*7]],f,[0,0],{},i);
   [[-24,-6],[-18,9],[-9,-12],[-7,4]].forEach(([x,z],i)=>jg(i,az(i),x,z));[[8,-5],[12,10],[20,-12],[24,3]].forEach(([x,z],i)=>jg(i+4,vm(i),x,z));bola(k,[-3+Math.sin(f/9)*9,.75+Math.abs(Math.sin(f/7))*2.4,Math.cos(f/11)*6],f);
   const pi=f<30&&((f>=8&&f<10)||(f>=16&&f<18)||(f>=24&&f<27));return{cam:m3(m3([-58,46,66],[-30,34,50],sv(q)),[-6,17.5,30],e*e),ol:m3([4,-2,-12],[2,3,-9],e),fov:52,luz:{tom:[.34+.68*n+(pi?.2:0),.36+.66*n+(pi?.2:0),.62+.40*n+(pi?.2:0)],foco:.25*(1-n),raio:.9}}}
  luzes(k,[1,1,1]);
  // 2. na grade: ele de fora, "falta um no time", a camisa chega em blocos
  if(f<A1){const g=f-A0;k.u.gS.visible=g<66;const E=66;
   if(g<E){const q=ki(g,0,E),v=sv(ki(g,34,46));poe(k,'jov',JOV,{x:-3.8,z:31.4,ry:PI-.16+.02*v,cb:.2-.34*v,cy:-.3*(1-v),bE:[-2.0,-.5,.12],bD:[-2.0,-.5,.12],tr:.06,boca:v>.5?1:3,pisca:g%44<3});
    const c=ki(g,4,28);poe(k,'cap',CAP,{...(c<1?andar(g,1.5):{}),x:5-c*5.3,z:23+c*2.6,ry:c<1?-1.1:-.62,boca:c>=1&&g<60?(Math.floor(g/4)%2?1:2):2,...(c>=1?{bD:[-1.9+.5*Math.sin(g*.42),-.4-.5*Math.sin(g*.42),.3],bE:[-.3,-.5],tr:.06}:{})});
    poe(k,'t0',{...az(2),camisa:'#F4EFE6',peito:undefined},{...parado(g,1),x:-9,z:33.5,ry:PI-.3});poe(k,'t1',{...az(1),camisa:'#2A2E3A',peito:undefined},{...parado(g,2),x:3.4,z:34.4,ry:PI+.2});
    return{cam:m3([-4.4,4.5,18.4],[-3.2,4.7,20.8],sv(q)),ol:m3([-2.6,4.2,32],[-3.0,4.4,32],q),fov:46,luz:{fr:.35*(1-v),ct:[-3.8,4.4,31.4],tom:[1.2,1.2,1.28]}}}
   // corte para dentro: veste
   const h=g-E,e=ki(h,5,17);const on=e>=1;poe(k,on?'hero':'jov',on?HERO:JOV,{x:0,z:20,ry:.08,bE:[-.5-1.2*Math.sin(e*PI),-.4,.55],bD:[-.5-1.2*Math.sin(e*PI),-.4,.55],cb:-.1,boca:on?1:2,y:on?Math.max(0,Math.sin(ki(h,17,28)*PI))*1.6:0,...(on&&h>18?{bD:[-2.9,-.2,.2],bE:[-2.9,-.2,.2]}:{})});poe(k,'cap',CAP,{...festa(h,1),x:4.4,z:18.6,ry:-.5,boca:1});poe(k,'j0',az(0),{...festa(h,2),x:-4.8,z:18,ry:.5});poe(k,'j1',az(1),{...festa(h,3),x:-8.2,z:15.6,ry:.5});
   for(let i=0;i<46;i++){const o=obj(k,'bl'+i,b=>b.caixa(0,0,0,.55,.55,.55,[AZ,'#EAF4FF','#1E5AB8'][i%3])),t=ki(h,1+rnd(i)*7,8+rnd(i)*8),a=rnd(i+5)*6.283,r=7*(1-t);o.visible=t>0&&t<1;o.position.set(Math.cos(a)*r+(rnd(i+2)-.5)*1.8*t,3+(rnd(i+8)-.2)*7*(1-t)+(rnd(i+3)-.4)*1.6*t,20.5+Math.sin(a)*r*.6);o.rotation.set(h*.3+i,h*.2,0)}
   const fl=h>=16&&h<21?(21-h)/5:0;return{cam:m3([-2.4,3.4,28.6],[1.1,3.9,27.9],pop(ki(h,0,32))),ol:[0,4.0,18],fov:53,luz:{cl:fl*.8,corCl:[.85,.95,1]}}}
  // 3. frente a frente
  if(f<A2){const g=f-A1,q=ki(g,0,52);[['hero',HERO],['cap',CAP],['j0',az(0)],['j1',az(1)],['j2',az(2)]].forEach(([c,t]:any,i)=>poe(k,c,t,{x:-7.4-Math.abs(i-0)*.35,z:9-i*4.2,ry:PI/2-.12,bE:[.05,-1.2,.35],bD:[.05,-1.2,.35],cb:-.06,cy:.05*Math.sin(g/9+i),boca:i%2?0:3,pisca:(g+i*13)%47<3}));[0,1,2,3,4].forEach(i=>poe(k,'v'+i,vm(i),{x:7.4+i*.2,z:9-i*4.2,ry:-PI/2+.12,bE:[.05,-1.2,.35],bD:[.05,-1.2,.35],cb:-.06,cy:.05*Math.sin(g/8+i),boca:i%2?0:3,pisca:(g+i*9)%51<3}));bola(k,[0,.95,9.5],0,1.25);
   return{cam:m3([-3.4,2.0,24.5],[3.2,2.8,22.4],sv(q)),ol:m3([-.6,4.1,4],[.4,4,4],q),fov:58,luz:{foco:.42,raio:1,ct:[.5,.52]}}}
  // 4. a partida
  if(f<A3){const g=f-A2,b=pas(g);bola(k,b,f);const O:[number,number]=[b[0],b[2]];corre(k,'cap',CAP,MB1,g,O,{},1);corre(k,'j0',az(0),MB2,g,O,g>=43&&g<49?{pD:[-1.2,.1],tr:-.1}:{},2);corre(k,'hero',HERO,MH,g,O,{boca:0},4);corre(k,'j1',az(1),[[0,-22,-4],[60,-6,-3],[144,12,-6]],g,O,{},5);
   corre(k,'v0',vm(0),MR1,g,O,g>=44&&g<58?{q:.75,tr:-.5,pE:[-1.5,.2],pD:[-1.2,.9],bE:[.6,-.3,.6],bD:[.6,-.3,.6],boca:1}:{},7);corre(k,'v1',vm(1),MR2,g,O,g>=80&&g<100?{tr:.35,q:1.55,bE:[-.9,-.2,1.1],bD:[-.9,-.2,1.1],boca:1}:{},8);corre(k,'v2',vm(2),MR3,g,O,{},9);corre(k,'v3',vm(3),[[0,30,-6],[80,33,-3],[118,33,-3.5],[144,35,-4.2]],g,O,{},10);poe(k,'gol',GOL,{x:GX-1.6,z:Math.max(-3,Math.min(3,b[2]*.35)),ry:-PI/2,q:1.7,tr:.15,bE:[-1,-.3,.8],bD:[-1,-.3,.8]});
   if(g<62){const x=cam(Math.max(0,g-4),[[0,-12,0],[24,-1,0],[62,12,0]])[0],q=ki(g,0,62);return{cam:[x+1.5-3*q,13.5-3*q,28.6-4*q],ol:[x+2.5,2.4,-3+.15*b[2]],fov:46,luz:{tom:[1.02,1.03,1]}}}
   const H=cam(Math.max(62,g-3),MH),e=sv(ki(g,62,144)),l=1-Math.pow(1-ki(g,62,76),3);return{cam:m3([H[0]+15,5.4,H[1]+10],[H[0]+9.4-1.6*e,3.1,H[1]+8.4-2.2*e],l),ol:[H[0]+.6,3.3-.2*e,H[1]],fov:50,luz:{tom:[1.03,1.03,1]}}}
  // 5. o chute: câmera lenta, a câmera viaja com a bola até a rede
  if(f<A4){const g=f-A3,K=16,HX=31.6,HZ=.6,a:V=[HX+2.1,.75,HZ+.2],z:V=[GX+3.4,4.55,-4.6];const u=ki(g,K,K+30),p:V=[a[0]+(z[0]-a[0])*u,a[1]+(z[1]-a[1])*u+Math.sin(u*PI)*1.2,a[2]+(z[2]-a[2])*u+Math.sin(u*PI)*2.2],bt=ki(g,K+30,K+33),ca=ki(g,K+34,K+50);const pb:V=u<1?p:[z[0]+.7*Math.sin(bt*PI/2)-ca*1.2,z[1]-ca*ca*3.7,z[2]];bola(k,pb,g*2.2);estufa(k,z,u<1?0:Math.sin(Math.min(1,bt)*PI/2)*(1-.75*ca));
   const ch=ki(g,3,K),ac=ki(g,K-3,K+8);poe(k,'hero',HERO,{x:HX-2.6*(1-ch),z:HZ+1.4*(1-ch),ry:PI/2+.35,pD:[g<K-1?.95*sv(ki(g,5,K-2)):.95-2.5*sv(ac),g<K-1?1.3*sv(ki(g,5,K-2)):1.3*(1-sv(ac))+.05],pE:[-.15,.3],bE:[-1.3*sv(ch),-.2,.6],bD:[.8*sv(ch),-.3,.5],tr:-.1+.28*sv(ac),cb:.15,boca:3,y:.3*Math.sin(ac*PI)});
   poe(k,'v3',vm(3),{x:38.2,z:3.4-ki(g,6,26)*.9,ry:-PI/2-.2,pD:[-1.3*sv(ki(g,10,24)),.1],q:1.2,tr:-.3,bE:[-.6,-.2,1],bD:[-.6,-.2,1],boca:1});poe(k,'v0',vm(0),{x:25,z:-11,ry:PI/2,...andar(g,.7)});poe(k,'cap',CAP,{x:30,z:12,ry:PI/2+.3,...(u>=1?festa(g,1):andar(g,.6))});
   const s=sv(ki(g,K+4,K+27));poe(k,'gol',GOL,{x:GX-1.4,z:.6-1.9*s,ry:-PI/2,y:Math.sin(ki(g,K+4,K+34)*PI)*1.6,q:1.8,bE:[-2.7,-.05,.4],bD:[-2.7,-.05,.7],pE:[-.2,.7],pD:[.2,.3],boca:1});k.bon.gol.rotation.set(1.02*s,-PI/2,0);k.bon.gol.rotation.order='YXZ';
   let cm:V,ol:V,fov=50;if(g<K+2){const q=sv(ki(g,0,K+2));cm=m3([HX+4.6,1.5,HZ+9.4],[HX+5.4,1.3,HZ+7.2],q);ol=m3([HX-.6,2.8,HZ],[HX+.8,2.2,HZ],q);fov=50}else{const w=sv(ki(g,K+2,K+30));cm=m3([HX-3.4,2.2,-4.8],[GX-5.4,3.5,-6.0],w);ol=m3([HX+6,2.2,1.6],[GX+3,3.9,-3.9],w);fov=54-6*w;if(u>=1){const t=Math.max(0,1-(g-K-30)/14);cm=[cm[0]+Math.sin(g*2.4)*.28*t,cm[1]+Math.cos(g*3.1)*.28*t,cm[2]]}}
   const fl=g>=K+30&&g<K+34?(K+34-g)/4*.7:0;return{cam:cm,ol,fov,luz:{cl:fl,tom:g<K?[.94,.98,1.1]:[1.04,1.03,1],foco:g<K?.45:.18,raio:.8,ct:pb}}}
  // 6. comemoração: corre para a câmera, o time pula em cima, a torcida invade
  if(f<A5){const g=f-A4,q=ki(g,0,72),ch=ki(g,0,34),px=18-14*pop(ch),pz=2+9*pop(ch);const j=g>=34;poe(k,'hero',HERO,j?{...festa(g,0,1.2),x:px,z:pz,ry:.15,y:1.5+Math.abs(Math.sin(g*.3))*.9,boca:1}:{...andar(g,2),x:px,z:pz,ry:-.75,bE:[-.2,-.1,1.45],bD:[-.2,-.1,1.45],boca:1,cb:-.2});
   [['cap',CAP,26,1],['j0',az(0),25,-7],['j1',az(1),22,-10],['j2',az(2),30,-3]].forEach(([c,t,x0,z0]:any,i)=>{const u=pop(ki(g,2+i*3,40+i*3)),D=[[3,.6],[-2.9,.4],[-1.4,-2.4],[1.8,-2.6]][i],x=x0+(4+D[0]-x0)*u,z=z0+(11+D[1]-z0)*u;poe(k,c,t,{...(u<.97?andar(g+i*4,1.9):festa(g,i,1.2)),x,z,ry:u<.97?-.8:-D[0]*.12,boca:1,...(u<.97?{bE:[-2.6,-.2,.3]}:{})})});
   for(let i=0;i<9;i++){const L2=i%2?1:-1,u=pop(ki(g,20+i*2,60+i*2)),x=4+L2*(26-(20.2-(i%3)*2-i*.5)*u),z=[-6,3,-10,7,-3,-8,1,-5,9][i]*(1-.25*u)+6*u;if(g>=18+i*2)poe(k,'t'+i,{...az(i),camisa:['#F4EFE6',AZ,'#2A2E3A','#F4EFE6',AZ][i%5],peito:undefined},{...(u<.97?andar(g+i*5,1.8):festa(g,i)),x,z,ry:u<.97?-L2*PI/2:-L2*.5,boca:1,bE:[-2.6,-.2,.4]})}
   confete(k,g-24,60,[4,0,10],34,15);return{cam:m3([12,2.2,15.5],[1.4,3.4,22],sv(ki(g,0,46))),ol:m3([15.6,3.8,3],[3.8,4.4,8],sv(ki(g,0,40))),fov:54,luz:{tom:[1.08,1.06,1]}}}
  // 7. o troféu
  const g=f-A5,q=ki(g,0,dSociety-A5),up=sv(ki(g,34,50));S7(k,g,up);const c0:V=[.7,5.4,11.4],l0:V=[0,5.0,4],p=sv(ki(g,16,58));const a=.25+g*.0052,r=17.5;const c1:V=[Math.sin(a)*r,4.4,2+Math.cos(a)*r],l1:V=[0,6,1.5];
  return{cam:m3(c0,c1,p),ol:m3(l0,l1,p),fov:46+8*p,luz:{cl:g>=48&&g<53?(53-g)/5*.6:0,foco:.35*(1-p),raio:.9,tom:[1.08,1.05,1]}}},
 por:(c,f)=>{ // riscos de velocidade no chute
  const g=f-A3-16;if(g>=2&&g<28)for(let i=0;i<26;i++){const a=rnd(i+Math.floor(g/2)*7)*6.283,r=150+rnd(i*3+g)*70,l=20+rnd(i+g)*50;c.strokeStyle=i%3?'rgba(255,255,255,.75)':'rgba(150,200,255,.7)';c.lineWidth=2;c.beginPath();c.moveTo(Math.round(240+Math.cos(a)*r),Math.round(135+Math.sin(a)*r*.62));c.lineTo(Math.round(240+Math.cos(a)*(r+l)),Math.round(135+Math.sin(a)*(r+l)*.62));c.stroke()}}};
const S7=(k:Cena3,g:number,up:number)=>{const b=obj(k,'pod',m=>{m.caixa(0,0,2,9,1.1,4,'#1B2A5A');m.caixa(0,1.1,2,9.3,.25,4.3,'#FFD21F');for(let i=0;i<5;i++)m.caixa(-3.4+i*1.7,.35,4.02,.9,.4,.1,i%2?'#F0298B':'#22D3E6')});b.visible=true;
 poe(k,'hero',HERO,{x:0,z:2.4,y:1.35+(up>=1?Math.abs(Math.sin(g*.26))*.7:0),ry:0,bE:[-1.05-1.85*up,-.25+.13*up,-.05],bD:[-1.05-1.85*up,-.25+.13*up,-.05],cb:-.05-.2*up,tr:-.04,boca:up>.3?1:2});const y=k.bon.hero.position.y,t=trofeu(k);t.scale.setScalar(.5+.12*up);t.position.set(0,y+.95+5.75*up,2.4+1.75-1.45*up*up-(-.9)*Math.sin(up*PI));t.rotation.set(-.05,.04*Math.sin(g/9),0);
 [['cap',CAP,3.5,1.6],['j0',az(0),-3.5,1.6],['j1',az(1),-6.4,.4],['j2',az(2),6.4,.4],['j3',az(3),9,-1.2],['c4',az(5),-9,-1.2]].forEach(([c,ti,x,z]:any,i)=>poe(k,c,ti,{...(up>.4?festa(g,i+1):{...parado(g,i),bE:[-1.2,-1.2,0],bD:[-1.2,-1.2+.5*Math.sin(g*.6+i),0]}),x,z,ry:-x*.035,boca:up>.4?1:2}));if(up>.6)confete(k,g-46,80,[0,0,4],30,18)};
// ================= depois dos vídeos reais: ele entrega o troféu para quem assiste
export const dProximo=132;
export const proximo:Hist={monta,q:(f,k)=>{limpa(k);some2(k);estufa(k,[0,3,0],0);k.u.gS.visible=false;luzes(k,[1,1,1]);pula(k,'tor',f,1.3,1);pula(k,'tor2',f,1.3,1);const q=ki(f,0,dProximo),e=sv(ki(f,28,52));
  poe(k,'hero',HERO,{x:0,z:3+1.6*e,ry:.02,bE:[-1.05-.35*e,-.22,-.05],bD:[-1.05-.35*e,-.22,-.05],tr:.1*e,cb:-.04,boca:f<34?2:f<112?(Math.floor(f/4)%2?1:2):2,pisca:f%50<3});const t=trofeu(k);t.scale.setScalar(.5);t.position.set(0,.95+.1*e,3+1.6*e+1.75+.75*e);t.rotation.set(.0,.05*Math.sin(f/10),0);
  [['cap',CAP,-4,1],['j0',az(0),4.1,1],['j1',az(1),-7.4,-.8],['j2',az(2),7.6,-.8],['j3',az(3),-10.8,-2.8],['c4',az(5),11,-2.8]].forEach(([c,ti,x,z]:any,i)=>poe(k,c,ti,{...(i%2?{...parado(f,i),bD:[-1.5+.5*Math.sin(f*.3+i),-.9-.5*Math.sin(f*.3+i),.1],bE:[-.2,-.5]}:festa(f,i,.8)),x,z,ry:-x*.045,boca:1}));bola(k,[2.7,.75,6.6],0);
  return{cam:m3([-1.6,3.4,18.2],[.3,4.1,13.4],sv(q)),ol:m3([0,4.6,0],[0,4.6,0],q),fov:54,luz:{foco:.25,raio:1,tom:[1.06,1.05,1]}}}};
