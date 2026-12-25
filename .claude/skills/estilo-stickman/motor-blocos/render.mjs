// node render.mjs stills t1,t2 pasta | node render.mjs video saida.mp4 fps de ate
import {createRequire} from 'node:module';const require=createRequire(import.meta.url);
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {spawn,execSync} from 'node:child_process';
const pw=require(execSync('npm root -g').toString().trim()+'/playwright');
const ROOT=path.dirname(new URL(import.meta.url).pathname);const ty={'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png'};
const sv=http.createServer((q,r)=>{const p=path.resolve(ROOT,'.'+path.posix.normalize('/'+decodeURIComponent(q.url.split('?')[0])));if(!p.startsWith(ROOT))return r.writeHead(403).end();fs.readFile(p,(e,d)=>{if(e)return r.writeHead(404).end();r.writeHead(200,{'content-type':ty[path.extname(p)]||'application/octet-stream'});r.end(d);});}).listen(0,'127.0.0.1');await new Promise(k=>sv.once('listening',k));
const b=await pw.chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>{if(m.type()==='error'||(m.type()==='warning'&&!/GPU stall|swiftshader/i.test(m.text())))console.log('[p]',m.text().slice(0,600));});p.on('pageerror',e=>console.log('[erro]',e.message));
await p.goto(`http://127.0.0.1:${sv.address().port}/index.html`);await p.waitForFunction(()=>window.ready,null,{timeout:90000});
const get=async(t,q)=>Buffer.from((await p.evaluate(([t,q])=>{window.renderAt(t);return window.grab(q);},[t,q])).split(',')[1],'base64');
const [mode,a,c,d,e]=process.argv.slice(2);
if(mode==='stills'){fs.mkdirSync(c,{recursive:true});for(const t of a.split(',').map(Number)){const T=Date.now();fs.writeFileSync(path.join(c,`t${t.toFixed(2).padStart(5,'0')}.jpg`),await get(t,.92));console.log(t,Date.now()-T,'ms');}}
else{const fps=+c,n0=Math.round(d*fps),n1=Math.round(e*fps);const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',a],{stdio:['pipe','inherit','inherit']});const T=Date.now();
 for(let n=n0;n<n1;n++){const f=await get(n/fps,.97);if(!ff.stdin.write(f))await new Promise(k=>ff.stdin.once('drain',k));if(n%60===0)console.log(n,n1,((Date.now()-T)/(n-n0+1)|0)+'ms');}ff.stdin.end();await new Promise(k=>ff.on('close',k));}
await b.close();sv.close();
