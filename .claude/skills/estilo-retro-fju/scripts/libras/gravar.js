// node gravar.js medir|gravar <k> <n> : processa o pedaço k de n
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,modo,k,n]=process.argv,FPS=30,TOT=9039,med=modo=='medir';
const S=fs.readFileSync('sinais.txt','utf8').trim().split('\n').map(l=>l.split('|')).map(([t,g],i)=>({i,q:Math.round(t*FPS),g}));S.forEach((s,i)=>s.f=i+1<S.length?S[i+1].q:TOT);
const a=Math.floor(S.length*k/n),z=Math.floor(S.length*(+k+1)/n),M=S.slice(a,z),dur=med?{}:JSON.parse(fs.readFileSync('dur.json'));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:med?{width:90,height:100}:{width:900,height:1000}});
await p.addInitScript(()=>{const rn=performance.now.bind(performance),ro=window.requestAnimationFrame.bind(window),rd=Date.now,D0=rd();let virt=null;const q=[];performance.now=()=>virt===null?rn():virt;Date.now=()=>virt===null?rd():D0+virt;
window.requestAnimationFrame=f=>virt===null?ro(t=>{if(virt===null)f(t);else q.push(f)}):(q.push(f),1);window.__trava=()=>{virt=rn()};window.__passo=(ms,img)=>{virt+=ms;const l=q.splice(0);for(const f of l)f(virt);const ev=window.__ev.splice(0);return [ev,img?document.querySelector('canvas').toDataURL('image/png'):null]};
window.__ev=[];addEventListener('message',e=>{if(e.data&&e.data.type=='unity_event')__ev.push([e.data.event,e.data.data])});
const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,a){return g.call(this,t,{...a,preserveDrawingBuffer:true,alpha:true,premultipliedAlpha:true,antialias:true})}});
await p.goto('http://localhost:8123/app/unity/index.html');await p.waitForFunction(()=>__ev.some(e=>e[0]=='on_load_player'),null,{timeout:60000});await p.waitForTimeout(1500);
const s=(m,v)=>p.evaluate(([m,v])=>getUnityInstance().SendMessage('PlayerManager',m,v),[m,v]);
await s('setBaseUrl','http://localhost:8123/br/');await s('setSubtitlesState',0);await s('Change','hosana');await p.waitForTimeout(2500);await p.evaluate(()=>{__ev.length=0;__trava()});await p.waitForTimeout(200);
const out={};if(!med)fs.mkdirSync('q',{recursive:true});let fr=k==0?0:M[0].q;
const passo=async(ms,img)=>{const [ev,d]=await p.evaluate(([m,i])=>__passo(m,i),[ms,img]);if(img){fs.writeFileSync(`q/${String(fr).padStart(5,'0')}.png`,Buffer.from(d.slice(22),'base64'));fr++}return ev};
const est=ev=>{let r=null;for(const e of ev)if(e[0]=='on_playing_state_change')r=e[1][0]=='True';return r};
for(const x of M){while(!med&&fr<x.q)await passo(1000/30,true);
 await s('playNow',x.g);let t0=Date.now(),toca=false;while(!toca&&Date.now()-t0<25000){if(est(await passo(.5,false))===true)toca=true;await p.waitForTimeout(25)}
 for(let i=0;i<14;i++){await passo(.5,false);await p.waitForTimeout(25)}
 if(!toca)console.log('NAO TOCOU',x.i,x.g);
 if(med){let ms=0,gl=[];for(;ms<60000;){ms+=50;const ev=await passo(50,false);for(const e of ev)if(e[0]=='counter_gloss')gl.push([ms,e[1][0]]);if(est(ev)===false)break;if(ms%500==0)await p.waitForTimeout(3)}out[x.i]={ms,gl};console.log(x.i,((x.f-x.q)/30).toFixed(1)+'s',(ms/1000).toFixed(1)+'s','x'+(ms/1000/((x.f-x.q)/30)).toFixed(2),x.g,JSON.stringify(gl.map(e=>+(e[0]/1000).toFixed(1))));for(let i=0;i<10;i++)await passo(33,false)}
 else{const w=(x.f-x.q)/30*1000-250,v=Math.max(1.2,(dur[x.i].ms-1300)/w);for(let i=0;i<39;i++)await passo(1300/39,false);if(v>1.7)console.log('rapido',v.toFixed(2),x.g);let vivo=true;while(fr<x.f){const ev=await passo(1000/30*(vivo?v:1),true);if(est(ev)===false)vivo=false;if(fr%6==0)await new Promise(r=>setImmediate(r))}if(vivo)console.log('PASSOU DO TEMPO',x.i,x.g)}}
if(med)fs.writeFileSync(`dur${k}.json`,JSON.stringify(out));console.log('FIM',k,fr);await b.close()})()
