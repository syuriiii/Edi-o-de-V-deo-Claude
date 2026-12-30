// node pinterest.js "termo" ["termo 2"...] -> JSON {termo:[{url,mp4,capa,w,h,dur}]}  (pesquisa pública de vídeos, sem login)
let pw; try { pw = require('playwright') } catch { pw = require(require('child_process').execSync('npm root -g').toString().trim() + '/playwright') }
(async () => {
  const b = await pw.chromium.launch(), R = {};
  await Promise.all(process.argv.slice(2).map(async q => {
    const L = new Map(), p = await (await b.newContext({ viewport: { width: 1100, height: 1500 }, locale: 'pt-BR' })).newPage();
    const pega = x => { const l = x?.videos?.video_list; if (!l) return; const v = Object.values(l), m = v.find(a => /\.mp4/.test(a.url)) || v[0]; if (m) L.set(m.url, { mp4: m.url, capa: m.thumbnail, w: m.width, h: m.height, dur: (m.duration || 0) / 1000, titulo: x.grid_title || x.title || '' }) };
    p.on('response', async r => { if (/SearchResource/.test(r.url())) try { ((await r.json()).resource_response?.data?.results || []).forEach(pega) } catch { } });
    try {
      await p.goto('https://br.pinterest.com/search/videos/?q=' + encodeURIComponent(q), { waitUntil: 'domcontentloaded', timeout: 30000 });
      for (let i = 0; i < 24 && L.size < 12; i++) { await p.waitForTimeout(400); if (i == 8) await p.mouse.wheel(0, 3000) }
    } catch (e) { console.error('pinterest:', e.message.split('\n')[0]) }
    R[q] = [...L.values()]; await p.close();
  }));
  await b.close(); console.log(JSON.stringify(R));
})();
