// node q2.cjs roteiro saida escala t1 t2 ...
const {selectComposition,renderStill,openBrowser}=require('@remotion/renderer');const fs=require('fs');
(async()=>{const [,,rj,out,sc,...T]=process.argv,p=JSON.parse(fs.readFileSync(rj));fs.mkdirSync(out,{recursive:true});const br=await openBrowser('chrome');const c=await selectComposition({serveUrl:'build',id:'Rabisco',inputProps:p,puppeteerInstance:br});
let i=0;await Promise.all([0,1,2].map(async()=>{while(i<T.length){const k=i++;await renderStill({composition:c,serveUrl:'build',output:`${out}/${String(k).padStart(3,'0')}.jpeg`,imageFormat:'jpeg',frame:Math.round(+T[k]*30),inputProps:p,scale:+sc,puppeteerInstance:br});}}));await br.close({silent:true});})().catch(e=>{console.error(e.message);process.exit(1)});
