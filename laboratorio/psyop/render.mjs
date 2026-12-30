import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const R=process.cwd(),T={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp','.ttf':'font/ttf','.otf':'font/otf'};
const [m,mode,arg,outp]=process.argv.slice(2);
const srv=http.createServer((q,r)=>{const p=path.join(R,path.posix.normalize(decodeURIComponent(q.url.split('?')[0])));fs.readFile(p,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(p)]||'application/octet-stream','cache-control':'max-age=999'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.once('listening',r));
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',x=>['error','warning'].includes(x.type())&&!/GPU stall|GL Driver/.test(x.text())&&console.log('[p]',x.text().slice(0,400)));p.on('pageerror',e=>console.log('[err]',e.message));
 await p.goto(`http://127.0.0.1:${srv.address().port}/p.html?m=${m}&sub=${process.env.SUB||4}`);await p.waitForFunction(()=>window.ok,null,{timeout:20000});return p};
const cap=async(p,n,s)=>Buffer.from((await p.evaluate(([n,s])=>window.frame(n,s),[n,s])).split(',')[1],'base64');
if(mode==='st'){const p=await open();fs.mkdirSync('st',{recursive:true});const t0=Date.now();const L=arg.split(',').map(Number);
 for(const t of L)fs.writeFileSync(`st/${m}_${String(Math.round(t*100)).padStart(4,'0')}.jpg`,await cap(p,Math.round(t*30),+(process.env.SUB||2)));console.log((Date.now()-t0)/L.length,'ms/quadro')}
else{const d='q/'+m;fs.mkdirSync(d,{recursive:true});const [w,nw]=arg.split('/').map(Number);const t0=Date.now();const p=await open();const N=Math.round(await p.evaluate(()=>window.DUR)*30);
 for(let n=w;n<N;n+=nw){const o=`${d}/${String(n).padStart(4,'0')}.jpg`;if(fs.existsSync(o)&&fs.statSync(o).size>5000)continue;const z=await cap(p,n,+(process.env.SUB||4));fs.writeFileSync(o,z)}console.log(m,arg,'ok',(Date.now()-t0)/1000)}
await b.close();srv.close();
