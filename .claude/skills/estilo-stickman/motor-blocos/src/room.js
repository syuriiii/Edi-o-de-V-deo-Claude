import * as THREE from 'three';
import {Vox,mesh,mkU,dec,hash,noise,box,lerp,cl,ss} from './vox.js';
import {shutter,sky} from './ext.js';
const pick=(h,a)=>a[Math.floor(h*a.length)%a.length];
const wood=[0xb58257,0xbf8d60,0xaa784e,0xba865a],woodB=[0x7a6553,0x6e5b4b,0x84705d];
export function dustOver(v,U,o={}){const top=new Map();for(const q of v.m.values()){const k=q.x+','+q.z;if(!top.has(k)||top.get(k).y<q.y)top.set(k,q);}const d=new Vox();for(const q of top.values()){const n=noise(q.x*.35+7,q.z*.35);const t=.08+n*.5+hash(q.x,q.z)*.25;d.set(q.x,q.y,q.z,0xb9b1a3,{b:pick(hash(q.x,q.z,4),[0xb9b1a3,0xaaa294,0xc6beb0]),m:1,t,ch:2});}
 const g=mesh(d,U,{s:[1,1,1]});const pos=g.geometry.attributes.position,c=g.geometry.attributes.aC;for(let i=0;i<pos.count;i++){const cy=c.getY(i);pos.setY(i,cy+.5+(pos.getY(i)-cy+.5)*.55);c.setY(i,cy+.5);}return g;}
export function book(){// Bíblia simples, capa marrom sem símbolo
 const g=new THREE.Group();const cov=0x5a3220,pg=0xf3ead4;const half=s=>{const h=new THREE.Group();const c=box(6,.35,8.4,cov);c.position.set(s*3,.17,0);const p=box(5.5,1,7.8,pg);p.position.set(s*2.85,.85,0);h.add(c,p);const l=new THREE.Group();for(let i=0;i<9;i++){const w=i===8?2.6:4.2;const m=box(w,.05,.22,0x8d8170);m.castShadow=false;m.position.set(s*2.85-(4.2-w)/2,1.37,-3+i*.72);l.add(m);}h.add(l);return h;};
 const L=half(-1),R=half(1);const pivL=new THREE.Group();pivL.add(L);g.add(pivL,R);const rib=box(.5,.08,9.6,0xc8432f);rib.position.set(.7,1.42,.6);g.add(rib);
 const sp=box(.9,.36,8.4,cov);sp.position.set(0,.18,0);g.add(sp);g.userData={pivL,rib};
 g.set=k=>{pivL.rotation.z=-Math.PI*k;pivL.position.y=lerp(0,2.75,k);rib.visible=true;rib.position.y=lerp(1.42,1.42,k);};// k=1 fechada
 return g;}
