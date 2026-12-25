import * as THREE from 'three';
import {Vox,mesh,mkU,hash,noise,box,lerp,cl} from './vox.js';import {sky} from './ext.js';import {Boy} from './boy.js';
const pick=(h,a)=>a[Math.floor(h*a.length)%a.length];
const DIG={0:'111101101101111',1:'010110010010111',2:'111001111100111',3:'111001111001111',6:'111100111101111'};
export function makeBed(){const S=new THREE.Scene(),U=mkU(1),o={S,U};const v=new Vox();
 const wc=(x,y,z)=>pick(hash(x>>1,y>>1,z>>1),[0x7fa3bd,0x7a9db8,0x86aac3,0x759ab4]);
 for(let x=-34;x<=34;x++)for(let y=0;y<=60;y++){if(Math.abs(x-4)<=9&&y>=24&&y<=44)continue;v.set(x,y,-14,y<3?0xe9e1d0:wc(x,y,0));v.set(x,y,-15,0x55707f);v.set(x,y,-16,0x55707f);}
 for(let z=-16;z<=60;z++)for(let y=0;y<=60;y++)v.set(-35,y,z,y<3?0xe9e1d0:wc(z,y,7));
 for(let x=-35;x<=45;x++)for(let z=-16;z<=60;z++)v.set(x,0,z,pick(hash((x+40)>>2,(z+((x+40)>>2)*5)>>4),[0xc08a52,0xb98149,0xca965c]),{j:(x+40)%4===0?.14:.05});
 for(let x=-7;x<=15;x++){v.set(x,45,-13,0xf0ebdf);v.box(x,x,23,23,-13,-12,0xf0ebdf);}for(let y=23;y<=45;y++){v.set(-6,y,-13,0xf0ebdf);v.set(14,y,-13,0xf0ebdf);}
 // cama: cabeceira à esquerda
 v.box(-17,-16,1,17,-9,9,(x,y,z)=>pick(hash(y,z>>3),[0x9a6232,0xa56b38]));v.box(16,17,1,9,-9,9,(x,y,z)=>pick(hash(y,z>>3),[0x9a6232,0xa56b38]));v.box(-15,15,3,5,-9,9,0x8d5a2e);v.box(-15,15,6,8,-8,8,(x,y,z)=>pick(hash(x>>1,y,z>>1),[0xf5f1e8,0xefeadf]));
 v.box(-15,-7,9,11,-6,6,(x,y,z)=>pick(hash(x,z),[0xffffff,0xf3f0ea]));
 // criado-mudo
 v.box(-10,2,1,8,10,18,(x,y,z)=>pick(hash(x>>2,y),[0xad6f38,0xb9793f]));v.box(-8,0,3,6,19,19,0x9a6232);v.set(-4,5,20,0xf0c24a);v.set(-5,5,20,0xf0c24a);
 // tapete, quadro
 for(let x=-6;x<=36;x++)for(let z=12;z<=34;z++)v.set(x,0,z,(x+z)%8<4?0xd9573f:0xe9e0cc);
 S.add(mesh(v,U));
 o.blanket=new THREE.Group();const bl=new Vox();const bc=(x,y,z)=>((x>>1)%4===0)?0xf0c24a:pick(hash(x,z),[0xc9503a,0xbf4a35]);bl.box(3,16,0,2,-9,9,bc);bl.box(3,16,-4,-1,9,9,bc);const bm=mesh(bl,mkU(0));bm.position.y=10;o.blanket.add(bm);S.add(o.blanket);
 o.flap=new THREE.Group();const fl=new Vox();fl.box(-7,0,0,1,-8,8,bc);const fm=mesh(fl,mkU(0));fm.position.set(0,.4,0);o.flap.add(fm);o.flap.position.set(3,13.1,0);S.add(o.flap);
 // relógio
 o.clock=new THREE.Group();const cb=box(9,5.4,4,0xd9573f);cb.position.y=3.2;const fc=box(7.8,4,.2,0x14161c);fc.position.set(0,3.2,2.02);o.btn=box(3.4,.9,2,0xf3f0ea);o.btn.position.set(0,6.3,0);o.clock.add(cb,fc,o.btn);for(const x of [-3,3]){const l=box(1,.7,1.6,0x2a2a30);l.position.set(x,.3,0);o.clock.add(l);}o.px=[];const mat=new THREE.MeshBasicMaterial({color:0xffd36a});
 for(let d=0;d<4;d++)for(let i=0;i<15;i++){const m=new THREE.Mesh(new THREE.BoxGeometry(.44,.44,.1),mat);m.position.set(-3.05+d*1.62+(d>1?.62:0)+(i%3)*.48,4.25-Math.floor(i/3)*.52,2.17);o.clock.add(m);o.px.push({m,d,i});}
 for(const y of [3.7,2.7]){const m=new THREE.Mesh(new THREE.BoxGeometry(.4,.4,.1),mat);m.position.set(.12,y,2.17);o.clock.add(m);}
 o.time=s=>o.px.forEach(({m,d,i})=>m.visible=DIG[s[d]][i]==='1');o.clock.position.set(-3.6,8.5,13.4);S.add(o.clock);
 o.phone=new THREE.Group();const pb=box(2.2,3.8,.5,0x22242a),ps=box(1.9,3.3,.1,0x9fd4ff,{basic:1});ps.position.z=.28;o.phone.add(pb,ps);o.ps=ps;S.add(o.phone);
 for(const [w,h,x,y] of [[1,21,4,34],[19,1,4,34]]){const m=box(w,h,.8,0xf0ebdf);m.position.set(x,y,-14.5);m.castShadow=false;S.add(m);}
 o.sky=sky();S.add(o.sky);const u=o.sky.material.uniforms;
 o.hemi=new THREE.HemisphereLight(0xffffff,0x9a7a58,1);o.sun=new THREE.DirectionalLight(0xffffff,1);o.sun.castShadow=true;o.sun.shadow.mapSize.set(2048,2048);const c=o.sun.shadow.camera;c.left=-45;c.right=45;c.top=60;c.bottom=-50;c.near=5;c.far=260;o.sun.shadow.bias=-.0008;o.sun.shadow.normalBias=.3;o.sun.shadow.radius=3;o.sun.position.set(46,86,-80);o.sun.target.position.set(-10,6,10);o.fill=new THREE.DirectionalLight(0xffffff,.6);o.fill.position.set(30,40,90);o.pt=new THREE.PointLight(0x8cc8ff,0,50,1.3);S.add(o.hemi,o.sun,o.sun.target,o.fill,o.pt);
 o.light=k=>{// 0 manhã, 1 madrugada azul, 2 noite com abajur
  if(k===0){o.hemi.intensity=1.25;o.hemi.color.set(0xfff0dc);o.sun.intensity=3.4;o.sun.color.set(0xffd9a0);o.fill.intensity=.7;o.fill.color.set(0xffe9d0);u.a.value.set(0xa9d6f5);u.b.value.set(0xfdeccb);u.c.value.set(0xffe0a8);}
  else if(k===1){o.hemi.intensity=1.0;o.hemi.color.set(0xa9c3ea);o.sun.intensity=1.0;o.sun.color.set(0xbcd2ff);o.fill.intensity=.6;o.fill.color.set(0xb4c8ee);u.a.value.set(0x51719f);u.b.value.set(0x8fa8c8);u.c.value.set(0xd8c0b0);}
  else{o.hemi.intensity=.75;o.hemi.color.set(0x90a4d8);o.sun.intensity=.7;o.sun.color.set(0x9db8ff);o.fill.intensity=.75;o.fill.color.set(0xffd2a0);u.a.value.set(0x1a2750);u.b.value.set(0x2a3c70);u.c.value.set(0x46588c);}};
 o.reset=()=>{o.light(0);o.blanket.visible=o.flap.visible=true;o.flap.rotation.z=0;o.time('0600');o.clock.rotation.z=0;o.btn.position.y=6.3;o.phone.visible=false;o.pt.intensity=0;ps.material.color.set(0x9fd4ff);};return o;}
