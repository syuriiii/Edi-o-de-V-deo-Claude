#!/usr/bin/env python3
"""Direção sonora: decide ONDE, POR QUE e COMO usar efeito, com sons reais da biblioteca. Leia DIRECAO.md.

  som.py buscar "revelação tensa" [--tipo impacto] [--max 8]      acha na biblioteca (240 sons)
  som.py banco "glass shatter" [--max 15]                         acha no índice de 19.865 sons CC0 (em inglês)
  som.py baixar 123456 --projeto P [--um]                         baixa um som do índice e já mede (--um = só o evento mais forte)
  som.py analisar VIDEO [--palavras trabalho/final/palavras.json] [--eventos eventos.json] --projeto P
  som.py propor --projeto P [--clima serio|fe|humor|venda|suspense|neutro]   rascunho com o porquê de cada som
  som.py conferir --projeto P                                     reprova excesso, repetição, som sem motivo
  som.py montar --projeto P --saida V.mp4 [--musica m.wav] [--nivel-cliente -9]   mixa e mede cada efeito contra a voz
Arquivos em P/som/: momentos.json, som.json (o plano, edite à vontade), efeitos.wav, relatorio.md
eventos.json (opcional, vem do projeto de motion): [{"t":3.2,"tipo":"texto|objeto|troca|clique|digita|foto","desc":"título entra"}]
"""
import argparse, datetime, gzip, json, os, re, subprocess, sys, unicodedata
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.join(AQUI, '..', 'biblioteca'); SR = 48000
HIST = os.path.expanduser('~/projetos/.historico_som.json')
sem = lambda s: unicodedata.normalize('NFD', str(s).lower()).encode('ascii', 'ignore').decode()
ler = lambda p, d=None: json.load(open(p)) if os.path.exists(p) else d


def gravar(p, d):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)


def biblioteca(P=None):
    B = {b['id']: dict(b, caminho=os.path.join(BIB, b['arquivo'])) for b in ler(os.path.join(BIB, 'biblioteca.json'))}
    for b in (ler(os.path.join(P, 'som', 'baixados.json'), []) if P else []): B[b['id']] = b
    return B


# ---------------------------------------------------------------- busca
def pontuar(b, termos, tipo=None):
    if tipo and not b['tipo'].startswith(tipo): return -1
    campos = [(4, b['tipo']), (3, ' '.join(b['intencao'] + b['emocao'])), (3, ' '.join(b['contexto'])), (2, b['quando']), (1, b['titulo'])]
    n = 0
    for t in termos:
        r = t[:5] if len(t) > 5 else t[:4]
        n += max([p for p, c in campos if r in sem(c)] or [0])
    return n + .5 * bool(b.get('favorito')) if n or not termos else -1


def buscar(texto, tipo=None, n=8, usados=()):
    vazio = {'com', 'uma', 'para', 'que', 'dos', 'das', 'som', 'efeito'}
    termos = [t for t in re.findall(r'\w+', sem(texto)) if len(t) > 2 and t not in vazio]
    L = [(pontuar(b, termos, tipo) - 1.5 * (b['id'] in usados), b) for b in biblioteca().values()]
    return [b for p, b in sorted([x for x in L if x[0] > 0], key=lambda x: (-x[0], x[1]['id']))[:n]]


def mostrar(b):
    print(f"{b['id']:<18}{b['tipo']:<26}{b['dur']:>5.1f}s  força {b['intensidade']}  marca no {b['sinc']:<7}{'★ ' if b.get('favorito') else ''}{b['origem']}\n"
          f"{'':18}usar: {b['quando']} | evitar: {b['evitar']}")


def indice(texto, n):
    I = json.load(gzip.open(os.path.join(BIB, 'indice_cc0.json.gz'))); T = [t[:-1] if len(t) > 4 and t.endswith('s') else t for t in re.findall(r'\w+', sem(texto))]
    L = []
    for i, d, ti, tg, lb, au in I:
        a, b, c = sem(ti), sem(tg), sem(lb); p = sum(3 * (t in a) + 1.5 * (t in b) + 2 * (t in c) for t in T); hit = sum((t in a or t in b or t in c) for t in T)
        if hit == len(T): L.append((p, i, ti, lb, au))
    for p, i, ti, lb, au in sorted(L, key=lambda x: (-x[0], x[1]))[:n]: print(f'{i:<8}{ti[:48]:<50}{lb[:34]:<36}{au}')
    print(f'{len(L)} sons CC0 com esse termo. Baixe com: som.py baixar ID --projeto P')