export function makeRoom(){
 const S=new THREE.Scene(),U=mkU(1);const o={S,U};const v=new Vox();
 const W=23,HH=52,D=78;const inW=(x,y)=>Math.abs(x)<=9&&y>=20&&y<=41;
 // trinca: caminho do alto até embaixo
 const cr=new Map();{let x=13;const N=30;for(let i=0;i<N;i++){const y=50-i;x+=(hash(i,3)>.5?1:-1)*(hash(i,9)>.35?1:0);x=cl(x,11,17);cr.set(x+','+y,i/N);if(hash(i,5)>.55)cr.set((x+1)+','+y,i/N+.02);if(i%8===5){const d=hash(i,1)>.5?1:-1;for(let k=1;k<5;k++)cr.set((x+d*k)+','+(y-(k>>1)),i/N+k*.03);}}}
 const wc=(x,y,z)=>pick(hash(x>>1,y>>1,z>>1),[0xefe2ca,0xe9dbc0,0xf2e7d2,0xe6d7ba]);
 const wo=(x,y,z)=>{const n=noise(x*.12+3,y*.12,z*.12);return {b:n>.55?0x7d7c68:(n>.42?0x9a9282:0x958e7c),t:dec(x,y,z)};};
 for(let x=-W;x<=W;x++)for(let y=0;y<=HH;y++){if(inW(x,y))continue;const q=cr.get(x+','+y);if(q!==undefined)v.set(x,y,0,wc(x,y,0),{b:0x3a2c24,m:2,t:q*.85,ch:1});else v.set(x,y,0,y<2?0x9d6a3c:wc(x,y,0),y<2?{b:0x66574a,t:.3}:wo(x,y,0));v.set(x,y,-1,q!==undefined?0x1d1410:0x4a3528,{});v.set(x,y,-2,0x3a2a20,{});}
 for(const s of [-1,1])for(let z=0;z<=D;z++)for(let y=0;y<=HH;y++)v.set(s*(W+1),y,z,y<2?0x9d6a3c:wc(z,y,s*50),y<2?{b:0x66574a,t:.3}:wo(z,y,s*20));
 for(let x=-W-1;x<=W+1;x++)for(let z=-2;z<=D;z++){const pl=(x+30)>>2;v.set(x,0,z,pick(hash(pl,(z+pl*7)>>4),wood),{b:pick(hash(pl,z>>3),woodB),t:dec(x,0,z),j:.05+((x+30)%4===0?.12:0)});v.set(x,HH+1,z,pick(hash(x>>2,z>>4,4),[0x9a6232,0x8d5a2e,0xa56b38]),{b:0x5a4a3e,t:.3});}
 for(const bx of [-16,0,16])v.box(bx-1,bx+1,HH-2,HH,0,D,(x,y,z)=>pick(hash(x,z>>3),[0x7d4e27,0x86552b]),{b:0x4d4036,t:.3});
 // moldura
 for(let x=-11;x<=11;x++){v.box(x,x,42,43,1,1,0xa9713a,{b:0x6a5846,t:.3});v.box(x,x,18,19,1,Math.abs(x)<11?2:1,0xa9713a,{b:0x6a5846,t:.3});}
 S.add(mesh(v,U,{skipBottom:true}));
 // caixilho
 o.frame=new THREE.Group();for(const [w,h,x,y] of [[1,22,0,30.5],[19,1,0,30.5],[19,1,0,37],[19,1,0,24]]){const m=box(w,h,.8,0xf1ead9);m.position.set(x,y,-1);o.frame.add(m);}S.add(o.frame);
 // venezianas internas
 o.shut=[-1,1].map(s=>{const g=shutter(U,10,22);const p=new THREE.Group();p.position.set(s*9.8,20,1.4);g.scale.x=.98;p.add(g);S.add(p);return p;});
 o.setShut=k=>{o.shut[0].rotation.y=lerp(0,-Math.PI*.86,k);o.shut[1].rotation.y=lerp(Math.PI,Math.PI*1.86,k);};
 // sofá
 const furn=(f,name)=>{const m=mesh(f,U);const d=dustOver(f,U);const g=new THREE.Group();g.add(m,d);S.add(g);o[name]=g;return g;};
 const sf=new Vox(),yc=(x,y,z)=>pick(hash(x>>1,y>>1,z>>1),[0xe0ac3a,0xd8a233,0xe6b445]),yo=(x,y,z)=>({b:pick(hash(x,y,z),[0x8f8059,0x837452,0x9a8a63]),t:dec(x,y,z)});
 sf.box(-22,-10,3,7,8,37,yc,yo);sf.box(-22,-19,8,17,8,37,yc,yo);sf.box(-22,-10,3,11,6,9,yc,yo);sf.box(-22,-10,3,11,36,39,yc,yo);for(const [x,z] of [[-21,7],[-11,7],[-21,38],[-11,38]])sf.box(x,x+1,1,2,z,z,0x6d4526,{b:0x4d4036,t:.3});furn(sf,'sofa');
 // mesa
 const tb=new Vox(),wO=(x,y,z)=>({b:pick(hash(x,y,z),woodB),t:dec(x,y,z)});tb.box(-4,13,9,10,18,31,(x,y,z)=>pick(hash(x>>3,z>>1),wood),wO);for(const [x,z] of [[-3,19],[11,19],[-3,29],[11,29]])tb.box(x,x+1,1,8,z,z+1,0x9a6232,{b:0x5a4a3e,t:.3});furn(tb,'table');
 // estante
 const sh=new Vox();sh.box(16,23,1,27,4,27,(x,y,z)=>pick(hash(y,z>>3),wood),wO);for(const y0 of [3,11,19])for(let z=6;z<=25;z++)for(let y=y0;y<y0+6;y++)for(let x=16;x<=20;x++)sh.del(x,y,z);
 for(const y0 of [3,11,19]){let z=6;while(z<24){const w=1+Math.floor(hash(z,y0)*2),h=3+Math.floor(hash(z,y0,2)*3),c=pick(hash(z,y0,7),[0x2f7f7a,0xb5452f,0x355a9c,0xd8a233,0x6a8f3a,0xe9e0cc]);if(hash(z,y0,5)>.18)sh.box(17,20,y0,y0+h-1,z,Math.min(25,z+w-1),c,(x,y,zz)=>({b:0x6f675b,t:.2+hash(z,y0)*.5}));z+=w;}}furn(sh,'shelf');
 const pl=new Vox();pl.box(18,21,28,30,9,12,0xb5573a,{b:0x6f5a4c,t:.3});for(let x=-4;x<=4;x++)for(let y=0;y<=8;y++)for(let z=-4;z<=4;z++)if(Math.hypot(x,y-4,z)+hash(x,y,z)*1.8<4.4)pl.set(19+x,31+y,10+z,pick(hash(x,y,z),[0x4f8f33,0x5b9e3a,0x67ab42]),{m:4,t:.1+hash(x,y,z)*.35,b:0x8a7238});for(let y=31;y<36;y++)pl.set(19,y,10,0x5a4a30);o.plant=mesh(pl,U);S.add(o.plant);
 // tapete
 const rg=new Vox();for(let x=-14;x<=20;x++)for(let z=8;z<=42;z++){const r=Math.hypot(x-4,z-25);if(r<16.5)rg.set(x,0,z,(Math.floor(r)%4<2)?0x2f8f8a:0x3fa7a0,{b:pick(hash(x,z),[0x6b7a72,0x5f6d66,0x7a8179]),t:dec(x,0,z)});}const rm=mesh(rg,U);rm.scale.y=.4;rm.position.y=.55;S.add(rm);o.rug=rm;
 // poça
 const pd=new Vox();for(let x=-7;x<=7;x++)for(let z=-5;z<=5;z++){const r=Math.hypot(x,z*1.3)+hash(x,z)*1.4;if(r<7)pd.set(x,0,z,0x5fb4d8,{b:pick(hash(x,z),[0x5fb4d8,0x74c3e2,0x4fa3ca]),m:1,t:.05+r*.11,ch:1,j:.05});}o.pud=new THREE.Group();o.pudU=mkU(0);const pm=mesh(pd,o.pudU);pm.scale.y=.3;pm.position.set(0,.6,0);o.pud.add(pm);S.add(o.pud);o.pud.position.set(5,0,10);
 o.drops=[...Array(4)].map(()=>{const m=box(1,1.7,1,0x7fd0f0);S.add(m);return m;});o.spl=[...Array(40)].map(()=>{const m=box(.6,.6,.6,0xa8e2f6);S.add(m);return m;});
 // gotas: lista de tempos em que batem no chão
 o.drip=(t,hits,x=5,z=10,top=49)=>{o.drops.forEach(d=>d.visible=false);o.spl.forEach(d=>d.visible=false);hits.forEach((h,i)=>{const f=.62;const d=o.drops[i%4],q=(t-(h-f))/f;if(q>-.6&&q<1){d.visible=true;const e=q<0?0:q*q;d.position.set(x,lerp(top,1.4,e),z);const g=q<0?cl((q+.6)/.6):1;d.scale.set(g,g*(1+e*.9),g);}
   const a=t-h;if(a>0&&a<.55&&i<5)for(let k=0;k<8;k++){const m=o.spl[i*8+k];m.visible=true;const an=k/8*6.283+i,sp=7+hash(i,k)*7;m.position.set(x+Math.cos(an)*sp*a,1+Math.max(0,(11+hash(k,i)*9)*a-38*a*a),z+Math.sin(an)*sp*a);m.scale.setScalar(1-a/.55*.7);}});};
 // farelos da trinca
 o.crumb=[...Array(22)].map((_,i)=>{const m=box(.8,.8,.8,pick(hash(i),[0xe9dbc0,0xcbbda2,0x8a6b52]));S.add(m);return m;});
 o.setCrumb=(t,t0,dur)=>o.crumb.forEach((m,i)=>{const s=t0+i/22*dur,a=t-s;m.visible=a>0&&a<1.6;if(m.visible){m.position.set(12+hash(i,4)*5,Math.max(1,50-i/22*28-26*a*a),1.5+a*(2+hash(i,2)*4));m.rotation.set(a*5,a*3,i);m.scale.setScalar(.6+hash(i,8)*.8);}});
 // livro
 o.book=book();S.add(o.book);o.book.position.set(4.5,10.5,25);
 const bd=new Vox();for(let x=0;x<6;x++)for(let z=-4;z<=4;z++)bd.set(x,0,z,0xb9b1a3,{b:pick(hash(x,z,4),[0xb9b1a3,0xaaa294,0xc6beb0]),m:1,t:.1+hash(x,z)*.6,ch:2});o.bookDust=mesh(bd,U);o.bookDust.scale.y=.4;o.bookDust.position.set(5,13.4,25);S.add(o.bookDust);
 // poeira que voa ao limpar
 o.fly=[...Array(90)].map((_,i)=>{const m=box(.9,.5,.9,pick(hash(i),[0xc9c0b0,0xb3aa9a,0xddd4c4]));S.add(m);return m;});
 // partículas no ar
 const mt=new THREE.MeshBasicMaterial({color:0xffe2ae,transparent:true,opacity:.8});o.motes=new THREE.InstancedMesh(new THREE.BoxGeometry(.3,.3,.3),mt,150);o.motes.frustumCulled=false;S.add(o.motes);const M=new THREE.Matrix4();
 o.setMotes=(t,k,c=0xffe2ae)=>{o.motes.visible=k>.01;mt.color.set(c);mt.opacity=k;for(let i=0;i<150;i++){const q=(hash(i,1)+t*.03*(0.5+hash(i,5)))%1;M.makeTranslation(-14+hash(i,2)*30+Math.sin(t*.5+i)*1.5,46*(1-q)+2,4+hash(i,3)*44+Math.cos(t*.4+i)*1.5);o.motes.setMatrixAt(i,M);}o.motes.instanceMatrix.needsUpdate=true;};
 // fachos volumétricos
 o.beams=[];const bmat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{k:{value:0},c:{value:new THREE.Color(0xffcf8a)}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;uniform float k;uniform vec3 c;void main(){float a=pow(1.-u.y,1.3)*smoothstep(0.,.12,u.x)*smoothstep(1.,.88,u.x);gl_FragColor=vec4(c*k*a*.10,1.);}'});o.beamMat=bmat;
 for(let i=0;i<9;i++){const x=-8.5+i*2.125;const q=new Float32Array([x,20,0,x,41,0,x+3,-1+0,46,x+3,-1,74]);// plano x=const inclinado
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(q,3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array([0,0,1,0,0,1,1,1]),2));g.setIndex([0,1,2,2,1,3]);const m=new THREE.Mesh(g,bmat);m.frustumCulled=false;S.add(m);}
 for(let i=0;i<8;i++){const y=21+i*2.6,zz=46+(y-20)/21*28;const q=new Float32Array([-9,y,0,9,y,0,-6,-1,zz,12,-1,zz]);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(q,3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array([0,0,1,0,0,1,1,1]),2));g.setIndex([0,1,2,2,1,3]);const m=new THREE.Mesh(g,bmat);m.frustumCulled=false;S.add(m);}
 // celular
 o.phone=new THREE.Group();const pb=box(2.2,3.8,.5,0x22242a),ps=box(1.9,3.3,.1,0x9fd4ff,{basic:1});ps.position.z=.28;o.phone.add(pb,ps);o.phone.userData={ps};S.add(o.phone);
 o.sky=sky();S.add(o.sky);
 // verde lá fora
 const gv=new Vox();for(let x=-14;x<=14;x++)for(let y=0;y<=14;y++)if(y<5+noise(x*.25,2)*7)gv.set(x,y,0,pick(hash(x,y),[0x7fae52,0x6d9d46,0x93bd62]),{b:0x5c6350,t:.3});o.green=mesh(gv,U,{s:[3,3,3]});o.green.position.set(0,2,-50);o.green.castShadow=false;S.add(o.green);
 o.hemi=new THREE.HemisphereLight(0xffffff,0x9a7a58,1);S.add(o.hemi);
 o.sun=new THREE.DirectionalLight(0xffffff,1);o.sun.castShadow=true;o.sun.shadow.mapSize.set(2048,2048);const c=o.sun.shadow.camera;c.left=-45;c.right=45;c.top=60;c.bottom=-60;c.near=5;c.far=240;o.sun.shadow.bias=-.0008;o.sun.shadow.normalBias=.3;o.sun.shadow.radius=3;S.add(o.sun,o.sun.target);o.sun.position.set(-6,85,-72);o.sun.target.position.set(3,4,42);
 o.fill=new THREE.DirectionalLight(0xffffff,.6);o.fill.position.set(20,40,90);S.add(o.fill);
 o.win=new THREE.PointLight(0xffffff,0,120,1.1);o.win.position.set(0,31,7);S.add(o.win);
 o.pt=new THREE.PointLight(0xffb45e,0,70,1.3);S.add(o.pt);
 // q: 0 escuro .. 1 sol pleno
 o.light=({sun=3.2,sunC=0xffcf92,hemi=1.1,hemiC=0xfff1de,fill=.5,fillC=0xffe8cc,win=120,winC=0xffdcae,sky=[0xbfe0f7,0xfff0cf,0xffe0a8],beam=.5,beamC=0xffcf8a}={})=>{o.sun.intensity=sun;o.sun.color.set(sunC);o.hemi.intensity=hemi;o.hemi.color.set(hemiC);o.fill.intensity=fill;o.fill.color.set(fillC);o.win.intensity=win;o.win.color.set(winC);const u=o.sky.material.uniforms;u.a.value.set(sky[0]);u.b.value.set(sky[1]);u.c.value.set(sky[2]);u.sg.value=0;bmat.uniforms.k.value=beam;bmat.uniforms.c.value.set(beamC);};
 o.reset=()=>{U.uD.value.set(0,0,0);o.pudU.uD.value.set(0,0,0);o.setShut(1);o.light();o.drip(-9,[]);o.setCrumb(-9,0,1);o.fly.forEach(m=>m.visible=false);o.setMotes(0,0);o.phone.visible=false;o.pt.intensity=0;o.book.visible=true;o.book.position.set(4.5,10.5,25);o.book.rotation.set(0,0,0);o.book.set(1);o.bookDust.visible=true;o.sofa.visible=o.table.visible=o.shelf.visible=o.plant.visible=o.rug.visible=o.frame.visible=true;o.shut.forEach(q=>{q.visible=true;q.position.z=1.4;});};
 return o;}