export async function makeFju(){const S=new THREE.Scene(),U=mkU(0),o={S};const v=new Vox();const NV=[0x14224f,0x172757,0x122049],RD=[0xe0202e,0xd01c2a],WH=[0xf4f2ec,0xebe8e0];
 for(let x=-30;x<=30;x++)for(let y=0;y<=44;y++){if(Math.abs(x)<=9&&y<=15)continue;const st=y<3?0x9a9aa2:(y>17&&y<=20)?pick(hash(x>>1,y),RD):y>20?pick(hash(x>>1,y>>1),NV):pick(hash(x>>1,y>>1),WH);if(y>3&&y<16&&Math.abs(Math.abs(x)-20)<=5){if(Math.abs(Math.abs(x)-20)===5||y===4||y===15)v.set(x,y,0,0x2a3350);continue;}v.set(x,y,0,st);}
 v.box(-31,31,45,46,-1,2,0xf4f2ec);v.box(-13,13,17,18,1,9,(x,y,z)=>pick(hash(x,z),RD));for(const x of [-12,12])v.box(x,x,1,16,8,8,0xf4f2ec);for(let x=-30;x<=30;x++)for(let y=0;y<=44;y++)v.set(x,y,-6,0xe9c78a);
 for(const x of [-9,0,9])v.box(x,x,1,15,0,0,0xd8dbe4);v.box(-9,9,15,15,0,0,0xd8dbe4);
 for(let x=-60;x<=60;x++)for(let z=-10;z<=80;z++){const w=Math.abs(x)<17||z>44&&z<58;v.set(x,z<10&&Math.abs(x)<17?1:0,z,w?pick(hash(x>>1,z>>1),[0xcfc6b8,0xc4bbad,0xd8cfc1]):pick(hash(x,z),[0x6aa83c,0x5f9d38,0x76b244]));}
 for(const [cx,cz] of [[-24,16],[25,14],[-38,4],[39,2]]){for(let y=1;y<13;y++)v.set(cx,y,cz,0x6d4a2c);for(let x=-6;x<=6;x++)for(let y=-6;y<=6;y++)for(let z=-6;z<=6;z++)if(Math.hypot(x,y,z)+hash(x,y,z+cx)<6.6)v.set(cx+x,16+y,cz+z,pick(hash(x,y,z),[0x4f8f33,0x5b9e3a,0x68ad42]),{m:4,t:9});}
 S.add(mesh(v,U));
 for(const [x,w,h,y] of [[-20,9,11,9.5],[20,9,11,9.5],[0,17,15,8]]){const p=box(w,h,.3,0xffd99a,{basic:1});p.position.set(x,y,-.6);S.add(p);}
 const tx=await new THREE.TextureLoader().loadAsync('assets/fju.png');tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;tx.generateMipmaps=true;const lg=new THREE.Mesh(new THREE.PlaneGeometry(41,41*1164/3186),new THREE.MeshBasicMaterial({map:tx,transparent:true,toneMapped:false}));lg.position.set(-.6,32.5,1.2);S.add(lg);
 o.kids=[[{hoodie:0x14224f,dark:0x0e1838,style:1,hair:0x8a5a34},15,33,0],[{hoodie:0xe0202e,dark:0xb01822,style:0,hair:0x3a2418},7,24,.35],[{hoodie:0xf4f2ec,dark:0x14224f,style:0,hair:0x4a2c1a},-6.5,12,-1]].map(([c,x,z,p])=>{const b=new Boy(c);S.add(b.g);return {b,x,z,p};});
 o.sky=sky();const u=o.sky.material.uniforms;u.a.value.set(0x3f8fdc);u.b.value.set(0x9accee);u.c.value.set(0xffe9c6);S.add(o.sky);const h=new THREE.HemisphereLight(0xd6e6ff,0x9a8f78,1.5);const s=new THREE.DirectionalLight(0xffdcae,3);s.position.set(-70,90,90);s.castShadow=true;s.shadow.mapSize.set(2048,2048);const c=s.shadow.camera;c.left=-55;c.right=55;c.top=60;c.bottom=-45;c.near=10;c.far=300;s.shadow.bias=-.0006;s.shadow.normalBias=.3;s.target.position.set(0,8,20);S.add(h,s,s.target);o.reset=()=>{};return o;}
