// node quadros.cjs roteiro.json saida/ escala  -> 1 quadro perto do fim de cada plano (3 navegadores)
const {selectComposition,renderStill,openBrowser}=require('@remotion/renderer');const fs=require('fs');
(async()=>{const [,,rj,out,sc]=process.argv,p=JSON.parse(fs.readFileSync(rj)),P=p.roteiro.planos;fs.mkdirSync(out,{recursive:true});
const br=await openBrowser('chrome',{browserExecutable:process.env.CHROME||undefined});const c=await selectComposition({serveUrl:'build',id:'Rabisco',inputProps:p,puppeteerInstance:br});
let i=0;await Promise.all([0,1,2].map(async()=>{while(i<P.length){const k=i++,q=P[k],t=q.de+(q.ate-q.de)*(q.tipo==='fala'?.55:.82);await renderStill({composition:c,serveUrl:'build',output:`${out}/${String(k).padStart(3,'0')}.jpeg`,imageFormat:'jpeg',frame:Math.round(t*30),inputProps:p,scale:+sc,puppeteerInstance:br});}}));await br.close({silent:true});})().catch(e=>{console.error(e.message);process.exit(1)});
