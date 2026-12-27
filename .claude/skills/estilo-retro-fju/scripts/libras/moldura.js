const {chromium}=require('playwright'),fs=require('fs');const F='/root/projetos/retro-fju/remotion/public/fonts/';
const b64=f=>fs.readFileSync(F+f).toString('base64'),ff=(n,f)=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${b64(f)})}`;
const css=`${ff('Jersey','jersey-10-latin-400-normal.woff2')}${ff('Chango','chango-latin-400-normal.woff2')}${ff('Px','pixelify-sans-latin-700-normal.woff2')}*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;position:relative;overflow:hidden}
.a{position:absolute}.bar{height:46px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;font:34px Jersey;color:#140B33;border-bottom:5px solid #140B33}.b{display:flex;gap:7px}.b i{width:22px;height:22px;background:#FFF0D9;border:4px solid #140B33;display:block}`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const P=6;let px='';
// fundo em pixel: ceu do entardecer, sol, serra e grade
await p.setContent(`<style>${css}</style><canvas id=c width=320 height=180 class=a style="left:0;top:0;width:1920px;height:1080px;image-rendering:pixelated"></canvas>
<div class=a style="left:18px;top:18px;width:1356px;height:768px;background:#FFF0D9;box-shadow:0 0 0 6px #140B33,12px 12px 0 6px rgba(20,11,51,.6)"></div>
<div class=a style="left:24px;top:24px;width:1344px;height:756px;background:#000"></div>
<div class=a style="left:1398px;top:18px;width:504px;height:768px;background:#140B33;box-shadow:0 0 0 6px #140B33"><div class=bar style="background:#22D3E6;font-size:46px;letter-spacing:3px"><span style="padding-bottom:4px">LIBRAS</span><span class=b><i></i><i></i><i></i></span></div>
<canvas id=d width=168 height=241 class=a style="left:0;top:46px;width:504px;height:723px;image-rendering:pixelated"></canvas></div>
<script>
function ceu(c,w,h,cs){const n=cs.length-1;for(let y=0;y<h;y++){for(let x=0;x<w;x++){const v=y/h*n,i=Math.min(n-1,Math.floor(v)),B=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5][(x%4)+4*(y%4)]/16;c.fillStyle=cs[v-i>B?i+1:i];c.fillRect(x,y,1,1)}}}
const r=i=>{const s=Math.sin(i*127.1)*43758.5;return s-Math.floor(s)};
let c=document.getElementById('c').getContext('2d');ceu(c,320,180,['#140B33','#1B1040','#2A1466','#3A1D8A']);for(let i=0;i<60;i++){c.fillStyle=i%5?'#6B2BD9':'#FFF0D9';c.fillRect(Math.floor(r(i)*320),Math.floor(r(i+90)*180),1,1)}
let d=document.getElementById('d').getContext('2d');ceu(d,168,190,['#1B1040','#21124E','#2A1466','#33197A']);for(let i=0;i<34;i++){d.fillStyle=i%4?'#6B2BD9':'#FFF0D9';d.fillRect(Math.floor(r(i+7)*168),Math.floor(r(i+70)*95),1,1)}
d.fillStyle='#1D0F4A';d.fillRect(0,190,168,51);d.fillStyle='#8A2AA8';for(let k=0,y=190;y<241;k++,y+=3+k*2)d.fillRect(0,y,168,1);for(let k=-9;k<=9;k++)for(let y=190;y<241;y++)d.fillRect(Math.round(84+k*(11+(y-190)*.35)),y,1,1);
</script>`);await p.waitForTimeout(700);await p.screenshot({path:'m/fundo.png'});
const T=h=>`<style>${css}body{background:transparent}</style>${h}`;
await p.setContent(T(`<div class=a style="left:1446px;top:962px;width:456px;display:flex;justify-content:center"><div style="background:#140B33;border:6px solid #FFF0D9;color:#FFD21F;font:76px/76px Jersey;padding:0 30px 8px;letter-spacing:4px">LIBRAS</div></div>`));await p.waitForTimeout(300);await p.screenshot({path:'m/placa.png',omitBackground:true});
const cx=t=>`<div class=a style="left:18px;top:822px;width:1884px;height:240px;background:#140B33;border:6px solid #FFF0D9;box-shadow:0 0 0 6px #140B33;display:flex;align-items:center;justify-content:center;text-align:center;padding:0 40px 8px;color:#fff;font:92px/84px Jersey;text-wrap:balance">${t}</div>`;
await p.setContent(T(cx('')));await p.waitForTimeout(300);await p.screenshot({path:'m/cx.png',omitBackground:true});
const L=fs.readFileSync('leg.txt','utf8').trim().split('\n').map(l=>l.split('|'));
for(let i=0;i<L.length;i++){await p.setContent(T(cx(L[i][2].replace(/^\*(.*)/,'<span style="color:#FFD21F">$1</span>'))));await p.evaluate(()=>document.fonts.ready);const o=await p.evaluate(()=>{const e=document.querySelector('.a'),r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().height});if(o>220)console.log('ALTA',L[i][2]);await p.screenshot({path:`m/l${i}.png`,clip:{x:0,y:810,width:1920,height:270},omitBackground:true})}
console.log(L.length);await b.close()})()