def carregar(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def rms_db(x, win, hop):
    x = x.mean(1) if x.ndim == 2 else x; c = np.concatenate([[0], np.cumsum(x ** 2)]); i = np.arange(0, max(1, len(x) - win + 1), hop)
    return 10 * np.log10((c[np.minimum(i + win, len(x))] - c[i]) / win + 1e-12)


def baixar(i, P, um):
    I = {x[0]: x for x in json.load(gzip.open(os.path.join(BIB, 'indice_cc0.json.gz')))}
    if i not in I: sys.exit(f'{i} não está no índice CC0')
    _, d, ti, tg, lb, au = I[i]; bruto = os.path.join(P, 'som', 'baixados', f'{i}_bruto.wav'); os.makedirs(os.path.dirname(bruto), exist_ok=True)
    url = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{'dev' if d == 'd' else 'eval'}/{i}.wav"
    subprocess.run(['curl', '-sfL', '--retry', '2', '-m', '90', '-o', bruto, url], check=True)
    import soundfile as sf
    x = carregar(bruto); e = rms_db(x, 960, 480); on = np.nonzero(e > e.max() - 40)[0]; a, b = on[0], on[-1] + 2
    if um:
        k = int(e.argmax()); a = b = k
        while a > 0 and e[max(0, a - 12):a].max() > e.max() - 32: a -= 1
        while b < len(e) - 1 and e[b + 1:b + 26].max(initial=-200) > e.max() - 32: b += 1
        b += 2
    y = x[max(0, a * 480 - 240):b * 480 + 960].copy(); n = min(960, len(y) // 4); y[:96] *= np.linspace(0, 1, 96)[:, None]; y[-n:] *= np.linspace(1, 0, n)[:, None]
    y *= 10 ** (-3 / 20) / np.abs(y).max(); p = os.path.join(P, 'som', 'baixados', f'{i}.wav'); sf.write(p, y, SR, subtype='PCM_24'); os.remove(bruto)
    L = [b for b in ler(os.path.join(P, 'som', 'baixados.json'), []) if b['id'] != f'cc0_{i}']; F = np.abs(np.fft.rfft(y.mean(1))) ** 2; f = np.fft.rfftfreq(len(y), 1 / SR)
    L.append(dict(id=f'cc0_{i}', caminho=os.path.abspath(p), tipo='foley/baixado', intencao=[], emocao=[], intensidade=2, contexto=[tg], quando='baixado para este projeto', evitar='', sinc='inicio',
                  dur=round(len(y) / SR, 2), pico_s=round(float(rms_db(y, 960, 240).argmax() * 240 / SR), 3), ataque_s=round(max(0, float(np.nonzero(rms_db(y, 960, 240) > rms_db(y, 960, 240).max() - 14)[0][0]) * 240 / SR), 3), nivel=round(float(rms_db(y, 7200, 480).max()), 1), celular=round(float(F[f > 200].sum() / F.sum()), 2),
                  origem='real', titulo=ti, autor=au, licenca='CC0 1.0', fonte=f'https://freesound.org/s/{i}/', via='FSD50K'))
    gravar(os.path.join(P, 'som', 'baixados.json'), L); print(f"cc0_{i}: {ti} ({len(y) / SR:.1f}s), de {au}, CC0. Ajuste sinc/intensidade em som/baixados.json se precisar.")


# ---------------------------------------------------------------- análise do vídeo
# (regex sem acento, tipo de som, emoção, peso, por quê). Palavra sozinha é PISTA: confira se a frase quer dizer isso mesmo.
LEXICO = [
    (r'de repente|ate que|foi quando|so que|mas ai|naquele momento|foi ai que', 'impacto/cinema', 'virada', 3, 'a história vira aqui'),
    (r'a verdade e|o segredo|descobr\w+|revel\w+|na verdade', 'riser/succao', 'revelação', 2.5, 'prepara a revelação'),
    (r'perd(eu|i|emos) tudo|fal(iu|encia)|morr(eu|i)|acabou tudo|desab\w+|abandon\w+', 'impacto/queda_grave', 'perda', 3, 'o chão some; deixe silêncio depois'),
    (r'medo|ansiedade|angusti\w+|desesper\w+|nervos[oa]|panico', 'suspense/coracao', 'medo', 2, 'o corpo sente o que a fala conta; vale tirar a música'),
    (r'perigo|ameaca|suspeit\w+|crime|golpe|fraude|investig\w+', 'suspense/drone', 'tensão', 2, 'sustenta a tensão por baixo'),
    (r'prazo|tempo (esta )?acaba\w*|ultima chance|relogio|contagem', 'suspense/relogio', 'pressão', 2, 'o tempo é o assunto'),
    (r'dinheiro|reais|preco|pag(ar|ou|ando)|lucro|econom\w+', 'foley/moeda', 'dinheiro', 1.5, 'fala de dinheiro'),
    (r'vend(eu|i|as)|compr(ou|e|ar)|oferta|promocao', 'interface/caixa', 'venda', 1.5, 'fecha uma venda'),
    (r'errado|mentira|mito|proibid\w+', 'interface/erro', 'negação', 1.8, 'derruba uma ideia errada'),
    (r'bat(eu|e|endo|eram|em) (na|a) porta', 'foley/batida_porta', 'chamado', 2.4, 'alguém bate à porta'),
    (r'porta', 'foley/porta_abre', 'oportunidade', 1.8, 'porta na cena ou na metáfora'),
    (r'quebr(ou|ar|ado|ada)|estilha\w+', 'foley/vidro', 'ruptura', 1.8, 'algo se quebra'),
    (r'ligou|telefone|ligacao', 'interface/toque', 'chamado', 1.5, 'telefone na cena'),
    (r'mensagem|whatsapp|digit\w+|pesquis(ei|ou|ar)', 'interface/teclado', 'digitação', 1.3, 'alguém digita'),
    (r'foto(s|grafia)?|lembranca', 'interface/camera', 'memória', 1.3, 'foto ou lembrança'),
    (r'chuva|tempestade', 'ambiente/chuva', 'lugar', 1.5, 'põe a cena no lugar'),
    (r'praia|mar\b|oceano', 'ambiente/mar', 'lugar', 1.5, 'põe a cena no lugar'),
    (r'igreja|casamento', 'emocional/sino_igreja', 'solenidade', 1.3, 'igreja ou casamento'),
    (r'venc(eu|i|emos)|consegu(iu|i|imos)|campea\w*|conquist\w+|formatura', 'plateia/aplauso', 'vitória', 1.8, 'vitória contada'),
    (r'milagre|gloria|abenco\w+|deus', 'emocional/coral', 'reverência', 1, 'momento sagrado; quase sempre melhor sem efeito'),
    (r'voltando|anos atras|naquela epoca|antigamente', 'transicao/rebobinar', 'passado', 1.8, 'volta no tempo'),
    (r'pera ai|calma ai|espera ai|como assim', 'transicao/disco', 'quebra', 2, 'para tudo; a música para junto'),
    (r'lind[oa]|maravilhos\w+|transform\w+|resultado', 'emocional/brilho', 'encanto', 1.3, 'resultado bonito'),
]
EVENTO = {'texto': ('whoosh/curto', 1.2), 'objeto': ('interface/pop', 1), 'troca': ('whoosh/longo', 1.3), 'clique': ('interface/clique', 1.5), 'digita': ('interface/teclado', 1.5), 'foto': ('interface/camera', 1.5)}


def analisar(video, palavras, eventos, P):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True, check=True).stdout)
    W, H, FPS = 96, 96, 15
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={FPS},scale={W}:{H},format=rgb24', '-f', 'rawvideo', '-'], capture_output=True)
    q = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.int16); D = [np.abs(q[i + 1] - q[i]).max(-1) for i in range(len(q) - 1)] or [np.zeros((H, W))]
    d = np.array([x.mean() for x in D]); area = np.array([(x > 6).mean() for x in D])      # corte = quase a tela inteira muda de uma vez
    med = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(len(d))]); am = np.array([np.median(area[max(0, i - 8):i + 9]) for i in range(len(d))]); q = q.mean(-1)
    pico = lambda i, j: d[i] == d[max(0, i - j):i + j + 1].max()
    cortes = [i for i in range(len(d)) if pico(i, 4) and ((d[i] > 14 and d[i] > 3.5 * med[i] + 4) or (d[i] > 5 and area[i] > .75 and area[i] > am[i] + .4))]
    mov = [i for i in range(len(d)) if i not in cortes and d[i] > 5 and d[i] > 3 * med[i] + 1.5 and pico(i, 7)]
    escuro = [round(i / FPS, 2) for i in range(1, len(q)) if q[i].mean() < 12 <= q[i - 1].mean()]
    w = (ler(palavras) or {}).get('palavras', []) if palavras else []; w = [dict(w=x.get('w', x.get('palavra', '')), ini=float(x['ini']), fim=float(x['fim'])) for x in w]
    pausas = [dict(ini=round(a['fim'], 2), fim=round(b['ini'], 2)) for a, b in zip(w, w[1:]) if b['ini'] - a['fim'] > .45]
    txt, pos = '', []
    for k, x in enumerate(w): pos += [k] * (len(sem(x['w']).strip('.,!?;: ')) + 1); txt += sem(x['w']).strip('.,!?;: ') + ' '
    pistas, tomado = [], set()
    for rx, tipo, emo, peso, pq in LEXICO:
        for m in re.finditer(r'\b(?:' + rx + r')\b', txt):
            k = pos[m.start()]
            if tomado & set(range(m.start(), m.end())): continue      # 'bateu na porta' vale mais que 'porta'
            tomado |= set(range(m.start(), m.end())); pistas.append(dict(t=round(w[k]['ini'], 2), tipo=tipo, emocao=emo, peso=peso, porque=pq, fala=' '.join(x['w'] for x in w[max(0, k - 4):k + 6])))
    A = dict(video=os.path.abspath(video), dur=round(dur, 2), cortes=[round((i + 1) / FPS, 2) for i in cortes], movimentos=[dict(t=round((i + 1) / FPS, 2), forca=round(float(d[i]), 1)) for i in mov],
             telas_pretas=escuro, pausas=pausas, pistas=sorted(pistas, key=lambda x: x['t']), eventos=ler(eventos, []) if eventos else [], palavras=w)
    gravar(os.path.join(P, 'som', 'momentos.json'), A)
    print(f"{dur:.1f}s | {len(cortes)} cortes | {len(mov)} movimentos fortes | {len(pausas)} pausas | {len(pistas)} pistas na fala | {len(A['eventos'])} eventos do motion → {P}/som/momentos.json")


