// node render.js job.json pasta  -> PNGs transparentes (só da faixa da legenda) + quadros.json (qual PNG vai em cada quadro)
let pw;try{pw=require('playwright')}catch(e){pw=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}
const fs=require('fs'),path=require('path'),os=require('os');
(async()=>{const job=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3];fs.mkdirSync(out,{recursive:true});
  const br=await pw.chromium.launch({args:['--allow-file-access-from-files']});
  const abre=async()=>{const p=await br.newPage({viewport:{width:job.W,height:job.H}});await p.goto('file://'+path.join(__dirname,'pagina.html'));const cx=await p.evaluate(j=>montar(j),job);return[p,cx]};
  const [p0,cx]=await abre();
  const m=job.H*.05;
  // a faixa inclui o caminho da entrada, senão a letra que vem de longe aparece cortada
  let sobe=0,desce=0;for(const b of job.blocos)for(const p of ['pre','key','pos']){const e=b.m[p];if(!e)continue;for(const q of [e.ent?.linha,e.ent?.letra]){const v=(q?.y||0)*(e.tam||1)*(b.m.kmax||190)*job.W/1080*1.9;desce=Math.max(desce,v);sobe=Math.max(sobe,-v)}}
  let y0=Math.max(0,Math.floor(Math.min(...cx.map(c=>c[1]))-m*1.3-sobe)),y1=Math.min(job.H,Math.ceil(Math.max(...cx.map(c=>c[1]+c[3]))+m*1.6+desce));y0-=y0%2;let h=y1-y0;h-=h%2;
  if(job.quadroInteiro){y0=0;h=job.H}
  const clip={x:0,y:y0,width:job.W,height:h};
  if(job.fotos){for(const [n,t] of job.fotos.entries()){await p0.evaluate(t=>ir(t),t);await p0.screenshot({path:`${out}/foto_${String(n).padStart(3,'0')}.png`,omitBackground:true,clip:{x:0,y:0,width:job.W,height:job.H}})}
    fs.writeFileSync(out+'/quadros.json',JSON.stringify({caixas:cx}));await br.close();return}
  const N=Math.round(job.dur*job.fps),mapa=new Array(N).fill(null);const ativos=[];for(let f=0;f<N;f++){const t=(f+.01)/job.fps;if(job.blocos.some(b=>t>=b.ini&&t<b.fim))ativos.push(f)}
  const W=Math.max(1,Math.min(+process.env.TELAS||Math.max(1,os.cpus().length-1),6)),tam=Math.max(12,Math.ceil(ativos.length/W/6));const fila=[];for(let i=0;i<ativos.length;i+=tam)fila.push(ativos.slice(i,i+tam));
  await Promise.all([...Array(W)].map(async(_,k)=>{const p=k?(await abre())[0]:p0;let l;while(l=fila.shift()){let ult=null,arq=null;for(const f of l){const s=await p.evaluate(t=>ir(t),(f+.01)/job.fps);if(s!==ult){arq=`q${String(f).padStart(6,'0')}.png`;await p.screenshot({path:out+'/'+arq,omitBackground:true,clip});ult=s}mapa[f]=arq}}}));
  fs.writeFileSync(out+'/quadros.json',JSON.stringify({y:y0,h,W:job.W,mapa,caixas:cx}));await br.close()})().catch(e=>{console.error(e);process.exit(1)});
