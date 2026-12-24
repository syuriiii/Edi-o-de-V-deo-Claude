#!/usr/bin/env node
// Mini cenas 3D próprias (three.js) em loop, para os cartões. node mini3d.mjs <projeto> [globo,barras,celular,foguete,casa,cadeado]
// precisa de three: npm i three na pasta <projeto> (ou THREE_DIR=/caminho/node_modules/three)
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import http from 'http'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = path.resolve(process.argv[2]), T = process.env.THREE_DIR || P + '/node_modules/three', AQUI = path.dirname(fileURLToPath(import.meta.url));
const nomes = (process.argv[3] || 'globo,barras,celular,foguete,casa').split(','), Q = 90;
const srv = http.createServer((q, r) => { if (q.url == '/') { r.setHeader('content-type', 'text/html'); return r.end('<script type=importmap>{"imports":{"three":"/build/three.module.js"}}</script><body style="margin:0"><script type=module src=/cenas3d.js></script>'); }
  const f = q.url == '/cenas3d.js' ? AQUI + '/cenas3d.js' : path.join(T, path.normalize(q.url)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), fila = [...nomes];
await Promise.all([1, 2, 3, 4].map(async () => { let n; while (n = fila.shift()) { const p = await b.newPage({ viewport: { width: 432, height: 768 } }); p.on('pageerror', e => { console.error(n, e.message); process.exit(1); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.quadro'); await p.evaluate(n => window.monta(n), n); const d = `${P}/midia/${n}`; fs.mkdirSync(d, { recursive: true });
  for (let i = 0; i < Q; i++) { const s = await p.evaluate(p => window.quadro(p), i / Q); fs.writeFileSync(`${d}/${String(i + 1).padStart(4, '0')}.jpg`, Buffer.from(s.split(',')[1], 'base64')); } await p.close(); console.log(n, 'ok'); } }));
await b.close(); srv.close();
