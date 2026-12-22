// Demo do estilo-motion. Números = índice da palavra em falas.txt
const { w } = M;
M.marcas(['1080×1920', 'cena_04', '30', 'motion', 'roteiro.txt', 'demo.mp4', 'legendas', 'render', 'voz.wav']);
M.legendas(`Seu vídeo agora pode | ter *motion design* | nesse nível, | feito direto | no *código.* |
 Eu analisei um | vídeo de *referência,* | quadro a quadro, | e transformei em | uma *skill.* |
 A legenda entra | *palavra por palavra,* | e o destaque cai | na *hora certa.* |
 Cada *janela,* | cada *número,* | cada *detalhe* se move. |
 É só mandar | o *roteiro* | e escolher o *tema.* |
 A *voz,* a trilha | e os *efeitos* | já entram *sincronizados.* |
 Agora me conta: | qual vídeo a gente | faz *primeiro?*`);
const minis = ['foguete', 'casa', 'celular', 'barras', 'globo'];

M.cena(0, c => {
  c.leque({ x: 540, y: 790, w: 250, h: 444, passo: 146, angulo: 7.5, midias: minis, jaAberto: true, som: false });
  c.selecao({ x: 52, y: 510, w: 976, h: 610, in: w(5) });
  c.etiqueta({ x: 62, y: 1158, in: w(6), texto: 'ESTILO: MOTION' });
  c.pilula({ x: 850, y: 1140, in: w(7), cor: 'clara', texto: '● 3D no código' });
  const j = c.janela({ x: 110, y: 1240, w: 860, h: 340, titulo: 'Claude Code', escura: true, in: -.3, som: false });
  j.digita('> <span class=lil>/estilo-motion</span> meu roteiro', .15, .9);
  j.linha('● lendo a locução…', w(5), 'mut'); j.linha('✓ legendas sincronizadas', w(8), 'ok'); j.linha('✓ cenas animadas', w(9, .1), 'ok'); j.linha('✓ trilha + efeitos', w(10, .2), 'ok');
  c.adesivo({ x: 800, y: 1560, in: w(12, .05), texto: '100% CÓDIGO', cor: 'verde', tam: 58 });
});

M.cena(13, c => {
  const j = c.janela({ x: 90, y: 480, w: 900, h: 640, titulo: 'análise da referência', in: w(13) });
  j.corpo.innerHTML = '<div class=tit style="display:flex;font-size:18px;border-bottom:2px solid #dcd8d0;padding-bottom:16px"><span style="width:300px">ELEMENTO</span><span>O QUE FOI MEDIDO</span></div>';
  [['fundo', 'papel claro com pontos'], ['legenda', 'uma palavra de cada vez'], ['destaque', 'serifa itálica roxa + seleção'], ['janelas', 'sobem com desfoque'], ['adesivos', 'saltam com leve inclinação'], ['ritmo', 'uma ação a cada meio segundo']].forEach(([a, b], i) =>
    j.linha(`<div style="display:flex;height:74px;align-items:center;font:500 27px Inter"><b class=cor style="width:300px;font:500 26px JB">${a}</b>${b}</div>`, w(14, i * .17)));
  c.cursor([{ t: w(17), x: 860, y: 1230 }, { t: w(18, .3), x: 850, y: 785 }, { t: w(23), x: 850, y: 785 }, { t: w(24), x: 900, y: 1180 }], [w(18, .35)]);
  c.selecao({ x: 108, y: 750, w: 864, h: 74, in: w(18, .4), fundo: '#6a3df022' });
  ['celular', 'barras', 'globo', 'foguete'].forEach((m, i) => c.cartao({ x: 90 + i * 232, y: 1185, w: 204, h: 363, midia: m, in: w(19, i * .1 - .2), check: w(19, .15 + i * .22), legenda: `quadro ${[1, 212, 480, 819][i]}` }));
  c.adesivo({ x: 560, y: 1590, in: w(26, .05), texto: 'VIROU SKILL', tam: 70 });
});

