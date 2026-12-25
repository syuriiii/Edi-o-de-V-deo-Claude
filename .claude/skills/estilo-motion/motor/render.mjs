#!/usr/bin/env node
// node render.mjs <projeto> [--frames 1.2,5]  [--paralelo 4] [--fps 30] [--respiro 1.0]
// Lê palavras.json, video.js e midia/. Grava eventos.json e imagem.mp4 (sem som) ou frames/*.png.
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { spawn, execFileSync } from 'child_process'; import { fileURLToPath, pathToFileURL } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = path.resolve(process.argv[2]), op = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const AQUI = path.dirname(fileURLToPath(import.meta.url)), fps = +op('fps', 30), N = +op('paralelo', 4), url = f => pathToFileURL(f).href;
const dados = JSON.parse(fs.readFileSync(P + '/palavras.json')); dados.duracao += +op('respiro', 1); dados.midia = {};
const M = P + '/midia'; if (fs.existsSync(M)) for (const f of fs.readdirSync(M)) { const c = path.join(M, f), nome = f.replace(/\.\w+$/, '');
  if (fs.statSync(c).isDirectory()) dados.midia[f] = { arquivos: fs.readdirSync(c).sort().map(a => url(path.join(c, a))) };
  else if (/\.(jpe?g|png|webp)$/i.test(f)) dados.midia[nome] = { arquivos: [url(c)] };
  else if (/\.(mp4|mov|webm)$/i.test(f)) { const d = path.join(P, '.quadros', nome); if (!fs.existsSync(d)) { fs.mkdirSync(d, { recursive: true }); execFileSync('ffmpeg', ['-v', 'error', '-t', '12', '-i', c, '-vf', `fps=30,scale='min(720,iw)':-2`, '-q:v', '3', d + '/%04d.jpg']); } dados.midia[nome] = { arquivos: fs.readdirSync(d).sort().map(a => url(path.join(d, a))) }; } }
fs.writeFileSync(P + '/index.html', `<!doctype html><meta charset=utf8><link rel=stylesheet href="${url(AQUI + '/motor.css')}"><body><div id=palco><div id=fundo><div id=pontos></div></div><div id=camera></div><div id=legenda></div></div><script>window.DADOS=${JSON.stringify(dados)}</script><script src="${url(AQUI + '/motor.js')}"></script><script src="${url(P + '/video.js')}"></script>`);
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
async function abre() { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); const er = []; p.on('pageerror', e => er.push(e.message)); await p.goto(url(P + '/index.html'));
  if (er.length) { console.error('ERRO no video.js:', er.join('\n')); process.exit(1); }
  const falta = await p.evaluate(async () => { await Promise.all(['500 20px Inter', '600 20px Inter', '700 20px Inter', '800 20px Inter', 'italic 500 20px Playfair', '500 20px JB', '700 20px JB'].map(f => document.fonts.load(f))); await document.fonts.ready;
    const r = await Promise.allSettled(Object.values(M.midias).flatMap(m => m.im).map(i => i.decode())); M.prepara(); return r.filter(x => x.status == 'rejected').length; });
  if (falta) { console.error(falta, 'imagens não abriram'); process.exit(1); } return p; }
const p0 = await abre(); fs.writeFileSync(P + '/eventos.json', JSON.stringify({ duracao: dados.duracao, sons: await p0.evaluate(() => M.sons) }));
const so = op('frames');
if (so) { fs.rmSync(P + '/frames', { recursive: true, force: true }); fs.mkdirSync(P + '/frames'); for (const t of so.split(',')) { await p0.evaluate(t => M.desenha(t), +t); await p0.screenshot({ path: `${P}/frames/${(+t).toFixed(2).padStart(6, '0')}.png` }); } console.log('frames em', P + '/frames'); }
else { const tot = Math.round(dados.duracao * fps), t0 = Date.now(), partes = [];
  await Promise.all([...Array(N)].map(async (_, k) => { const p = k ? await abre() : p0, a = Math.floor(tot * k / N), z = Math.floor(tot * (k + 1) / N), out = `${P}/.parte${k}.mp4`; partes[k] = out;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', '-vf', 'scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = a; f < z; f++) { await p.evaluate(t => M.desenha(t), f / fps); const q = await p.screenshot({ type: 'jpeg', quality: 96 }); if (!ff.stdin.write(q)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise((r, x) => ff.on('close', c => c ? x(Error('ffmpeg ' + c)) : r())); }));
  fs.writeFileSync(P + '/.partes.txt', partes.map(x => `file '${x}'`).join('\n')); execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P + '/.partes.txt', '-c', 'copy', P + '/imagem.mp4']); partes.forEach(x => fs.unlinkSync(x));
  console.log(`${tot} quadros em ${((Date.now() - t0) / 1000).toFixed(0)}s → imagem.mp4`); }
await b.close();
