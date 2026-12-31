import {renderMedia,selectComposition} from '@remotion/renderer';import fs from 'fs';
const b=fs.readFileSync('br.txt','utf8').trim(),chromiumOptions={gl:'swangle'},[,,a,z,o]=process.argv;
const c=await selectComposition({serveUrl:'build',id:'Filme',browserExecutable:b,chromiumOptions});let u=0;
await renderMedia({composition:c,serveUrl:'build',codec:'h264',outputLocation:o,frameRange:[+a,+z],concurrency:2,crf:13,x264Preset:'veryfast',imageFormat:'jpeg',jpegQuality:94,muted:true,browserExecutable:b,chromiumOptions,colorSpace:'bt709',timeoutInMilliseconds:90000,logLevel:'error',onProgress:p=>{const k=Math.floor(p.progress*10);if(k>u){u=k;console.log(o,k*10+'%')}}});console.log(o,'FIM');process.exit(0)