M.cena(27, c => {
  c.onda({ x: 90, y: 470, w: 900, h: 130, t0: w(27), t1: w(39, .5), semente: 3 });
  c.cartao({ x: 345, y: 660, w: 390, h: 694, midia: 'celular', in: w(27, .1) });
  c.selecao({ x: 331, y: 646, w: 418, h: 722, in: w(28) });
  // legenda dentro do cartão: acompanha a voz
  const lg = c.el({ x: 540, y: 1190, centro: true, anim: 'fade', in: w(27), css: 'color:#fff;font-weight:800;font-size:46px;text-shadow:0 3px 8px #000a;white-space:nowrap' });
  c.on(t => { let k = 27; while (k < 39 && t >= w(k + 1)) k++; lg.textContent = M.W[k].p; });
  c.cartao({ x: 60, y: 800, w: 216, h: 384, midia: 'casa', rot: -7, in: w(29), anim: 'lado', de: -260 });
  c.cartao({ x: 804, y: 800, w: 216, h: 384, midia: 'cadeado', rot: 7, in: w(29, .1), anim: 'lado', de: 260 });
  const ps = [30, 31, 32]; ps.forEach((k, i) => c.pilula({ x: 300 + i * 240, y: 1440, in: w(k), cor: 'clara', texto: M.W[k].p.replace(',', '') + ' ✓' }));
  c.pilula({ x: 850, y: 1262, in: w(35), cor: 'cor', texto: 'DESTAQUE' });
  c.adesivo({ x: 540, y: 1570, in: w(38, .1), texto: 'NA HORA CERTA', tam: 70 });
});

M.cena(40, c => {
  const j = c.janela({ x: 90, y: 470, w: 900, h: 270, titulo: 'cena_04.js', escura: true });
  j.digita('<span class=lil>cena</span>.janela({ entra: <span class=ok>"janela"</span> })', w(40, .05), .7);
  j.linha('<span class=lil>cena</span>.contador({ entra: <span class=ok>"número"</span> })', w(42)); j.linha('<span class=lil>cena</span>.cartao({ entra: <span class=ok>"detalhe"</span> })', w(44));
  c.contador({ x: 90, y: 785, w: 900, h: 400, titulo: 'QUADROS NESTE VÍDEO', ate: Math.round(M.fim * 30), in: w(42), t0: w(43), t1: w(44, .1) });
  ['globo', 'foguete', 'barras', 'casa'].forEach((m, i) => c.cartao({ x: 90 + i * 232, y: 1235, w: 204, h: 363, midia: m, rot: [-3, 2, -2, 3][i], flutua: 5, in: w(44, i * .08), anim: 'lado', de: 200 }));
  c.adesivo({ x: 790, y: 795, rot: 4, in: w(45, .1), texto: '30 POR SEGUNDO', tam: 44 });
  c.selecao({ x: 62, y: 1210, w: 956, h: 414, in: w(46) });
});

M.cena(48, c => {
  const j = c.janela({ x: 90, y: 480, w: 900, h: 590, titulo: 'Claude Code' });
  const cp = c.el({ x: 130, y: 955, w: 820, h: 82, cls: 'branco', css: 'border-radius:16px;border:2px solid #dcd8d0;font-size:26px;padding:22px 26px', in: w(48, .05), out: w(52, .1) });
  const tx = document.createElement('div'); cp.appendChild(tx); c.digita(tx, 'faz um vídeo com este roteiro', w(48, .1), .62);
  c.cursor([{ t: w(49), x: 980, y: 1230 }, { t: w(52), x: 900, y: 985 }, { t: w(53), x: 900, y: 985 }, { t: w(56), x: 215, y: 1232 }], [w(52, .05), w(56, .05)]);
  c.el({ x: 450, y: 580, w: 500, h: 66, css: 'background:#e4dfd2;border-radius:16px;font:500 24px JB;padding:17px 22px;white-space:nowrap', in: w(52, .1), html: 'faz um vídeo com este roteiro' });
  c.el({ x: 130, y: 680, w: 470, h: 120, cls: 'branco', rot: -1.5, in: w(52, .25), html: '<div style="position:absolute;left:24px;top:23px;width:62px;height:74px;border-radius:12px;background:var(--cor);color:#fff;font:700 18px JB;display:flex;align-items:end;justify-content:center;padding-bottom:12px">TXT</div><b style="position:absolute;left:110px;top:26px;font-size:28px">roteiro.txt</b><span class=mut style="position:absolute;left:110px;top:68px;font:500 21px JB">7 frases · 76 palavras</span>' });
  c.el({ x: 130, y: 860, in: w(54), html: '<span style="color:var(--verde);font:700 25px JB">✓ Roteiro lido. Qual é o tema?</span>' });
  c.chips({ x: 90, y: 1130, w: 900, in: w(53), ativo: 4, t: w(56, .05), itens: ['/institucional', '/produto', '/tutorial', '/dados', '/lançamento', '/depoimento', '/promoção', '/evento'] });
  ['foguete', 'celular', 'cadeado'].forEach((m, i) => c.cartao({ x: 190 + i * 242, y: 1310, w: 216, h: 330, midia: m, rot: [-4, 0, 4][i], in: w(54, i * .09), flutua: 4 }));
});

