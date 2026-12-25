import * as THREE from 'three';
import {uniforms,hash,cl,ss} from './vox.js';
import {init} from './shots.js';
const W=1080,H=1920,out=document.getElementById('out').getContext('2d',{alpha:false});
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1;
const cam=new THREE.PerspectiveCamera(36,W/H,1,1800);
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];};
const [sA,cA]=mk(270,480),[prev,cP]=mk(W,H);
let api;
function shotFrame(s,t){uniforms.uTime.value=t;const e=s.run(t,cam)||{};cam.updateProjectionMatrix();R.toneMappingExposure=e.exp??1;R.render(e.scene,cam);return e;}
function grade(ctx,e){ctx.globalCompositeOperation='source-over';ctx.filter=`saturate(${e.sat??1.08}) contrast(${e.con??1.04})`;ctx.drawImage(R.domElement,0,0);ctx.filter='none';
 // brilho suave nas altas luzes
 cA.globalCompositeOperation='copy';cA.filter='none';cA.drawImage(R.domElement,0,0,270,480);cA.globalCompositeOperation='multiply';cA.drawImage(sA,0,0);cA.drawImage(sA,0,0);
 ctx.globalCompositeOperation='screen';ctx.globalAlpha=e.bloom??.32;ctx.filter='blur(16px)';ctx.imageSmoothingQuality='high';ctx.drawImage(sA,0,0,W,H);ctx.filter='none';ctx.globalAlpha=1;
 ctx.globalCompositeOperation='multiply';const g=ctx.createRadialGradient(W/2,H*.46,H*.32,W/2,H*.5,H*.72);const d=1-(e.vig??.32);g.addColorStop(0,'#fff');g.addColorStop(1,`rgb(${255*d|0},${255*d|0},${262*d|0})`);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);ctx.globalCompositeOperation='source-over';
 if(e.black){ctx.fillStyle=`rgba(0,0,0,${e.black})`;ctx.fillRect(0,0,W,H);}if(e.white){ctx.fillStyle=`rgba(255,240,214,${e.white})`;ctx.fillRect(0,0,W,H);}}
function caption(t){const F=api.caps;const c=F.find(c=>t>=c.a&&t<c.b);if(!c)return;const big=c.big;const px=big?104:74,lh=big?1.02:1.14;out.font=`700 ${px}px Pop`;out.textAlign='left';out.textBaseline='alphabetic';out.letterSpacing=big?'-3px':'-1.2px';
 const lines=c.lines,y0=(big?1420:1452)-(lines.length-1)*px*lh/2;const sp=out.measureText(' ').width;
 lines.forEach((L,i)=>{const w=L.map(q=>out.measureText(q.w).width);let x=W/2-(w.reduce((a,b)=>a+b,0)+sp*(L.length-1))/2;L.forEach((q,j)=>{const k=ss(q.t-.06,q.t+.1,t);if(k>0){out.save();out.globalAlpha=k;out.translate(x,y0+i*px*lh+(1-k)*16);
   out.shadowColor='rgba(0,0,0,.62)';out.shadowBlur=22;out.shadowOffsetY=5;out.fillStyle='#fff';out.fillText(q.w,0,0);out.shadowColor='rgba(0,0,0,.85)';out.shadowBlur=5;out.shadowOffsetY=3;out.fillText(q.w,0,0);out.restore();}x+=w[j]+sp;});});}
window.renderAt=t=>{const S=api.shots;let i=S.findIndex(s=>t>=s.a&&t<s.b);if(i<0)i=S.length-1;const s=S[i],T=s.tr||0;
 grade(out,shotFrame(s,t));
 if(T&&t-s.a<T&&i>0){// passagem em blocos: os cubos do plano anterior caem para revelar o novo
  const p=S[i-1];grade(cP,shotFrame(p,Math.min(t,p.b+T)));const n=9,m=16,cs=120,k=(t-s.a)/T;for(let x=0;x<n;x++)for(let y=0;y<m;y++){const d=(s.dir==='up'?(m-1-y)/m:s.dir==='c'?Math.hypot(x-4,(y-7.5))/9.5:y/m)*.55+hash(x,y,i)*.2;const q=cl((k-d)/.26);if(q>=1)continue;const z=1-q*q;const X=x*cs+cs/2,Y=y*cs+cs/2;out.save();out.translate(X,Y+q*q*70);out.rotate(q*(hash(y,x)-.5)*.9);out.globalAlpha=1;if(q>0){out.shadowColor='rgba(0,0,0,.45)';out.shadowBlur=18;}out.drawImage(prev,x*cs,y*cs,cs,cs,-cs/2*z,-cs/2*z,cs*z+(q?0:.5),cs*z+(q?0:.5));out.restore();}}
 if(!window.nocap){const g=out.createLinearGradient(0,1180,0,1920);g.addColorStop(0,'rgba(8,10,18,0)');g.addColorStop(.4,'rgba(8,10,18,.34)');g.addColorStop(1,'rgba(8,10,18,.30)');out.fillStyle=g;out.fillRect(0,1180,W,740);caption(t);}};
window.grab=q=>out.canvas.toDataURL('image/jpeg',q);
api=await init();window.api=api;window.DURATION=api.dur;await Promise.all([document.fonts.load('700 74px Pop','Áção'),document.fonts.load('600 74px Pop')]);window.ready=true;