# ---------------------------------------------------------------- proposta
PROIBE = {'serio': ('comico', 'interface/caixa', 'plateia/riso', 'transicao/disco'), 'fe': ('comico', 'interface/caixa', 'foley/moeda', 'plateia/riso', 'transicao/disco', 'interface/erro'), 'suspense': ('comico', 'plateia/riso', 'emocional/brilho'),
          'humor': (), 'venda': ('comico/trombone', 'suspense/coracao'), 'neutro': ('comico', 'plateia/riso')}


def propor(P, clima):
    A = ler(os.path.join(P, 'som', 'momentos.json')) or sys.exit('rode analisar antes'); dur = A['dur']; hist = ler(HIST, []); usados = {i for h in hist[-10:] for i in h['sons']}
    perto = lambda t, L, j: min([abs(t - x) for x in L] or [99]) <= j
    C = []
    for p in A['pistas']:
        n = p['peso']; pq = [p['porque'] + f' ("{p["fala"]}")']; t = p['t']
        pa = next((x for x in A['pausas'] if -.1 <= t - x['fim'] <= .15), None)
        if pa: n += .8; pq.append('vem depois de uma pausa')
        c = [x for x in A['cortes'] if abs(x - t) < .35]
        if c: n += .6; t = c[0]; pq.append('a imagem troca junto')
        C.append(dict(t=t, tipo=p['tipo'], n=n, porque='; '.join(pq)))
    for e in A['eventos']:
        tp, n = EVENTO.get(e.get('tipo'), ('interface/pop', 1)); tp = e.get('som_tipo', tp); C.append(dict(t=e['t'], tipo=tp, n=e.get('peso', n) + .3, porque=f"na tela: {e.get('desc', e.get('tipo'))}"))
    fortes = sorted(A['movimentos'], key=lambda x: -x['forca'])[:max(2, int(dur / 12))]
    for m in fortes: C.append(dict(t=m['t'], tipo='whoosh/curto', n=.9, porque='movimento forte na imagem (confira o quadro)'))
    ve = PROIBE[clima]; C = [c for c in C if not any(c['tipo'].startswith(v) for v in ve)]
    # escolhe por valor, com respiro entre um e outro; no máximo ~1 a cada 6 s (não sonoriza cada corte)
    esc, teto = [], max(2, int(dur / 6)); contagem = {}
    for c in sorted(C, key=lambda x: -x['n']):
        if len(esc) >= teto: break
        if any(abs(c['t'] - x['t']) < 1.6 for x in esc) or contagem.get(c['tipo'], 0) >= (3 if c['tipo'].startswith(('interface', 'whoosh')) else 1): continue
        esc.append(c); contagem[c['tipo']] = contagem.get(c['tipo'], 0) + 1
    B = biblioteca(P); vistos = {}; mom, sil = [], []
    grande = max([c for c in esc if c['tipo'].startswith(('impacto', 'riser/succao'))], key=lambda x: x['n'], default=None)
    for c in sorted(esc, key=lambda x: x['t']):
        L = sorted([b for b in B.values() if b['tipo'] == c['tipo']], key=lambda b: (b['id'] in usados, not b.get('favorito'), b['id'])) or sys.exit('sem som para ' + c['tipo'])
        if c['tipo'].startswith(('interface', 'whoosh')): b = vistos.setdefault(c['tipo'], L[0])     # mesmo evento = mesmo som
        else: b = L[contagem.get('_' + c['tipo'], 0) % len(L)]
        m = dict(t=c['t'], som=b['id'], tipo=c['tipo'], porque=c['porque'], pontos=round(c['n'], 1), opcoes=[x['id'] for x in L[:4]])
        if c['tipo'].startswith('ambiente') or c['tipo'] in ('suspense/drone', 'suspense/coracao', 'suspense/relogio'): m['dur'] = round(min(8, dur - c['t'], b['dur']), 1); m['fade'] = 1
        if c is grande:
            m['grande_momento'] = True; pa = next((x for x in A['pausas'] if abs(x['fim'] - c['t']) < .4), None); a = max(0, pa['ini'] if pa else c['t'] - .5)
            sil.append(dict(ini=round(a, 2), fim=round(c['t'], 2), porque='a música some antes do grande momento; o silêncio é que dá o peso'))
        mom.append(m)
    gravar(os.path.join(P, 'som', 'som.json'), dict(video=A['video'], clima=clima, rascunho=True, momentos=mom, silencios=sil))
    print(f"rascunho: {len(mom)} efeitos em {dur:.0f}s ({len(A['cortes'])} cortes). Leia frase por frase, tire o que não ajuda a história e apague \"rascunho\" de som.json.")
    for m in mom: print(f"{m['t']:7.2f}s  {m['som']:<16}{'◆ ' if m.get('grande_momento') else ''}{m['porque'][:110]}")


