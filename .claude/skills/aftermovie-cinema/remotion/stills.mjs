import {renderStill,selectComposition,openBrowser} from '@remotion/renderer';import fs from 'fs';
const b=fs.readFileSync('br.txt','utf8').trim(),o={gl:'swangle'};const br=await openBrowser('chrome',{browserExecutable:b,chromiumOptions:o});
const c=await selectComposition({serveUrl:'build',id:'Filme',puppeteerInstance:br});fs.mkdirSync('st',{recursive:true});
const l=process.argv.slice(2).map(x=>Math.round(+x*30));let i=0;await Promise.all([0,1,2].map(async()=>{while(i<l.length){const f=l[i++];try{await renderStill({composition:c,serveUrl:'build',output:`st/${f}.png`,frame:f,puppeteerInstance:br,chromiumOptions:o,timeoutInMilliseconds:60000})}catch(e){console.log(f,String(e).slice(0,300))}}}));await br.close({silent:true});process.exit(0)
