// Renderiza vários clipes da composição Galeria com UM bundle só.
// uso: node render.mjs trabalhos.json   (lista [{"props": {...}, "saida": "/abs/x.mp4"}], "public": "/abs/pasta"})
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const browserExecutable = process.env.REMOTION_CHROME || '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.join(aqui, 'src/index.ts'), publicDir: cfg.public});
for (const [i, job] of cfg.trabalhos.entries()) {
  if (fs.existsSync(job.saida)) { console.log(`= ${path.basename(job.saida)} (já existe)`); continue; }
  const composition = await selectComposition({serveUrl, id: 'Galeria', inputProps: job.props, browserExecutable});
  const tmp = job.saida.replace(/\.mp4$/, '_tmp.mp4');
  await renderMedia({composition, serveUrl, codec: 'h264', crf: 16, outputLocation: tmp, inputProps: job.props,
    browserExecutable, concurrency: 4, imageFormat: 'jpeg', jpegQuality: 92, muted: true, pixelFormat: 'yuv420p'});
  fs.renameSync(tmp, job.saida);
  console.log(`✓ ${i + 1}/${cfg.trabalhos.length} ${path.basename(job.saida)}`);
}