M.cena(57, c => {
  [['voz', 58, 'var(--cor)'], ['trilha', 60, '#c2562a'], ['efeitos', 63, '#1faa59']].forEach(([n, k, cor], i) => c.onda({ x: 90, y: 480 + i * 168, w: 900, h: 138, nome: n, cor, semente: i * 2.3, in: w(k, -.05), t0: w(57), t1: w(66, 1) }));
  c.progresso({ x: 90, y: 1020, w: 900, in: w(63), t0: w(64), t1: w(66, .5) });
  c.etiqueta({ x: 90, y: 1056, in: w(64), texto: 'MIXANDO…' });
  c.leque({ x: 540, y: 1380, w: 196, h: 348, passo: 176, angulo: 5, midias: ['barras', 'globo', 'foguete', 'casa', 'celular'], in: w(61) });
  c.adesivo({ x: 730, y: 1100, rot: -4, in: w(66, .25), texto: 'SINCRONIZADO', cor: 'verde', tam: 60 });
});

M.cena(67, c => {
  const s = c.el({ x: 90, y: 500, w: 900, h: 520, cls: 'branco', css: 'border-radius:34px', html: '<div style="position:absolute;left:400px;top:16px;width:100px;height:7px;border-radius:9px;background:#dcd8d0"></div><b style="position:absolute;top:44px;left:0;right:0;text-align:center;font-size:29px">Comentários</b>' });
  const av = (cor, l) => `<div style="position:absolute;left:0;top:0;width:72px;height:72px;border-radius:50%;background:${cor};color:#fff;font:800 30px Inter;display:flex;align-items:center;justify-content:center">${l}</div>`;
  c.el({ x: 140, y: 620, w: 800, in: w(69), html: av('var(--cor)', 'C') + '<div style="margin-left:98px"><b style="font-size:26px">Claude</b> <span class=mut style="font-size:23px">agora</span><div style="font-size:30px;font-weight:600;margin-top:6px">Qual vídeo a gente faz primeiro?</div></div>' });
  c.el({ x: 140, y: 755, w: 800, in: w(74, .1), html: av('#c9c2b6', 'V') + '<div style="margin-left:98px"><b style="font-size:26px">você</b> <span class=mut style="font-size:23px">agora</span><div style="font-size:30px;font-weight:600;margin-top:6px">esse aqui!</div></div>' });
  const cx = c.el({ x: 130, y: 900, w: 820, h: 88, in: w(68), css: 'border:3px solid var(--cor);border-radius:50px;font-size:28px;padding:24px 34px;background:#fff', html: '<div class=d1></div><div style="position:absolute;right:11px;top:10px;width:62px;height:62px;border-radius:50%;background:var(--cor);display:flex;align-items:center;justify-content:center"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></div>' });
  const d1 = cx.querySelector('.d1'); c.digita(d1, 'esse aqui!', w(71), .7); c.on(t => d1.style.opacity = t < w(74, .1) ? 1 : 0);
  c.leque({ x: 540, y: 1340, w: 226, h: 402, passo: 178, angulo: 6, midias: ['casa', 'cadeado', 'foguete', 'barras', 'globo'], in: w(70) });
  c.adesivo({ x: 740, y: 1080, rot: -5, in: w(75, .15), texto: 'BORA?', tam: 92 });
});
