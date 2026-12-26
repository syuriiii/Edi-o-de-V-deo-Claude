// node render.cjs cfg.json saida modo(frames|eventos|stills) [args]  — uso interno do render.py
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
(async()=>{const[,,cfgp,saida,modo,a,b,esc]=process.argv,cfg=JSON.parse(fs.readFileSync(cfgp));
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:cfg.altura||1920},deviceScaleFactor:+(esc||1)});
 pg.on('pageerror',e=>{console.error(e);process.exit(1)});
 await pg.goto('file://'+path.join(__dirname,'index.html'));const ev=await pg.evaluate(c=>iniciar(c),cfg);
 const foto=async t=>{await pg.evaluate(t=>seek(t),t);return pg.screenshot({type:'jpeg',quality:94})};
 if(modo==='tempos')console.log(JSON.stringify(await pg.evaluate(()=>CFG.cenas.map(c=>c.ini))));
 else if(modo==='eventos')fs.writeFileSync(saida,JSON.stringify(ev));
 else if(modo==='stills'){for(const t of a.split(','))fs.writeFileSync(`${saida}/s_${(+t).toFixed(2).padStart(6,'0')}.jpg`,await foto(+t))}
 else{const s=+(esc||1),w=1080*s,h=(cfg.altura||1920)*s,lista=JSON.parse(b);
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i',cfg.tex.replace('file://','')+'/trama.png','-filter_complex',
   `[0:v]scale=${w}:${h}:in_color_matrix=bt601:in_range=full,format=gbrp,lenscorrection=k1=0.07:k2=0.02:i=bilinear,crop=iw*0.90:ih*0.90,scale=${w}:${h}[v];[1:v]crop=1080:${cfg.altura||1920}:0:0,scale=${w}:${h}[t];[v][t]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=alls=4:allf=t`,
   '-c:v','libx264','-preset','veryfast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',saida],{stdio:['pipe','inherit','inherit']});
  for(let f=lista[0];f<lista[1];f++){if(!ff.stdin.write(await foto(f/30)))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 await br.close()})().catch(e=>{console.error(e);process.exit(1)});
