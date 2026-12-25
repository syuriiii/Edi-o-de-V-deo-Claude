import * as THREE from 'three';
import {Vox,mesh,mkU,dec,hash,noise,box,lerp,cl,ss} from './vox.js';
export function sky(){const m=new THREE.Mesh(new THREE.SphereGeometry(900,32,20),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,toneMapped:false,uniforms:{a:{value:new THREE.Color()},b:{value:new THREE.Color()},c:{value:new THREE.Color()},sd:{value:new THREE.Vector3(-.5,.25,-1)},sg:{value:0}},
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform vec3 a,b,c,sd;uniform float sg;void main(){vec3 n=normalize(d);float y=n.y;vec3 q=mix(c,b,smoothstep(-.02,.2,y));q=mix(q,a,smoothstep(.15,.6,y));float s=max(dot(n,normalize(sd)),0.);q+=sg*vec3(1.,.72,.4)*(pow(s,6.)*.35+pow(s,60.)*.5);gl_FragColor=vec4(q,1.);
 #include <colorspace_fragment>
 }`}));m.frustumCulled=false;m.renderOrder=-10;return m;}
const pick=(h,a)=>a[Math.floor(h*a.length)%a.length];
export const TEAL=0x2f8f8a,TEALB=0x5d6d68;
export function shutter(U,w,h){const v=new Vox();for(let x=0;x<w;x++)for(let y=0;y<h;y++){const diag=Math.abs(x-(y%(h/2))*(w/(h/2)))<.7;v.set(x,y,0,x%2?TEAL:0x2a837e,{b:TEALB,t:.2+hash(x,y,3)*.4});if(y===0||y===h-1||y===Math.floor(h/2)||diag)v.set(x,y,1,0x3aa39d,{b:0x6d7c76,t:.2+hash(x,y,4)*.4});}
 const m=mesh(v,U);m.position.set(.5,0,0);const g=new THREE.Group();g.add(m);return g;}
export function makeExt(){
 const S=new THREE.Scene(),U=mkU(0);const o={S,U};
 const v=new Vox();
 const wallO=(x,y,z)=>{const n=noise(x*.13+5,y*.13,z*.13+x*.02);return {b:n>.56?0x6f7a5c:(n>.4?0x8f8a80:0x8a857b),t:dec(x,y,z)};};
 const wallC=(x,y,z)=>pick(hash(x>>1,y,z>>1),[0xf3e8d2,0xefe2c8,0xf6ecd9,0xeadcc0]);
 const inWin=(x,y)=>(Math.abs(Math.abs(x)-12)<=4&&y>=7&&y<=16)||(Math.abs(x)<=3&&y>=22&&y<=29);
 const inDoor=(x,y)=>Math.abs(x)<=4&&(y<=11||(y===12&&Math.abs(x)<=3)||(y===13&&Math.abs(x)<=2));
 const roofY=z=>36-Math.abs(z+1),dorY=x=>34-Math.abs(x);
 const hole=(x,y)=>noise(x*.17+30,y*.2+7)>.71&&y>2;
 // paredes
 for(let y=0;y<=36;y++)for(let x=-20;x<=20;x++){const top=Math.max(20,Math.abs(x)<=9?dorY(x)-1:0);if(y<=top){if(!inWin(x,y)&&!inDoor(x,y)){const st=y<2;
    v.set(x,y,12,st?pick(hash(x,y),[0x9a948a,0xa8a196,0x8b857c]):wallC(x,y,12),{...wallO(x,y,12),...(hole(x,y)&&!st?{m:2,t:.35+hash(x,y,9)*.5}:{})});
    if(hash(x>>1,y,77)>.95&&y>2)v.set(x,y,13,0xfff6e4,{b:0x8d8677,t:.3});}
    v.set(x,y,11,(inWin(x,y))?0x241c18:pick(hash(x>>1,y,2),[0x8a4a35,0x7c4330,0x96543b]),{});if(inWin(x,y)||inDoor(x,y))v.del(x,y,11);}}
 for(const sx of [-20,20])for(let z=-14;z<=11;z++)for(let y=0;y<roofY(z);y++){v.set(sx,y,z,wallC(z,y,sx),wallO(z,y,sx));}
 for(let x=-20;x<=20;x++)for(let y=0;y<=22;y++)v.set(x,y,-14,wallC(x,y,-14),wallO(x,y,-14));
 // telhado
 const rc=(x,y,z)=>pick(hash(x>>1,y,z>>1),[0xc8573a,0xb94c31,0xd46545,0xbf5236]),rb=(x,y,z)=>pick(hash(x,y,z),[0x77625a,0x826b60,0x6b5a53,0x74775c]);
 const rO=(x,y,z)=>{const n=noise(x*.2+50,z*.22+9,y*.1);return {b:rb(x,y,z),t:dec(x,y,z,.02),...(n>.66?{m:2,t:.32+(1-n)*1.1+hash(x,z)*.12}:{})};};
 for(let x=-22;x<=22;x++)for(let z=-17;z<=15;z++){const y=roofY(z);if(Math.abs(x)<=9&&z>-1&&dorY(x)>y+1)continue;v.set(x,y,z,rc(x,y,z),rO(x,y,z));if(Math.abs(x)<=20&&!(z>12))v.set(x,y-1,z,x%5===0?0x4a3524:0x2a201a,{});else v.set(x,y-1,z,rc(x,y+3,z),{b:0x4f433e,t:.3});}
 for(let x=-12;x<=12;x++)for(let z=0;z<=15;z++){const y=dorY(x);if(y<roofY(z)-1)continue;v.set(x,y,z,rc(z,y,x),rO(x,y,z));if(Math.abs(x)<12)v.set(x,y-1,z,z>12?0x9d6a3c:0x2a201a,{b:0x4a3b30,t:.3});}
 for(let y=26;y<=44;y++)for(let x=11;x<=15;x++)for(let z=-7;z<=-3;z++)if(y>42||x===11||x===15||z===-7||z===-3)v.set(x,y,z,y>42?0x8a4a35:pick(hash(x,y,z),[0xa85a42,0x964c36,0xb56a50]),{b:0x5a4a44,t:.3+hash(x,y,z)*.3,...(y>38&&hash(x,y,z+5)>.45?{m:2,t:.5+hash(x,y)*.3}:{})});
 // porta e batentes
 for(let y=0;y<=13;y++)for(let x=-4;x<=4;x++)if(inDoor(x,y))v.set(x,y,11,x%3===0?0xb87a35:0xcf9144,{b:0x6d5a45,t:.25+hash(x,y)*.3,j:.05});
 for(let y=0;y<=14;y++)for(let x=-5;x<=5;x++)if(!inDoor(x,y)&&(inDoor(x-1,y)||inDoor(x+1,y)||inDoor(x,y-1)))v.set(x,y,13,0xa9713a,{b:0x5f5142,t:.3});
 v.set(3,6,12,0xf0c24a,{b:0x6b6048,t:.2});
 for(const cx of [-12,12])for(let x=cx-5;x<=cx+5;x++){v.set(x,17,13,0xa9713a,{b:0x5f5142,t:.3});v.set(x,6,13,0xa9713a,{b:0x5f5142,t:.3});if(Math.abs(x-cx)<5){v.box(x,x,3,4,13,15,0x9d5f35,{b:0x584a3d,t:.3});v.set(x,5,14,0x4a8a3a,{b:0x6b5a3a,t:.2});
    for(const zz of [14,15])v.set(x,6+(hash(x,zz)>.5?1:0),zz,pick(hash(x,zz,cx),[0xe04a3a,0xf3c13a,0xffffff,0xe04a3a]),{m:4,t:.08+hash(x,zz,4)*.2,b:0x7a6238});}}
 for(let x=-4;x<=4;x++){v.set(x,30,13,0xa9713a,{b:0x5f5142,t:.3});v.set(x,21,13,0xa9713a,{b:0x5f5142,t:.3});}
 v.box(-6,6,-1,-1,13,17,(x,y,z)=>pick(hash(x,z),[0x9a948a,0xa8a196]),{b:0x7a7a68,t:.3});
 // hera: sobe com o abandono
 for(let x=-20;x<=20;x++)for(let y=0;y<30;y++){const n=noise(x*.22+90,y*.1+3)+(x<-6?.16:0)+(x>15?.14:0)-y*.009;const top=Math.max(20,Math.abs(x)<=9?dorY(x)-1:0);if(n>.62&&y<top&&!inDoor(x,y)&&hash(x,y,31)>.15){v.set(x,y,hash(x,y,8)>.7?14:13,0,{c:pick(hash(x,y,12),[0x4d6b33,0x3f5c2c,0x5d7538]),b:pick(hash(x,y,12),[0x4d6b33,0x3f5c2c,0x5d7538]),m:1,t:.28+y*.021+hash(x,y,6)*.05});}}
 o.house=mesh(v,U);S.add(o.house);
 // vidros
 o.glass=[];for(const [cx,y0,y1,w] of [[-12,7,16,4],[12,7,16,4],[0,22,29,3]]){const g=new THREE.Group();const p=box(w*2+1,y1-y0+1,.4,0xffc46a,{basic:1});p.position.set(cx,(y0+y1)/2,11.2);g.add(p);const fr=new THREE.Group();for(const q of [[.9,y1-y0+1,1,cx,(y0+y1)/2],[w*2+1,.9,1,cx,(y0+y1)/2+.4]]){const b=box(q[0],q[1],q[2],0xb58044);b.position.set(q[3],q[4],11.9);fr.add(b);}g.add(fr);g.userData={p,fr};S.add(g);o.glass.push(g);}
 // venezianas [grupo, lado, ângulo aberto]
 o.shut=[];for(const [cx,y0,h,w] of [[-12,7,10,5],[12,7,10,5],[0,22,8,4]])for(const s of [-1,1]){const g=shutter(U,w,h);const piv=new THREE.Group();piv.position.set(cx+s*(w-.5),y0,13.2);const half=(w*2-1)/2;g.scale.x=half/w;piv.add(g);S.add(piv);o.shut.push({piv,s});}
 // k=1 aberta encostada na parede, 0 fechada
 o.setShut=(i,k,tilt=0)=>{const {piv,s}=o.shut[i];const closed=s<0?0:Math.PI;const open=s<0?-Math.PI*.96:Math.PI*1.96;piv.rotation.set(0,lerp(closed,open,k),tilt,'ZYX');};
 // terreno
 const path=z=>Math.round(Math.sin((z-14)*.045)*9);
 const hgt=o.hgt=(x,z)=>{let y=-1;if(z>17)y-=Math.floor((z-17)/4.5);const r=Math.max(0,Math.abs(x)-26);y-=Math.floor(r/7);if(z<-14)y+=0;return Math.max(y,-26);};o.path=path;
 const g=new Vox();
 for(let x=-64;x<=64;x++)for(let z=-34;z<=112;z++){const y=hgt(x,z),pw=5+(z>60?2:0),on=z>12&&Math.abs(x-path(z))<=pw-(hash(x,z)>.7?1:0);
  const c=on?pick(hash(x>>1,z>>1,3),[0xa79a8c,0x978b80,0xb8ab9b,0x8b8178]):pick(hash(x,z,5),[0x6aa83c,0x5f9d38,0x76b244,0x68a53e]);
  const b=on?pick(hash(x,z,8),[0x6f6a5e,0x66614f,0x5e6345]):pick(hash(x,z,8),[0x6d6a44,0x5f5f40,0x7a7048,0x57593b]);
  for(let k=0;k<3;k++)g.set(x,y-k,z,k&&!on?0x7c5a3a:c,{b:k&&!on?0x5a4836:b,t:.1+hash(x,z)*.5});
  if(!on&&Math.abs(x)>21||z>16){const h=hash(x,z,21);if(!on&&h>.955)for(let k=1;k<=2+(h>.985?1:0);k++)g.set(x,y+k,z,0x7fbf4a,{b:0x8a7c48,t:.2,m:0});
   if(!on&&h<.012&&z<70){g.set(x,y+1,z,0x4d8a34,{b:0x6b5f38,t:.2});g.set(x,y+2,z,pick(hash(x,z,9),[0xe8503e,0xf6c945,0xffffff]),{m:4,t:.1+hash(x,z)*.2});}
   // mato alto que cresce
   if(h>.84&&h<.925&&z<95){const hh=2+Math.floor(hash(x,z,14)*(z<34?3:2.4));for(let k=1;k<=hh;k++)g.set(x,y+k,z,0,{c:0x7d7a3e,b:pick(hash(x,z,k),[0x7d7a3e,0x6a6f38,0x8d8448]),m:1,t:.25+k*.08+hash(x,z)*.12});}}}
 o.ground=mesh(g,U,{skipBottom:true});S.add(o.ground);
 // cerca
 const f=new Vox();for(const sx of [-1,1])for(let i=0;i<19;i++){const x=sx*(9+i*2.0|0),z=24;const xx=Math.round(sx*(10+i*2));if(Math.abs(xx-path(z))<8)continue;const y=hgt(xx,z);const fall=hash(i,sx,5)>.55;for(let k=1;k<=6;k++)f.set(xx,y+k,z,0xf6f3ea,{b:0x8a8474,t:.2+hash(i,k)*.2,...(fall&&k>1+hash(i,sx)*4?{m:2,t:.4+hash(i,sx,8)*.35}:{})});
   for(const k of [2,5]){f.set(xx+1,y+k,z-1,0xebe7db,{b:0x857f70,t:.3,...(fall?{m:2,t:.5}:{})});f.set(xx,y+k,z-1,0xebe7db,{b:0x857f70,t:.3,...(fall?{m:2,t:.5}:{})});}}
 S.add(mesh(f,U));
 // árvore
 const t=new Vox();const tx=-32,tz=10,ty=hgt(tx,tz);for(let y=1;y<=22;y++){const w=y<12?1:0;t.box(tx-w,tx+w,ty+y,ty+y,tz-w,tz+w,(a,b,c)=>pick(hash(a,b,c),[0x6d4a2c,0x7a5433,0x62422a]),{b:0x4b4038,t:.3});}
 for(const [dx,dz,n,y0] of [[1,0,8,12],[-1,0,8,14],[0,1,7,15],[1,1,6,17],[-1,-1,6,18]])for(let i=1;i<=n;i++)t.set(tx+dx*i,ty+y0+Math.floor(i*.9),tz+dz*i,0x6d4a2c,{b:0x4b4038,t:.3});
 for(const [cx,cy,cz,r] of [[0,20,0,9],[-6,17,2,6],[6,18,1,6.5],[1,26,-1,6]])for(let x=-10;x<=10;x++)for(let y=-10;y<=10;y++)for(let z=-10;z<=10;z++){const d=Math.hypot(x,y*1.1,z)+hash(x+cx,y,z)*1.1;if(d<r&&d>r-2.1){const X=tx+cx+x,Y=ty+cy+y,Z=tz+cz+z;if(!t.get(X,Y,Z))t.set(X,Y,Z,pick(hash(X,Y,Z),[0x4f8f33,0x5b9e3a,0x467f2d,0x68ad42]),{m:4,t:.12+hash(X,Y,Z+3)*.4,b:0x9a7a35});}}
 S.add(mesh(t,U));
 // arbustos
 const bs=new Vox();for(const [cx,cz,r] of [[-19,19,4],[19,18,4],[24,30,3]]){const y0=hgt(cx,cz);for(let x=-5;x<=5;x++)for(let y=0;y<=5;y++)for(let z=-5;z<=5;z++)if(Math.hypot(x,y,z)+hash(x,y,z)<r+.6)bs.set(cx+x,y0+1+y,cz+z,pick(hash(x,y,z+cx),[0x4f8f33,0x5b9e3a,0x467f2d]),{b:pick(hash(x,y,z),[0x6a6238,0x57512f,0x776c40]),t:.15+hash(x,y,z)*.4});}
 S.add(mesh(bs,U));
 // morros ao longe
 const h=new Vox();for(let x=-60;x<=60;x++)for(let z=-46;z<=-6;z++){const y=Math.floor(-6+noise(x*.09+3,z*.09)*9+(-z-6)*.16);for(let k=0;k<4;k++)h.set(x,y-k,z,pick(hash(x,z),[0x6ea54a,0x639a44,0x78ad52]),{b:pick(hash(x,z),[0x5f6248,0x565a44,0x696a4c]),t:.15+hash(x,z)*.4});}
 const hm=mesh(h,U,{s:[5,5,5]});hm.castShadow=false;hm.position.set(0,0,-10);S.add(hm);
 // nuvens
 o.clouds=[];const cm=new THREE.MeshLambertMaterial({color:0xffffff,emissive:0x9aa6b8,emissiveIntensity:.5});for(const [cx,cy,cz,sc,sd] of [[-46,82,-90,3,1],[52,70,-110,3,2],[-10,104,-140,3.4,3],[80,108,-160,4,4],[-90,64,-150,3.4,5]]){const q=new THREE.Group();const bl=[];for(let x=-7;x<=7;x++)for(let y=0;y<=4;y++)for(let z=-3;z<=3;z++){const d=Math.hypot(x/ (6.6-y*1.1),y/6,z/3.2)+hash(x+sd*9,y,z)*.28;if(d<1)bl.push([x,y,z]);}const im=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),cm,bl.length);const M=new THREE.Matrix4();bl.forEach((b,i)=>im.setMatrixAt(i,M.makeTranslation(...b)));im.frustumCulled=false;q.add(im);q.scale.setScalar(sc);q.position.set(cx,cy,cz);q.userData={x:cx};S.add(q);o.clouds.push(q);}o.cloudMat=cm;
 // fumaça
 o.smoke=[...Array(7)].map((_,i)=>{const m=box(2.4,2.4,2.4,0xf2eee8);m.castShadow=false;m.material.transparent=true;S.add(m);return m;});
 o.setSmoke=(t,k)=>o.smoke.forEach((m,i)=>{const q=((t*.22+i/7)%1);m.visible=k>.01;m.position.set(13+q*7+Math.sin(q*6+i)*1.2,45+q*20,-5);m.scale.setScalar(.6+q*1.6);m.rotation.y=q*2+i;m.material.opacity=k*.85*Math.sin(q*Math.PI);});
 // bola de demolição
 const b=new Vox();for(let x=-6;x<=6;x++)for(let y=-6;y<=6;y++)for(let z=-6;z<=6;z++){const d=Math.hypot(x,y,z);if(d<6.3&&d>4.4)b.set(x,y,z,pick(hash(x,y,z),[0x3c4048,0x464b54,0x343840]),{b:pick(hash(x,y,z+1),[0x6b4a34,0x5b4436,0x4a4744]),t:.2+hash(x,y,z)*.4});}
 for(let x=-6;x<=6;x++)for(let y=-6;y<=7;y++)for(let z=-6;z<=6;z++){const d=Math.hypot(x,y,z);if(d>=6.3&&d<7.3&&noise(x*.3+4,y*.3+8,z*.3)>.55)b.set(x,y,z,0,{c:0x4d6b33,b:pick(hash(x,y,z),[0x4d6b33,0x5d7538,0x3f5c2c]),m:1,t:.4+(y+6)*.03});}
 o.ball=new THREE.Group();const bm=mesh(b,U);bm.material=bm.material;o.ballArm=new THREE.Group();bm.position.y=-70;o.ballArm.add(bm);for(let i=0;i<34;i++){const c=box(i%2?1.5:.7,2.1,i%2?.7:1.5,0x5a5f68);c.position.y=-63+i*1.9;o.ballArm.add(c);}o.ball.add(o.ballArm);S.add(o.ball);
 // regador
 o.can=new THREE.Group();const cc=0xd9573f;for(const [w,hh,d,x,y,z,c] of [[3.4,3.4,3,0,1.7,0,cc],[3.7,.5,3.3,0,3.4,0,0xb94631],[.8,.8,.8,2.2,1.4,0,cc],[.8,.8,.8,2.9,2.1,0,cc],[.8,.8,.8,3.6,2.8,0,cc],[.6,1.7,1.7,4.2,3.4,0,0xb94631],[.5,.5,.6,-2,3.2,0,0xb94631],[.5,2,.6,-2.5,2.2,0,0xb94631],[.5,.5,.6,-2,1.1,0,0xb94631]]){const m=box(w,hh,d,c);m.position.set(x,y,z);o.can.add(m);}S.add(o.can);
 // facho de luz nas nuvens
 o.ray=new THREE.Mesh(new THREE.CylinderGeometry(9,30,190,24,1,true),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{k:{value:0}},vertexShader:'varying vec2 u;varying vec3 n;varying vec3 w;void main(){u=uv;n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);w=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 u;varying vec3 n;varying vec3 w;uniform float k;void main(){float e=pow(abs(dot(normalize(n),normalize(w))),1.6);gl_FragColor=vec4(vec3(1.,.82,.5)*k*e*smoothstep(0.,.25,u.y)*.34,1.);}'}));o.ray.position.set(22,86,-10);o.ray.rotation.z=-.28;S.add(o.ray);
 o.sky=sky();S.add(o.sky);
 o.hemi=new THREE.HemisphereLight(0xffffff,0x556644,1);S.add(o.hemi);
 o.sun=new THREE.DirectionalLight(0xffffff,1);o.sun.castShadow=true;o.sun.shadow.mapSize.set(2048,2048);const c=o.sun.shadow.camera;c.left=-62;c.right=62;c.top=70;c.bottom=-60;c.near=10;c.far=420;o.sun.shadow.bias=-.0006;o.sun.shadow.normalBias=.35;o.sun.shadow.radius=3;S.add(o.sun,o.sun.target);
 o.pt=new THREE.PointLight(0xffb45e,0,60,1.4);S.add(o.pt);
 S.fog=new THREE.Fog(0xffffff,170,520);
 const cA=new THREE.Color(),cB=new THREE.Color();const mix=(tgt,a,b,k)=>tgt.copy(cA.set(a)).lerp(cB.set(b),k);
 // w: 0 dourado, 1 nublado frio ; g: brilho dourado final
 const MOOD={day:{a:0x3f8fdc,b:0x8cc4ee,c:0xffe3b4,h1:0xcfe4ff,h2:0x8d9a5a,hi:1.55,s:0xffd49a,si:3.3,sg:.35,win:0xffc46a,cl:0xffffff,ce:0xb9a58e},
  cold:{a:0x5b6b7a,b:0x8997a1,c:0xb0b9ba,h1:0xc3d0de,h2:0x6a6e64,hi:2.15,s:0xd3dee8,si:1.7,sg:0,win:0x15181c,cl:0x98a2ab,ce:0x3b444d},
  gold:{a:0x5b7fc0,b:0xf2b48a,c:0xffd9a0,h1:0xe8d8e8,h2:0xa08a58,hi:1.35,s:0xffb96e,si:3.5,sg:.75,win:0xffcf78,cl:0xffe9d6,ce:0xc99878}};
 o.mood=(A,B,k,lit=null)=>{const p=MOOD[A],q=MOOD[B],u=o.sky.material.uniforms;mix(u.a.value,p.a,q.a,k);mix(u.b.value,p.b,q.b,k);mix(u.c.value,p.c,q.c,k);u.sg.value=lerp(p.sg,q.sg,k);S.fog.color.copy(u.c.value);
  mix(o.hemi.color,p.h1,q.h1,k);mix(o.hemi.groundColor,p.h2,q.h2,k);o.hemi.intensity=lerp(p.hi,q.hi,k);mix(o.sun.color,p.s,q.s,k);o.sun.intensity=lerp(p.si,q.si,k);
  mix(cm.color,p.cl,q.cl,k);mix(cm.emissive,p.ce,q.ce,k);const w=new THREE.Color();mix(w,p.win,q.win,k);if(lit!==null)w.set(0x15181c).lerp(cB.set(0xffc46a),lit);o.glass.forEach(g=>g.userData.p.material.color.copy(w));};
 o.sunPos=(x,y,z)=>{o.sun.position.set(x,y,z);o.sun.target.position.set(0,8,14);o.sky.material.uniforms.sd.value.set(x,y*.55,-Math.abs(z));};
 o.reset=()=>{U.uD.value.set(0,0,0);o.mood('day','day',0);o.sunPos(-120,95,110);for(let i=0;i<6;i++)o.setShut(i,1);o.setSmoke(0,0);o.ball.visible=false;o.ball.rotation.set(0,0,0);o.ballArm.rotation.set(0,0,0);o.can.visible=false;o.can.rotation.set(0,0,0);o.can.position.set(0,0,0);o.ray.material.uniforms.k.value=0;o.pt.intensity=0;o.glass.forEach(g=>{g.visible=true;g.userData.fr.visible=true;});o.clouds.forEach(c=>c.position.x=c.userData.x);};
 return o;}
