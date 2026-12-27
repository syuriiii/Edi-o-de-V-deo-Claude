// Fotografa uma matéria REAL e acha o trecho a marcar. uso: node pagina.js <url> <saida.png> "trecho exato" [largura=900]
const { chromium } = require('playwright'), fs = require('fs');
(async () => {
  const [url, saida, trecho, larg] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +(larg || 900), height: 1600 }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(4000);
  const r = await p.evaluate(tr => {
    // tira só o que tampa a matéria (barra fixa, aviso de cookies, anúncio em iframe)
    document.querySelectorAll('body *').forEach(e => { const s = getComputedStyle(e); if (s.position === 'fixed' || s.position === 'sticky' || e.tagName === 'IFRAME') e.style.setProperty('display', 'none', 'important'); });
    document.querySelectorAll('img').forEach(e => { const q = e.getBoundingClientRect(); if (q.width > 200 && q.width / q.height > 3.5) e.style.setProperty('display', 'none', 'important'); }); // faixa de anúncio
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let txt = '', mapa = [], n;
    while (n = w.nextNode()) { const pr = n.parentElement; if (!pr || /SCRIPT|STYLE|NOSCRIPT|TITLE/.test(pr.tagName)) continue; for (let i = 0; i < n.data.length; i++) { const c = /\s/.test(n.data[i]) ? ' ' : n.data[i]; if (c === ' ' && txt.endsWith(' ')) continue; txt += c; mapa.push([n, i]); } }
    const alvo = tr.replace(/\s+/g, ' ').trim(); const cand = [];
    for (let k = txt.indexOf(alvo); k >= 0; k = txt.indexOf(alvo, k + 1)) {
      const g = document.createRange(); g.setStart(...mapa[k]); const f = mapa[k + alvo.length - 1]; g.setEnd(f[0], f[1] + 1);
      const ls = []; for (const q of g.getClientRects()) { if (q.width < 2) continue; const u = ls[ls.length - 1]; if (u && Math.abs(u.y - q.y) < q.height * .5) { const x2 = Math.max(u.x + u.w, q.right); u.x = Math.min(u.x, q.x); u.w = x2 - u.x; } else ls.push({ x: q.x, y: q.y + scrollY, w: q.width, h: q.height }); }
      if (ls.length) cand.push(ls);
    }
    cand.sort((a, c) => c[0].h - a[0].h); return cand[0] || null; // o maior (título) primeiro
  }, trecho);
  if (!r) { console.log('TRECHO NÃO ENCONTRADO: copie exatamente como está na página'); await b.close(); process.exit(1); }
  const topo = Math.max(0, r[0].y - 900);
  await p.setViewportSize({ width: +(larg || 900), height: Math.ceil(r[r.length - 1].y + 1300) }); await p.waitForTimeout(800);
  await p.screenshot({ path: saida, clip: { x: 0, y: topo, width: +(larg || 900), height: r[r.length - 1].y - topo + 1000 } });
  fs.writeFileSync(saida.replace(/\.\w+$/, '.json'), JSON.stringify({ url, trecho, linhas: r.map(q => [q.x * 2 - 6, (q.y - topo) * 2, q.w * 2 + 12, q.h * 2]) }, null, 1));
  console.log('ok', saida, r.length, 'linha(s)'); await b.close();
})();
