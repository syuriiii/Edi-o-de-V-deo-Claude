// node render.js <pasta do projeto> <saida> all | <de>-<ate> | <segundos...>     (4 paginas em paralelo)
// node render.js <pasta do projeto> --medir    -> palavra fora da tela ou uma em cima da outra
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{const [,,dir,out,...a]=process.argv,raiz=path.resolve(dir),P=JSON.parse(fs.readFileSync(raiz+'/projeto.json','utf8')),fps=P.fps||30,total=Math.round(P.fim*fps);
P.total_quadros=fs.readdirSync(path.join(raiz,P.quadros)).filter(x=>/^\d+\.jpg$/.test(x)).length;
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const abrir=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('ERRO',e.message);process.exitCode=1});
 await p.addInitScript(([P,R])=>{window.P=P;window.RAIZ=R},[P,pathToFileURL(raiz).href+'/']);await p.goto(pathToFileURL(path.join(__dirname,'../motor/index.html')).href);await p.evaluate(()=>document.fonts.ready);return p};
if(out=='--medir'){const p=await abrir();console.log(await p.evaluate(async()=>{const o=[];for(const h of H){await seek(Math.floor((h.out-.27)*FPS));
 const R=h.w.map(w=>{const r=w.e.getBoundingClientRect();return[w.e.textContent,r.left|0,r.right|0,(r.top+r.height*.12)|0,(r.top+r.height*.86)|0]});
 R.forEach(r=>{if(r[1]<35||r[2]>1045)o.push(`FORA DA MARGEM ${h.in}s: ${r}`)});
 for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i],c=R[j],x=Math.min(a[2],c[2])-Math.max(a[1],c[1]),y=Math.min(a[4],c[4])-Math.max(a[3],c[3]);if(x>12&&y>22)o.push(`SOBREPOSTO ${h.in}s: ${a[0]} / ${c[0]} ${x}x${y}`)}}return o.join('\n')||'ok'}));await b.close();return}
fs.mkdirSync(out,{recursive:true});let fr;if(a[0]=='all')fr=[...Array(total).keys()];else if(/^\d+-\d+$/.test(a[0])){const[i,j]=a[0].split('-').map(Number);fr=[...Array(j-i+1).keys()].map(x=>x+i)}else fr=a.map(x=>Math.round(+x*fps));
await Promise.all([0,1,2,3].map(async k=>{const p=await abrir();for(let i=k;i<fr.length;i+=4){await p.evaluate(f=>seek(f),fr[i]);await p.screenshot({path:`${out}/${String(fr[i]).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}}));
await b.close()})();
