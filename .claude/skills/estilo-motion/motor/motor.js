/* Motor do estilo-motion. Tudo é função pura do tempo: M.desenha(t) monta o quadro exato. */
(() => {
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const prog = (t, ini, d) => clamp((t - ini) / d);
const E = { out: p => 1 - Math.pow(1 - p, 4), io: p => p < .5 ? 4*p*p*p : 1 - Math.pow(-2*p + 2, 3)/2,
  back: p => 1 + 2.4*Math.pow(p - 1, 3) + 1.4*Math.pow(p - 1, 2) };
const mix = (a, b, p) => a + (b - a) * p;
const W = window.DADOS.palavras, sons = [], cenas = [], legs = [], midias = {};
const w = (i, off = 0) => { if (!W[i]) throw Error('palavra inexistente: ' + i); return W[i].ini + off; };
const som = (t, nome, vol = 1) => sons.push({ t: +Math.max(0, t).toFixed(3), nome, vol });
const div = (cls, pai, html) => { const e = document.createElement('div'); e.className = cls || ''; if (html != null) e.innerHTML = html; if (pai) pai.appendChild(e); return e; };
const cam = document.getElementById('camera');

/* ---------- mídia: 'nome' = pasta midia/nome/0001.jpg... (sequência) ou arquivo de imagem ---------- */
function midia(nome) {
  if (!midias[nome]) {
    const info = window.DADOS.midia[nome];
    if (!info) throw Error('mídia não encontrada em midia/: ' + nome);
    midias[nome] = { fps: info.fps || 30, im: info.arquivos.map(a => { const i = new Image(); i.src = a; return i; }) };
  }
  return midias[nome];
}
function pinta(cv, nome, t) {
  const m = midia(nome), n = m.im.length, im = m.im[((Math.floor(t * m.fps) % n) + n) % n];
  const g = cv.getContext('2d'), s = Math.max(cv.width / im.naturalWidth, cv.height / im.naturalHeight);
  const lw = im.naturalWidth * s, lh = im.naturalHeight * s;
  g.imageSmoothingQuality = 'high'; g.drawImage(im, (cv.width - lw) / 2, (cv.height - lh) / 2, lw, lh);
}

/* ---------- cena ---------- */
class Cena {
  constructor(ini) { this.ini = ini; this.raiz = div('cena', cam); this.fs = []; }
  on(f) { this.fs.push(f); return this; }
  /* elemento solto: x,y = canto (ou centro com centro:true); anim: sobe | pop | lado | fade */
  el(o) {
    const e = div('a ' + (o.cls || ''), o.pai || this.raiz, o.html), t0 = o.in ?? this.ini, rot = o.rot || 0;
    Object.assign(e.style, { left: o.x + 'px', top: o.y + 'px' });
    if (o.w) e.style.width = o.w + 'px'; if (o.h) e.style.height = o.h + 'px';
    if (o.css) e.style.cssText += ';' + o.css;
    const base = o.centro ? 'translate(-50%,-50%) ' : '', anim = o.anim || 'sobe', d = o.dur || (anim == 'pop' ? .3 : .42);
    this.on(t => {
      const q = prog(t, t0, d), p = E.out(q), fora = o.out ? prog(t, o.out, .16) : 0;
      let tx = 0, ty = 0, s = 1, r = rot, b = 0;
      if (anim == 'sobe') { ty = (1 - p) * 46; s = mix(.965, 1, p); b = (1 - p) * 7; }
      if (anim == 'pop') { s = q <= 0 ? .4 : mix(.4, 1, E.back(q)); r = rot * mix(-1.2, 1, E.out(q)); }
      if (anim == 'lado') { tx = (1 - p) * (o.de || 260); r = mix(rot + (o.de < 0 ? -9 : 9), rot, p); b = (1 - p) * 6; }
      if (o.flutua) { ty += Math.sin((t + o.x * .01) * 1.7) * o.flutua; r += Math.sin((t + o.x * .02) * 1.3) * o.flutua * .12; }
      e.style.visibility = q <= 0 || fora >= 1 ? 'hidden' : 'visible';
      e.style.opacity = clamp(q * (anim == 'pop' ? 5 : 2.4)) * (1 - fora);
      e.style.filter = b > .15 ? `blur(${b.toFixed(2)}px)` : '';
      e.style.transform = `${base}translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)})`;
    });
    return e;
  }
  /* janela de app. devolve {el, corpo, linha(), digita()} */
  janela(o) {
    const c = this, t0 = o.in ?? this.ini;
    const e = this.el({ ...o, cls: 'jan ' + (o.escura ? 'esc' : '') });
    div('top', e, `<i style="left:22px;background:#f05b53"></i><i style="left:44px;background:#f3b530"></i><i style="left:66px;background:#35c04b"></i>${o.titulo || ''}`);
    const corpo = div('corpo', e); if (o.som !== false) som(t0, 'whoosh_ui', .55);
    return { el: e, corpo,
      linha(html, t, cls = '') { const l = div('ln ' + cls, corpo, html); c.on(x => { const p = E.out(prog(x, t, .25)); l.style.opacity = p; l.style.transform = `translateX(${(1 - p) * -14}px)`; }); return l; },
      digita(html, t, dur, cls = '') { const l = div('ln ' + cls, corpo); c.digita(l, html, t, dur); return l; } };
  }
  /* digitação letra a letra (aceita html simples) com cursor piscando */
  digita(alvo, html, t, dur, somTecla = true) {
    alvo.innerHTML = html; const ls = [];
    const anda = n => [...n.childNodes].forEach(k => { if (k.nodeType == 3) { const f = document.createDocumentFragment();
      for (const ch of k.textContent) { const s = document.createElement('span'); s.textContent = ch; ls.push(s); f.appendChild(s); } k.replaceWith(f); } else anda(k); });
    anda(alvo); const cur = document.createElement('span'); cur.textContent = '▌'; cur.style.cssText = 'position:absolute;opacity:0;font-family:JB;font-weight:500'; alvo.appendChild(cur);
    if (somTecla) for (let k = 0; k < ls.length; k += 2) som(t + dur * k / ls.length, 'tecla', .35 + .25 * ((k * 7) % 5) / 5);
    this.on(x => { const n = Math.floor(prog(x, t, dur) * ls.length + 1e-6); ls.forEach((s, i) => s.style.visibility = x >= t && i < n ? 'inherit' : 'hidden');
      const fim = ls[Math.max(0, n - 1)]; if (n && fim) cur.before && (cur.style.left = fim.offsetLeft + fim.offsetWidth + 'px', cur.style.top = fim.offsetTop + 'px');
      cur.style.opacity = x >= t && x < t + dur + 1.2 && (x < t + dur || Math.floor(x * 3) % 2) && n ? .8 : 0; });
  }
  /* cartão vertical com mídia */
  cartao(o) {
    const e = this.el({ cls: 'card', ...o }), cv = document.createElement('canvas'); cv.width = o.w * 1.2; cv.height = o.h * 1.2; e.appendChild(cv);
    if (o.legenda) div('lg', e, o.legenda).style.fontSize = Math.max(15, o.w * .085) + 'px';
    midia(o.midia); this.on(t => pinta(cv, o.midia, t - this.ini + (o.desloca || 0)));
    if (o.check) this.check(o.x + o.w - 12, o.y + 8, o.check);
    return e;
  }
  check(x, y, t) { som(t, 'tique', .6); return this.el({ x, y, centro: true, anim: 'pop', in: t, cls: 'chk', html: '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.6 4.6L19 7.5"/></svg>' }); }
  /* leque de cartões (o do meio na frente) */
  leque(o) {
    const n = o.midias.length, m = (n - 1) / 2, t0 = o.in ?? this.ini, ang = o.angulo ?? 9;
    if (o.som !== false) som(t0, 'swoosh_quick', .6);
    o.midias.map((x, i) => [x, i]).sort((a, b) => Math.abs(b[1] - m) - Math.abs(a[1] - m)).forEach(([md, i]) => {
      const k = i - m, W0 = o.w * (1 + (k == 0 ? .1 : 0)), H0 = o.h * (1 + (k == 0 ? .1 : 0));
      const e = div('a card', this.raiz), cv = document.createElement('canvas'); cv.width = W0 * 1.2; cv.height = H0 * 1.2; e.appendChild(cv); midia(md);
      if (o.legendas) div('lg', e, o.legendas[i]).style.fontSize = W0 * .085 + 'px';
      e.style.cssText += `;left:${o.x - W0 / 2}px;top:${o.y - H0 / 2}px;width:${W0}px;height:${H0}px`;
      this.on(t => { const p = E.back(prog(t, t0 + Math.abs(k) * .03, .5)), op = o.jaAberto ? 1 : clamp(prog(t, t0, .12));
        const q = o.jaAberto ? mix(.82, 1, p) : p; pinta(cv, md, t - this.ini + i * .37);
        e.style.opacity = op; e.style.transform = `translate(${k * o.passo * q}px,${(Math.abs(k) ** 1.7 * o.w * .085 + Math.sin(t * 1.5 + i) * 4) * q}px) rotate(${k * ang * q}deg) scale(${mix(.86, 1, q)})`; });
    });
  }
  /* cartão grande que troca de conteúdo: itens [{midia, t, nome, legenda}] */
  palco(o) {
    o.itens.forEach((it, i) => { const prox = o.itens[i + 1];
      this.cartao({ x: o.x, y: o.y, w: o.w, h: o.h, midia: it.midia, legenda: it.legenda, in: it.t, anim: i ? 'lado' : 'sobe', de: 380, dur: .34, out: prox && prox.t + .2 });
      if (i) som(it.t, 'swoosh_quick', .6);
      if (it.nome) this.el({ x: o.x - 10, y: o.y + o.h + 20, in: it.t + .1, out: prox && prox.t, anim: 'fade', html: it.nome, css: 'font:700 20px JB;color:var(--selecao)' }); });
    this.selecao({ x: o.x - 14, y: o.y - 14, w: o.w + 28, h: o.h + 28, in: o.itens[0].t + .1 });
  }
  /* adesivo 3D inclinado */
  adesivo(o) {
    const v = o.cor == 'verde', c = v ? 'var(--verde)' : 'var(--cor)', c2 = v ? 'var(--verde2)' : 'var(--cor3)', f = o.tam || 50;
    som(o.in, 'pop', .9);
    return this.el({ centro: true, anim: 'pop', rot: -5, ...o, cls: 'ades', html: o.texto, css: `font-size:${f}px;background:${c};box-shadow:0 ${f * .13}px 0 ${c2},0 ${f * .34}px ${f * .6}px ${v ? '#1faa5944' : '#6a3df055'}` });
  }
  pilula(o) { const s = { escura: 'background:#13110f;color:#fff', clara: 'background:#fff;color:#13110f;border:2.5px solid #13110f', cor: 'background:var(--cor);color:#fff', verde: 'background:var(--verde);color:#fff' }[o.cor || 'escura'];
    som(o.in, 'clique', .4); return this.el({ centro: true, anim: 'pop', ...o, cls: 'pil', html: o.texto, css: s }); }
  etiqueta(o) { return this.el({ anim: 'pop', ...o, cls: 'eti', html: o.texto }); }
  /* caixa de seleção azul (estilo Figma) que se desenha */
  selecao(o) {
    const e = div('a', this.raiz), cx = div('caixa', e), a = div('alca', e), b = div('alca', e);
    e.style.cssText = `left:${o.x}px;top:${o.y}px;width:${o.w}px;height:${o.h}px;` + (o.fundo ? `background:${o.fundo}` : ''); som(o.in, 'clique', .35);
    this.on(t => { const p = E.out(prog(t, o.in, .28)); e.style.visibility = p > 0 && !(o.out && t > o.out) ? 'visible' : 'hidden'; e.style.width = o.w * p + 'px'; e.style.height = o.h * mix(.3, 1, p) + 'px'; cx.style.width = '100%';
      a.style.cssText = 'left:-7px;top:-7px'; b.style.cssText = 'right:-7px;bottom:-7px'; });
  }
  /* cursor do mouse: pontos [{t,x,y}], cliques [t] */
  cursor(pts, cliques = []) {
    const e = div('a', this.raiz, '<svg width="44" height="52" viewBox="0 0 22 26"><path d="M2 1.5v19l5-4.4 3 7.4 3.6-1.5-3-7.2h6.7z" fill="#13110f" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/></svg>');
    e.style.transformOrigin = '0 0'; e.style.zIndex = 50; cliques.forEach(t => som(t, 'click', .8));
    this.on(t => { let k = 0; while (k < pts.length - 2 && t > pts[k + 1].t) k++; const a = pts[k], b = pts[k + 1] || a, p = E.io(prog(t, a.t, (b.t - a.t) || 1));
      const s = cliques.reduce((s, c) => Math.min(s, 1 - .22 * Math.sin(Math.PI * prog(t, c - .05, .2))), 1);
      e.style.opacity = prog(t, pts[0].t, .12); e.style.transform = `translate(${mix(a.x, b.x, p)}px,${mix(a.y, b.y, p) - Math.sin(p * Math.PI) * 24}px) scale(${s})`; });
  }
  /* painel escuro com número contando e curva subindo */
  contador(o) {
    const e = this.el({ ...o, cls: 'jan esc' }), C = div('', e, `<div class="tit" style="position:absolute;left:38px;top:30px">${o.titulo}</div><div class="n" style="position:absolute;left:34px;top:62px;font:800 ${o.tam || 124}px Inter;letter-spacing:-.045em;font-variant-numeric:tabular-nums"></div>`);
    const num = C.querySelector('.n'), pts = o.curva || [0, .02, .05, .1, .19, .33, .5, .72, .9, 1], id = 'g' + sons.length;
    const y0 = o.h - 8, alt = o.h * .47, P = pts.map((v, i) => [i / (pts.length - 1) * o.w, y0 - v * alt]);
    const d = P.map((p, i) => { if (!i) return `M${p}`; const a = P[i - 1], a0 = P[i - 2] || a, p1 = P[i + 1] || p; return `C${a[0] + (p[0] - a0[0]) / 6},${a[1] + (p[1] - a0[1]) / 6} ${p[0] - (p1[0] - a[0]) / 6},${p[1] - (p1[1] - a[1]) / 6} ${p}`; }).join('');
    const g = div('', e, `<svg width="${o.w}" height="${o.h}" style="position:absolute;inset:0"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a63ff" stop-opacity=".5"/><stop offset="1" stop-color="#8a63ff" stop-opacity="0"/></linearGradient><clipPath id="${id}c"><rect x="0" y="0" height="${o.h}" width="0"/></clipPath></defs><g clip-path="url(#${id}c)"><path d="${d}L${o.w},${o.h}L0,${o.h}Z" fill="url(#${id})"/><path d="${d}" fill="none" stroke="#8a63ff" stroke-width="7" stroke-linecap="round"/></g></svg>`), r = g.querySelector('rect');
    som(o.in ?? this.ini, 'whoosh_ui', .5); for (let k = 0; k < 14; k++) som(o.t0 + (o.t1 - o.t0) * (1 - Math.pow(1 - k / 14, 2)), 'tique', .28); som(o.t1, 'ding', .45);
    this.on(t => { const p = E.out(prog(t, o.t0, o.t1 - o.t0)), v = mix(o.de || 0, o.ate, p);
      num.textContent = (o.prefixo || '') + v.toLocaleString('pt-BR', { minimumFractionDigits: o.casas || 0, maximumFractionDigits: o.casas || 0 }) + (o.sufixo || '');
      num.style.color = p >= 1 ? 'var(--clara)' : '#fff'; r.setAttribute('width', o.w * E.io(prog(t, o.t0, o.t1 - o.t0))); });
    return e;
  }
  /* faixa branca com forma de onda e agulha */
  onda(o) {
    const e = this.el({ ...o, cls: 'branco', html: o.nome ? `<div style="position:absolute;left:26px;top:0;bottom:0;display:flex;align-items:center;font-weight:700;font-size:26px">${o.nome}</div>` : '' });
    const x0 = o.nome ? 190 : 34, n = Math.floor((o.w - x0 - 30) / 13), bs = [], amp = o.amostras;
    for (let i = 0; i < n; i++) { const b = div('', e), v = amp ? amp[Math.floor(i / n * amp.length)] : .25 + .75 * Math.abs(Math.sin(i * 1.7 + (o.semente || 0)) * Math.sin(i * .43 + (o.semente || 0) * 2)); b.style.cssText = `position:absolute;width:7px;border-radius:5px;left:${x0 + i * 13}px;top:50%`; bs.push([b, Math.max(.08, v)]); }
    const ag = div('', e); ag.style.cssText = 'position:absolute;width:3px;top:14%;bottom:14%;background:var(--tinta)'; const t0 = o.in ?? this.ini;
    this.on(t => { const p = prog(t, o.t0, o.t1 - o.t0); bs.forEach(([b, v], i) => { const g = E.back(prog(t, t0 + i * .006, .3)), pulso = 1 + .22 * Math.exp(-Math.pow((i / n - p) * 14, 2)); const h = v * o.h * .72 * g * pulso; b.style.height = h + 'px'; b.style.marginTop = -h / 2 + 'px'; b.style.background = i / n <= p ? (o.cor || 'var(--cor)') : '#dcd5f3'; }); ag.style.left = x0 + p * n * 13 - 2 + 'px'; });
    return e;
  }
  progresso(o) { const e = this.el({ ...o, h: 14, cls: '', css: 'background:#dedad2;border-radius:9px;overflow:hidden' }), b = div('', e); b.style.cssText = 'height:100%;background:var(--cor);border-radius:9px'; this.on(t => b.style.width = E.io(prog(t, o.t0, o.t1 - o.t0)) * 100 + '%'); }
  /* chips em linhas; ativo = índice que fica roxo em t */
  chips(o) { let e = this.el({ ...o, cls: '', anim: 'fade', css: 'display:flex;flex-wrap:wrap;gap:14px' }); o.itens.forEach((s, i) => { const c = div('', e, s); c.style.cssText = 'font:500 25px JB;padding:9px 19px 11px;border-radius:30px;background:#fff;border:2px solid #dcd8d0';
      this.on(t => { const q = prog(t, (o.in ?? this.ini) + i * .045, .26), at = i === o.ativo && t >= o.t; c.style.opacity = clamp(q * 4); const pul = i === o.ativo ? 1 + .14 * Math.sin(Math.PI * prog(t, o.t, .28)) : 1; c.style.transform = `scale(${mix(.5, 1, E.back(q)) * pul})`; c.style.background = at ? 'var(--cor)' : '#fff'; c.style.color = at ? '#fff' : 'var(--tinta)'; c.style.borderColor = at ? 'var(--cor)' : '#dcd8d0'; }); }); return e; }
}

/* ---------- API ---------- */
const M = window.M = { w, som, mix, prog, E, W, fim: window.DADOS.duracao,
  /* cena que começa junto com a palavra i */
  cena(i, f) { const c = new Cena(i === 0 ? -.35 : w(i, -.08)); if (i) som(c.ini - .06, 'swoosh_quick', .5); cenas.push(c); f(c); },
  /* roteiro inteiro: '|' separa os grupos na tela, *...* = destaque roxo */
  legendas(txt) {
    let k = 0; const L = div('', document.getElementById('legenda'));
    txt.split('|').map(s => s.trim()).filter(Boolean).forEach(g => { const lin = div('lin', L), its = []; const ini = k;
      g.split(/(\*[^*]+\*)/).map(s => s.trim()).filter(Boolean).forEach(s => {
        if (s[0] == '*') { const ps = s.slice(1, -1).split(/\s+/), e = div('d', lin), tx = div('', e, ps.join(' ')), cx = div('', e, '<div class="caixa" style="width:100%"></div><div class="alca" style="left:-7px;top:-7px"></div><div class="alca" style="right:-7px;bottom:-7px"></div>'); cx.style.cssText = 'position:absolute;left:0;top:0;height:100%'; its.push({ e, tx, cx, k, n: ps.length, ps }); k += ps.length; som(w(its.at(-1).k), 'clique', .5); }
        else s.split(/\s+/).forEach(p => { its.push({ e: div('p', lin, p), k, n: 1, ps: [p] }); k++; }); });
      its.forEach(it => it.ps.forEach((p, j) => { if (!W[it.k + j] || W[it.k + j].p !== p) throw Error(`legenda diferente do roteiro na palavra ${it.k + j}: "${p}" x "${W[it.k + j] && W[it.k + j].p}"`); }));
      legs.push({ lin, its, ini: w(ini) - .05 }); });
    if (k !== W.length) throw Error(`legendas têm ${k} palavras e o roteiro ${W.length}`);
  },
  marcas(l) { [[92, 440], [930, 432], [44, 1244], [975, 1290], [70, 1662], [900, 1700], [470, 1758], [140, 1800], [860, 1832]].forEach(([x, y], i) => { const e = div('rot', document.getElementById('fundo'), l[i % l.length]); e.style.left = x + 'px'; e.style.top = y + 'px'; e.dataset.i = i; }); },
  sons, midias,
  prepara() { legs.forEach(g => { const tot = g.its.reduce((s, i) => s + i.e.offsetWidth, 0); if (tot > 930) { const f = 930 / tot; g.lin.style.zoom = f; g.lin.style.top = 356 / f + 'px'; } }); },
  desenha(t) {
    let at = 0; cenas.forEach((c, i) => { if (t >= c.ini) at = i; });
    cenas.forEach((c, i) => { const prox = cenas[i + 1], sai = prox ? prog(t, prox.ini - .03, .09) : 0, vis = t >= c.ini && sai < 1; c.raiz.style.display = vis ? '' : 'none'; if (vis) { c.raiz.style.opacity = 1 - sai; c.fs.forEach(f => f(t)); const d = (prox ? prox.ini : M.fim + 1) - c.ini, p = prog(t, c.ini, d); c.raiz.style.transform = `scale(${mix(1, 1.022, p)}) translateY(${mix(4, -6, p)}px)`; } });
    let g = -1; legs.forEach((x, i) => { if (t >= x.ini) g = i; });
    if (g < 0) g = 0;
    legs.forEach((x, i) => { x.lin.style.display = i == g ? '' : 'none'; if (i != g) return;
      x.its.forEach((it, j) => { const t0 = g == 0 && j == 0 ? -1 : w(it.k) - .05, p = E.out(prog(t, t0, .2)), prox = x.its[j + 1]; const alvo = it.tx || it.e;
        alvo.style.opacity = p; alvo.style.transform = `translateY(${(1 - p) * 20}px)`; alvo.style.filter = p < .97 ? `blur(${(1 - p) * 9}px)` : ''; if (!it.tx) alvo.style.display = 'inline-block';
        if (it.cx) { const q = E.out(prog(t, t0 + .1, .26)); it.cx.style.width = q * 100 + '%'; it.cx.style.visibility = q > 0 ? 'visible' : 'hidden'; }
        else if (prox) { const q = prog(t, w(prox.k) - .05, .16), m = (a, b) => Math.round(mix(a, b, q)); it.e.style.color = `rgb(${m(21,166)},${m(19,162)},${m(15,155)})`; } }); });
    document.getElementById('pontos').style.transform = `translate(${-t * 3 % 34}px,${-t * 5 % 34}px)`;
    document.querySelectorAll('.rot').forEach(e => { const i = +e.dataset.i; e.style.transform = `translate(${Math.sin(t * .5 + i) * 12}px,${Math.cos(t * .4 + i * 2) * 10}px)`; });
  } };
})();