# ---------------------------------------------------------------- conferência
def conferir(P):
    S = ler(os.path.join(P, 'som', 'som.json')) or sys.exit('falta som/som.json'); A = ler(os.path.join(P, 'som', 'momentos.json'), {}); B = biblioteca(P)
    M = sorted(S['momentos'], key=lambda m: m['t']); dur = A.get('dur') or max([m['t'] for m in M] + [1]) + 3; E, V = [], []
    if S.get('rascunho'): E.append('ainda é rascunho automático: revise cada som pela história e apague "rascunho"')
    for m in M:
        if m['som'] not in B: E.append(f"{m['t']}s: som {m['som']} não existe"); continue
        if len(str(m.get('porque', ''))) < 8: E.append(f"{m['t']}s {m['som']}: sem motivo escrito; som sem motivo sai")
        if m['t'] < 0 or m['t'] > dur: E.append(f"{m['t']}s {m['som']}: fora do vídeo")
    M = [m for m in M if m['som'] in B]; b = lambda m: B[m['som']]; dis = [m for m in M if not b(m)['tipo'].startswith(('ambiente', 'interface/tique', 'interface/teclado'))]
    dens = len(dis) / dur
    if dens > 1 / 2.5: E.append(f'{len(dis)} efeitos em {dur:.0f}s: um a cada {1 / dens:.1f}s é poluição')
    elif dens > 1 / 4.5: V.append(f'um efeito a cada {1 / dens:.1f}s: só se o vídeo for motion ou humor')
    for i, m in enumerate(M):
        if sum(0 <= x['t'] - m['t'] < .15 for x in M) > 3: E.append(f"{m['t']}s: mais de 3 sons juntos em 0,15 s")
        if b(m)['sinc'] == 'fim':
            alvo = [x['t'] for x in M if x is not m and b(x)['sinc'] != 'fim'] + A.get('cortes', []) + [s['ini'] for s in S.get('silencios', [])] + [e['t'] for e in A.get('eventos', [])]
            if not any(-.1 <= t - m['t'] <= .3 for t in alvo): V.append(f"{m['t']}s {m['som']}: subida sem chegada (nada acontece no fim dela)")
        if not m.get('grande_momento') and any(s['ini'] + .05 < m['t'] < s['fim'] - .05 for s in S.get('silencios', [])): E.append(f"{m['t']}s {m['som']}: toca dentro de um silêncio intencional")
        if any(b(m)['tipo'].startswith(v) for v in PROIBE.get(S.get('clima', 'neutro'), ())): V.append(f"{m['t']}s {m['som']} ({b(m)['tipo']}): não combina com o clima {S.get('clima')}")
    f5 = [m['t'] for m in M if b(m)['intensidade'] >= 5]; f4 = [m for m in M if b(m)['intensidade'] >= 4]
    if any(y - x < 15 for x, y in zip(f5, f5[1:])): E.append('dois impactos máximos a menos de 15 s: nenhum dos dois será o grande momento')
    if len(f4) > max(2, dur / 15): V.append(f'{len(f4)} sons de força 4 ou 5: se tudo é forte, nada é forte')
    for i in {m['som'] for m in M}:
        n = sum(m['som'] == i for m in M)
        if n > 2 and B[i]['intensidade'] >= 3: V.append(f'{i} repete {n}x: varie')
    cor = A.get('cortes', [])
    if len(cor) >= 5:
        c = sum(any(abs(m['t'] - x) < .2 for m in dis) for x in cor) / len(cor)
        if c > .6: E.append(f'{c:.0%} dos cortes têm efeito: isso é o "som em todo corte" que soa robótico')
    iv = np.diff([m['t'] for m in dis])
    if len(iv) >= 6 and iv.std() / iv.mean() < .15: V.append('efeitos em intervalos iguais: parece máquina')
    for x in ler(HIST, [])[-3:]:
        rep = {m['som'] for m in M if b(m)['intensidade'] >= 3} & set(x['sons'])
        if rep and x['projeto'] != os.path.basename(os.path.abspath(P)): V.append(f"{', '.join(sorted(rep))}: já usado num dos 3 últimos vídeos")
    for e in E: print('ERRO  ', e)
    for v in V: print('ATENÇÃO', v)
    print(f"{'REPROVADO' if E else 'APROVADO'}: {len(M)} sons, {len(E)} erros, {len(V)} avisos"); return not E


