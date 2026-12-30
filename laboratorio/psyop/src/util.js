export const W=1080,H=1920,FPS=30;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
export const eo=x=>1-Math.pow(1-cl(x),4),ex=x=>{x=cl(x);return x>=1?1:1-Math.pow(2,-11*x)},eio=x=>{x=cl(x);return x<.5?8*x**4:1-Math.pow(-2*x+2,4)/2},ei=x=>cl(x)**3;
export const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2};
export const rng=s=>{let a=s*2654435761>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
export const mk=(w=W,h=H)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export const font=async(n,f)=>{const x=new FontFace(n,`url(/fontes/${f})`);await x.load();document.fonts.add(x)};
export const img=u=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>j(Error(u));i.src=u});
// sequencia de quadros: cache pequeno
const C=new Map();export const seq=async(nome,i,n,ext='jpg')=>{const L=2*(n-1);i=((Math.round(i)%L)+L)%L;if(i>=n)i=L-i;const k=`/f/${nome}/${String(i+1).padStart(4,'0')}.${ext}`;if(!C.has(k)){C.set(k,await img(k));if(C.size>90)C.delete(C.keys().next().value)}return C.get(k)};
export const grao=(seed,amp,w=540,h=960)=>{const c=mk(w,h),x=c.getContext('2d'),d=x.createImageData(w,h),r=rng(seed);for(let i=0;i<d.data.length;i+=4){const v=128+(r()+r()-1)*amp;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);return c};