# ---------------------------------------------------------------- mixagem
ALVO = {'ambiente': -24, 'suspense': -15, 'interface': -12, 'foley': -10, 'whoosh': -9, 'riser': -9, 'transicao': -8, 'emocional': -9, 'plateia': -10, 'comico': -6, 'impacto': -5}


def nivel_voz(x, W):
    e = rms_db(x, 7200, 2400); t = np.arange(len(e)) * .05
    if W:
        s = np.zeros(len(e), bool)
        for p in W: s |= (t > p['ini'] - .1) & (t < p['fim'])
        if s.any(): e = e[s]
    e = e[e > -55]; return float(np.percentile(e, 70)) if len(e) else -20.


def montar(P, saida, musica, cliente, volmus, pronta=False):
    import soundfile as sf; from scipy.signal import butter, sosfilt
    S = ler(os.path.join(P, 'som', 'som.json')); A = ler(os.path.join(P, 'som', 'momentos.json'), {}); B = biblioteca(P); W = A.get('palavras', [])
    if not conferir(P): sys.exit('corrija os ERROS antes de montar')
    base = carregar(S['video']) if temaudio(S['video']) else np.zeros((int(A['dur'] * SR), 2)); N = max(len(base), int(A['dur'] * SR)); base = np.pad(base, ((0, N - len(base)), (0, 0))); voz = nivel_voz(base, W)
    fx = np.zeros((N, 2)); rel = []
    for m in sorted(S['momentos'], key=lambda m: m['t']):
        b = B[m['som']]; y = carregar(b['caminho']); d = m.get('dur')
        sinc = m.get('sinc', b['sinc'])
        if d and d * SR < len(y): y = y[-int(d * SR):] if sinc == 'fim' else y[:int(d * SR)]
        y = y.copy(); fd = m.get('fade', .02 if not d else .15); n = min(int(fd * SR), len(y) // 2)
        if n and (d or fd > .02): y[-n:] *= np.linspace(1, 0, n)[:, None] if sinc != 'fim' else 1; y[:n] *= np.linspace(0, 1, n)[:, None] if fd >= .5 or sinc == 'fim' else 1
        if b['celular'] < .2 and b['tipo'].startswith(('impacto', 'suspense/coracao')):      # grave puro some no celular: soma harmônicos
            g = sosfilt(butter(2, [45, 190], 'bp', fs=SR, output='sos'), y, axis=0); g /= np.abs(g).max() + 1e-9; h = sosfilt(butter(2, [170, 1400], 'bp', fs=SR, output='sos'), np.tanh(g * 5), axis=0); y = y + h * .22 * np.abs(y).max()
        ini = m['t'] - {'inicio': b.get('ataque_s', 0), 'pico': b['pico_s'], 'fim': len(y) / SR}[sinc]; fala = any(p['ini'] - .05 < m['t'] + .1 and p['fim'] > m['t'] - .05 for p in W)
        alvo = (cliente if cliente is not None and not b['tipo'].startswith(('ambiente', 'suspense')) else ALVO[b['tipo'].split('/')[0]]) + m.get('ganho', 0) - (2.5 if fala and b['intensidade'] >= 4 else 0)
        y = y * 10 ** ((voz + alvo - rms_db(y, 7200, 480).max()) / 20); a = int(round(ini * SR)); c = max(0, -a); a = max(0, a); y = y[c:c + N - a]; fx[a:a + len(y)] += y
        rel.append((m, b, y, a, alvo, fala))
    mus = np.zeros((N, 2)); g = np.ones(N)
    if musica:
        mus = carregar(musica); mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]; mus = mus * (1 if pronta else 10 ** ((voz + volmus - np.percentile(rms_db(mus, 7200, 4800), 70)) / 20))
        for s in S.get('silencios', []): g[int(s['ini'] * SR):int(s['fim'] * SR)] = .03
        k = int(.06 * SR); g = np.convolve(np.pad(g, k, mode='edge'), np.ones(k) / k, 'same')[k:-k]; mus *= g[:, None]
    mix = base + fx + mus; pk = np.abs(mix).max()
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True); sf.write(os.path.join(P, 'som', 'efeitos.wav'), np.clip(fx, -1, 1), SR, subtype='PCM_24'); tmp = os.path.join(P, 'som', '_mix.wav'); sf.write(tmp, mix, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S['video'], '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'alimiter=limit=0.89:attack=2:release=80:level=0:latency=1', '-ar', str(SR), '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', saida], check=True); os.remove(tmp)
    L = ['# Relatório de som', '', f'Voz: {voz:.1f} dB. Pico antes do limitador: {20 * np.log10(pk + 1e-9):.1f} dB.', '', '| Tempo | Som | Contra a voz | Contra o que toca junto | Por quê |', '|---|---|---|---|---|']; prob = 0
    for m, b, y, a, alvo, fala in rel:
        t = base[a:a + len(y)] + mus[a:a + len(y)]; k = int(rms_db(y, 7200, 480).argmax()) * 480; loc = rms_db(t[k:k + 7200], min(7200, max(1, len(t[k:k + 7200]))), 480).max() if len(t[k:k + 7200]) else -90
        dif = voz + alvo - loc; av = ''; pk_t = (a + k) / SR; fala = any(p['ini'] < pk_t + .15 and p['fim'] > pk_t for p in W)      # há fala na hora em que o efeito está mais forte?
        cama = b['tipo'].startswith(('ambiente', 'suspense'))
        if dif < (-30 if cama else -18): av = ' ⚠ quase não se ouve'
        if fala and dif > 3: av = ' ⚠ cobre a fala'
        prob += bool(av); L.append(f"| {m['t']:.2f}s | {m['som']} | {alvo:+.0f} dB | {dif:+.0f} dB{av} | {m['porque']} |")
    if S.get('silencios'): L += ['', 'Silêncios: ' + '; '.join(f"{s['ini']}–{s['fim']}s ({s['porque']})" for s in S['silencios']) + ('' if musica else ' — **não aplicados: passe --musica separada**')]
    L += ['', '## Fontes dos sons', ''] + sorted({f"- {b['titulo']}, de {b['autor']} ({b['licenca']}): {b['fonte']}" for _, b, *_ in rel})
    open(os.path.join(P, 'som', 'relatorio.md'), 'w').write('\n'.join(L) + '\n')
    H = [h for h in ler(HIST, []) if h['projeto'] != os.path.basename(os.path.abspath(P))]; H.append(dict(projeto=os.path.basename(os.path.abspath(P)), data=str(datetime.date.today()), sons=sorted({m['som'] for m, *_ in rel}))); gravar(HIST, H[-30:])
    print(f"{saida} | {len(rel)} efeitos, {prob} com alerta de volume | {P}/som/relatorio.md")


def temaudio(v): return 'audio' in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True)
    a = s.add_parser('buscar'); a.add_argument('texto', nargs='?', default=''); a.add_argument('--tipo'); a.add_argument('--max', type=int, default=8)
    a = s.add_parser('banco'); a.add_argument('texto'); a.add_argument('--max', type=int, default=15)
    a = s.add_parser('baixar'); a.add_argument('id', type=int); a.add_argument('--projeto', required=True); a.add_argument('--um', action='store_true')
    a = s.add_parser('analisar'); a.add_argument('video'); a.add_argument('--palavras'); a.add_argument('--eventos'); a.add_argument('--projeto', required=True)
    a = s.add_parser('propor'); a.add_argument('--projeto', required=True); a.add_argument('--clima', default='neutro', choices=list(PROIBE))
    a = s.add_parser('conferir'); a.add_argument('--projeto', required=True)
    a = s.add_parser('montar'); a.add_argument('--projeto', required=True); a.add_argument('--saida', required=True); a.add_argument('--musica'); a.add_argument('--nivel-cliente', type=float); a.add_argument('--musica-db', type=float, default=-9, help='música contra a voz'); a.add_argument('--musica-pronta', action='store_true', help='a música já veio nivelada do musica.py mixar')
    a = ap.parse_args()
    if a.c == 'buscar': [mostrar(b) for b in buscar(a.texto, a.tipo, a.max)] or print('nada; tente outro termo ou: som.py banco "<inglês>"')
    if a.c == 'banco': indice(a.texto, a.max)
    if a.c == 'baixar': baixar(a.id, a.projeto, a.um)
    if a.c == 'analisar': analisar(a.video, a.palavras, a.eventos, a.projeto)
    if a.c == 'propor': propor(a.projeto, a.clima)
    if a.c == 'conferir': sys.exit(0 if conferir(a.projeto) else 1)
    if a.c == 'montar': montar(a.projeto, a.saida, a.musica, a.nivel_cliente, a.musica_db, a.musica_pronta)


if __name__ == '__main__': main()
