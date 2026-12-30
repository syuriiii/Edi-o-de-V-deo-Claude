#!/usr/bin/env python3
"""Sonoriza QUALQUER vídeo pronto em nível de cinema. Leia o SKILL.md.

  sonorizar.py preparar VIDEO --projeto P [--voz voz.wav --musica musica.wav] [--palavras palavras.json]
       entende o vídeo: cortes, clarões, telas pretas, rajadas, pausas, fala, música embutida → P/leia.md + P/quadros_*.jpg
  sonorizar.py propor --projeto P [--clima epico|tenso|emocional|leve|digital] [--perfil discreto|medio|cheio] [--musica-nova arq.mp3 --de 24]
       rascunho do P/cinema.json com o porquê de cada som
  sonorizar.py montar --projeto P --saida V.mp4       confere as regras, mixa (cinema.py) e mede
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, threading
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(AQUI, '..', '..')
sys.path.insert(0, os.path.join(SK, 'efeitos-sonoros', 'scripts'))
import cinema as C, som as S  # noqa: E402

ler = C.ler
def gravar(p, d): json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
def ff(*c): return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *c], capture_output=True, check=True).stdout


# ---------------------------------------------------------------- entender
def imagem(V, M):
    i = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate,width,height:format=duration', '-of', 'json', V], capture_output=True, text=True, check=True).stdout)
    a, b = map(float, i['streams'][0]['avg_frame_rate'].split('/')); fps = min(30., a / b); W = 96
    q = np.frombuffer(ff('-i', V, '-vf', f'fps={fps},scale={W}:{W},format=gray', '-f', 'rawvideo', '-'), np.uint8).reshape(-1, W, W).astype(np.int16)
    n = len(q); d = np.array([0] + [np.abs(q[k] - q[k - 1]).mean() for k in range(1, n)]); luz = q.reshape(n, -1).mean(1); pret = (luz < 14) & (np.percentile(q.reshape(n, -1), 98, axis=1) < 60); area = np.array([0] + [(np.abs(q[k] - q[k - 1]) > 8).mean() for k in range(1, n)])
    med = np.array([np.median(d[max(0, k - 6):k + 7]) for k in range(n)]); pico = lambda k: d[k] == d[max(0, k - 2):k + 3].max()
    cor = [k for k in range(1, n) if pico(k) and d[k] > 9 and d[k] > 3 * med[k] + 3 and area[k] > .35]
    # clarão: 1 a 4 quadros muito mais claros que os dois lados
    cla = []
    for k in range(1, n):
        for w in (1, 2, 3, 4):
            if k + w < n and luz[k:k + w].min() > max(luz[k - 1], luz[k + w]) + 45 and (not cla or k - cla[-1] > 6): cla.append(k); break
    esc = []; k = 0
    while k < n:
        if pret[k]:      # preto de verdade: cena escura com algo aceso não conta
            j = k
            while j < n and pret[j]: j += 1
            if j - k > .35 * fps: esc.append((k, j))
            k = j
        k += 1
    t = lambda k: round(k / fps, 3); cor = sorted(set(cor) | {k for k in cla if not any(abs(k - c) <= 3 for c in cor)}); L = []
    for k in cor:
        if not L or k - L[-1] > max(2, .12 * fps): L.append(k)      # clarão + corte = um evento só
    mov = [k for k in range(1, n) if d[k] > 3 and d[k] == d[max(0, k - 8):k + 9].max() and d[k] > 2 * med[k] and not any(abs(k - c) < 6 for c in L)]
    M.update(video=os.path.abspath(V), dur=round(float(i['format']['duration']), 3), fps=fps, w=i['streams'][0]['width'], h=i['streams'][0]['height'],
             cortes=[dict(t=t(k), forca=round(float(d[k]), 1), clarao=any(abs(k - c) <= 3 for c in cla)) for k in L], escuro=[(t(a), t(b)) for a, b in esc], movimentos=[t(k) for k in mov])


def audio(V, P, voz, musica, M):
    fora = lambda n: os.path.join(P, n)
    if voz: ff('-y', '-i', voz, '-ac', '2', '-ar', '48000', fora('voz.wav')); M['origem_voz'] = 'arquivo separado'
    if musica: ff('-y', '-i', musica, '-ac', '2', '-ar', '48000', fora('fundo.wav')); M['fundo'] = 'música separada'
    if voz or not S.temaudio(V): M.setdefault('fundo', None); M.setdefault('origem_voz', None); return
    r = subprocess.run([sys.executable, os.path.join(SK, 'audio-profissional', 'scripts', 'separar_musica.py'), V, '--saida', P], capture_output=True, text=True)
    if r.returncode: sys.exit('não separou a voz: ' + r.stderr[-400:])
    v, f = C.nivel(C.carregar(fora('voz.wav')), .3), C.nivel(C.carregar(fora('fundo.wav')), .3); nv, nf = np.percentile(v, 85), np.percentile(f, 60)
    if nv < -42: M.update(origem_voz=None, fundo='áudio original (sem fala)'); ff('-y', '-i', V, '-vn', '-ac', '2', '-ar', '48000', fora('fundo.wav')); os.remove(fora('voz.wav'))
    elif nf < nv - 26: M.update(origem_voz='áudio original (não tem música)', fundo=None); os.remove(fora('fundo.wav')); ff('-y', '-i', V, '-vn', '-ac', '2', '-ar', '48000', fora('voz.wav'))
    else: M.update(origem_voz='separada da música', fundo=f'música que já estava no vídeo, {nf - nv:+.0f} dB contra a voz')      # voz + fundo = original exato: nada se perde


def batidas(P):      # pancadas que a trilha de fundo já traz: outro golpe em cima delas vira empilhado
    f = os.path.join(P, 'fundo.wav')
    if not os.path.exists(f): return []
    e = C.nivel(C.carregar(f), .06); top = np.percentile(e, 97); o = []
    for k in range(40, len(e) - 12):
        if e[k:k + 6].max() > e[k - 35:k - 2].max() + 7 and e[k:k + 12].max() > top - 10 and (not o or k - o[-1] > 40): o.append(k)
    return [round(k * .01, 2) for k in o]


def fala(P, palavras, M):
    v = os.path.join(P, 'voz.wav')
    if palavras: w = ler(palavras); w = w.get('palavras', w.get('words', w)) if isinstance(w, dict) else w; M['palavras'] = [dict(w=str(x.get('w', x.get('palavra', x.get('word', x.get('texto', ''))))), ini=float(x.get('ini', x.get('s', x.get('start', x.get('inicio', 0))))), fim=float(x.get('fim', x.get('e', x.get('end', 0))))) for x in w]
    elif os.path.exists(v):
        from faster_whisper import WhisperModel
        x = np.frombuffer(ff('-i', v, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'), np.float32); m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
        M['palavras'] = [dict(w=w.word.strip(), ini=round(w.start, 2), fim=round(w.end, 2)) for s in m.transcribe(x, word_timestamps=True, vad_filter=True)[0] for w in s.words]
    else: M['palavras'] = []
    M['pausas'] = []
    if os.path.exists(v):      # pausa medida no som, não no Whisper
        e = C.nivel(C.carregar(v), .06); ref = np.percentile(e, 80); mudo = e < ref - 22; k = 0
        while k < len(mudo):
            if mudo[k]:
                j = k
                while j < len(mudo) and mudo[j]: j += 1
                if j - k >= 30: M['pausas'].append((round(k * .01, 2), round(j * .01 + .05, 2)))
                k = j
            k += 1


def zonas(M):
    T = [c['t'] for c in M['cortes']]; b = [0.] + T + [M['dur']]; raj = []; k = 0
    while k < len(T):
        j = k
        while j + 1 < len(T) and T[j + 1] - T[j] < .5: j += 1
        if j - k >= 3: raj.append((T[k], T[j]))
        k = j + 1
    M['rajadas'] = raj; M['parados'] = [(round(x, 2), round(y, 2)) for x, y in zip(b, b[1:]) if y - x > 2.5]; M['plano_mediano'] = round(float(np.median(np.diff(b))), 2)
    pm = M['plano_mediano']; M['perfil'] = 'cheio' if pm < 1.1 or len(raj) > 1 else 'medio' if pm < 2.6 else 'discreto'


def frase(M, t, antes=2, depois=5):
    w = M['palavras']; k = next((i for i, x in enumerate(w) if x['fim'] > t), len(w)); return ' '.join(x['w'] for x in w[max(0, k - antes):k + depois] if abs(x['ini'] - t) < 3)


def folhas(M, P):      # um quadro por acontecimento, com tempo e fala: é aqui que se escolhe a matéria do som
    from PIL import Image, ImageDraw, ImageFont
    ev = [(0., 'início')] + [(c['t'], 'CLARÃO' if c['clarao'] else 'corte') for c in M['cortes']] + [(a, 'escurece') for a, _ in M['escuro']] + [(t, 'movimento') for t in M['movimentos']]
    for a, b in M['parados']: ev += [(t, 'parado') for t in np.arange(a + 1.5, b - .7, 1.5)]
    ev = sorted(ev)[:180]; w = 300 if M['w'] > M['h'] else 190; h = int(w * M['h'] / M['w']); fo = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; F = ImageFont.truetype(fo, 13) if os.path.exists(fo) else ImageFont.load_default(13)
    alvo = [min(int((t + (.1 if n != 'movimento' else 0)) * M['fps']), int(M['dur'] * M['fps']) - 2) for t, n in ev]; q = np.frombuffer(ff('-i', M['video'], '-vf', f"fps={M['fps']},scale={w}:{h},select='" + '+'.join(f'eq(n\\,{k})' for k in sorted(set(alvo))) + "',format=rgb24", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'), np.uint8).reshape(-1, h, w, 3)
    ordem = {k: i for i, k in enumerate(sorted(set(alvo)))}; col = 6 if w == 300 else 9; lin = max(1, 1500 // (h + 36)); por = col * lin; nomes = []
    for p in range(0, len(ev), por):
        n_ = len(ev[p:p + por]); I = Image.new('RGB', (col * (w + 4), -(-n_ // col) * (h + 36)), 'black'); D = ImageDraw.Draw(I)
        for i, (t, n) in enumerate(ev[p:p + por]):
            x, y = (i % col) * (w + 4), (i // col) * (h + 36); I.paste(Image.fromarray(q[min(ordem[alvo[p + i]], len(q) - 1)]), (x, y + 34)); D.text((x + 2, y + 1), f'{t:.2f}s {n}', fill='red' if n == 'CLARÃO' else 'yellow', font=F); D.text((x + 2, y + 17), frase(M, t, 1, 4)[:w // 7], fill='white', font=F)
        o = os.path.join(P, f'quadros_{p // por + 1}.jpg'); I.save(o, quality=85); nomes.append(o)
    return nomes


def preparar(a):
    P = a.projeto; os.makedirs(P, exist_ok=True); M = {}; I = {}; err = []
    def img():
        try: imagem(a.video, I)
        except BaseException as e: err.append(e)
    th = threading.Thread(target=img); th.start(); audio(a.video, P, a.voz, a.musica, M); fala(P, a.palavras, M); th.join()
    if err: raise err[0]
    M.update(I); M['batidas'] = batidas(P); zonas(M); F = folhas(M, P); gravar(os.path.join(P, 'momentos.json'), M)
    f = lambda L: '; '.join(f'{x:.2f}–{y:.2f}' for x, y in L) or 'nenhum'
    fr, L = [], []
    for w in M['palavras']:
        if L and (w['ini'] - L[-1]['fim'] > .35 or re.search(r'[.!?]$', L[-1]['w'])): fr.append(L); L = []
        L.append(w)
    fr += [L] if L else []
    T = [f"# {os.path.basename(a.video)}: {M['dur']:.1f}s, {M['w']}x{M['h']}", '', f"- Voz: {M['origem_voz'] or 'não tem fala'} | Fundo: {M['fundo'] or 'não tem música'}",
         f"- {len(M['cortes'])} cortes, plano mediano {M['plano_mediano']} s → perfil sugerido: **{M['perfil']}**", '- Clarões: ' + (', '.join(f"{c['t']:.2f}" for c in M['cortes'] if c['clarao']) or 'nenhum'),
         f"- Rajadas de imagem: {f(M['rajadas'])}", f"- Telas pretas: {f(M['escuro'])}", f"- Batidas que a trilha já tem: {', '.join(map(str, M['batidas'])) or 'nenhuma'}", f"- Planos parados: {f(M['parados'])}", f"- Pausas da fala: {f(M['pausas'])}", f"- Quadros para olhar: {', '.join(F)}", '', '## Fala'] + [f"- {x[0]['ini']:.2f}–{x[-1]['fim']:.2f}: {' '.join(w['w'] for w in x)}" for x in fr]
    open(os.path.join(P, 'leia.md'), 'w').write('\n'.join(T) + '\n'); print('\n'.join(T))


# ---------------------------------------------------------------- propor
PERFIL = {'discreto': dict(grande=30, medio=9, folga=3.5, det=0, golpes_db=-3, sons_db=-3, abre=8), 'medio': dict(grande=18, medio=5.5, folga=2.2, det=.6, golpes_db=-1, sons_db=-1, abre=7), 'cheio': dict(grande=9, medio=3.2, folga=1.3, det=1, golpes_db=0, sons_db=0, abre=6)}
CLIMA = {
    'epico': dict(corpo=['6_big_metal_hit', 'ruin_b', 'bzbc0238_impact_002', 'smash_b', 'angry_e', 'bzbc0253_impact_11', 'dramatic_e', '3_fast_hit_trailer_dry'], grave=['sub_drop_2', 'boom_091', 'boom_005', 'boom_040', 'boom_036'], brilho=['bzbc0226_hit_impact_004', 'signum_source_composite_impact_2', 'transition_shutter_009'], subida=['riser_027', 'riser_088', 'swell_mixed_002', 'riser_035'], whoosh=['w_a_p_epic_whoosh_8', 'bzbc0250_transition_pan_05', 'whoosh_transition_049'], cama='bzbc0238_ambience_020'),
    'tenso': dict(corpo=['cinematic_metallic_hit_boom_trailer_sub', 'long_metal_005', 'distorted_hit_07', 'impact_dark_epic_punch_01', 'bzbc0224_impact_016', 'med_dark_001'], grave=['downer_013', 'boom_036', 'downer_049', 'boom_040'], brilho=['bzbc0226_hit_impact_004', 'transition_shutter_002', 'signum_source_composite_impact_2'], subida=['async_horror_piano', 'reverse_flutter_riser_01', 'cinematic_metallic_riser_trailer_designe_2', 'riser_9'], whoosh=['bzbc0250_transition_05', 'bzbc0253_transition_pan_04', 'airy_whoosh_wind_gust_11'], cama='bzbc0238_rumble_004'),
    'emocional': dict(corpo=['bzbc0224_impact_003', 'boom_036', 'async_impact2', 'dramatic_e'], grave=['sub_low_movement_01', 'boom_005'], brilho=['ping_010', 'ping_020'], subida=['wave_swell_001', 'swell_mixed_002', 'fm_swell_005'], whoosh=['whoosh_air_steady_smooth_02', 'glow_med_c_002', 'glow_med_l_to_r_002'], cama='bzbc0230_ambience_009'),
    'leve': dict(corpo=['bzbc0237_impact_017', 'bzbc0224_impact_003', '3_fast_hit_trailer_dry', 'transition_shutter_017'], grave=['boom_036'], brilho=['transition_shutter_009', 'tiny_transitions_2_281'], subida=['wave_swell_001', 'swell_mixed_002'], whoosh=['whoosh_sound_design_airy_full_forceful_s', 'whoosh_air_steady_smooth_02', 'whoosh_transition_049'], cama=None),
    'digital': dict(corpo=['bzbc0253_impact_11', 'signum_source_composite_impact_2', '3_fast_hit_trailer_dry', 'bzbc0224_impact_016', 'impact_dark_epic_punch_01'], grave=['sub_drop_2', 'boom_005', 'boom_091'], brilho=['signum_source_synth_impact_high_pitched', 'scifi_transition_172', 'scifi_transition_158'], subida=['riser_088', 'riser_9', 'riser_035'], whoosh=['pure_scifi_whoosh_fast_03', 'bzbc0232_transition_011', 'pang_short_r_to_l_003'], cama='bzbc0250_ambience_texture_synth_07')}
DETALHE = ['transition_shutter_009', 'tiny_transitions_2_281', 'transition_shutter_002', 'tiny_transition_010', 'transition_shutter_017', 'tiny_transition_066']


def propor(a):
    P = a.projeto; M = ler(os.path.join(P, 'momentos.json')) or sys.exit('rode preparar antes'); perfil = a.perfil or M['perfil']; R = PERFIL[perfil]; K = CLIMA[a.clima]; dur = M['dur']; giro = int(hashlib.md5(os.path.basename(M['video']).encode()).hexdigest(), 16)
    uso = {}
    def pega(papel):      # roda a lista: golpe seguinte nunca repete, e cada vídeo começa num ponto diferente
        n = uso.get(papel, 0); uso[papel] = n + 1; L = K[papel]; return L[(giro + n) % len(L)]
    T = [c['t'] for c in M['cortes']]; dentro = lambda t, Z: any(x - .02 <= t <= y + .02 for x, y in Z); mx = max([c['forca'] for c in M['cortes']] + [1]); cand = []
    txt, pos = '', []
    for k, x in enumerate(M['palavras']): s = S.sem(x['w']).strip('.,!?;: ') + ' '; pos += [k] * len(s); txt += s
    peso = []
    for rx, tipo, emo, n, pq in S.LEXICO:
        for m in re.finditer(r'\b(?:' + rx + r')\b', txt):
            if n >= 1.3: w = M['palavras'][pos[m.start()]]; peso.append((w['ini'], n, f'"{w["w"]}": {pq}'))
    for i, c in enumerate(M['cortes']):
        t = c['t']; n = c['forca'] / mx; pq = []
        if c['clarao']: n += 1.6; pq.append('clarão na imagem')
        for x, y in M['escuro']:
            if abs(t - x) < .15: n += 1.3; pq.append('corta para o preto')
            elif abs(t - y) < .15: n += 1.5; pq.append('a imagem volta do preto')
        for x, y in M['rajadas']:
            if t == y: n += 1.3; pq.append('fecha a rajada de imagens')
            elif t == x: n += .8; pq.append('começa a rajada')
            elif x < t < y and not c['clarao']: n -= 1
        for x, y in M['parados']:
            if abs(t - y) < .05: n += 1; pq.append(f'quebra um plano parado de {y - x:.1f} s')
        for x, y in M['pausas']:
            if x - .1 <= t <= y + .15: n += .9; pq.append('cai na pausa da fala'); break
        w = [p for p in peso if -.3 < p[0] - t < .6]
        if w: n += w[0][1] * .6; pq.append(w[0][2])
        cand.append(dict(t=t, n=n, pq=pq or ['FRACO: corte comum; diga o que muda ou apague'], corte=True))
    for t, n, pq in peso:      # vídeo de fala: a virada pode estar na palavra, sem corte nenhum
        if not any(abs(t - c['t']) < .6 for c in cand): cand.append(dict(t=t, n=.5 * n + (.9 if any(-.1 < t - y < .2 for _, y in M['pausas']) else 0), pq=[pq], corte=False))
    for k, w in enumerate(M['palavras']):      # número dito em voz alta: o ouvido procura o dado
        if re.search(r'\d', w['w']) and not any(abs(w['ini'] - c['t']) < .8 for c in cand): cand.append(dict(t=w['ini'], n=1., pq=[f'número dito: "{w["w"]}"'], corte=False))
    for _, y in M['pausas']:      # a fala volta depois de uma pausa: frase nova, assunto novo
        if y > .8 and not any(abs(y - c['t']) < .8 for c in cand): cand.append(dict(t=y, n=.76, pq=['FRACO: só a fala que volta da pausa; troque o motivo ou apague'], corte=False))
    for t in M['movimentos']:
        if len(T) < dur / 5 and not any(abs(t - c['t']) < .8 for c in cand): cand.append(dict(t=t, n=.8, pq=['FRACO: movimento na imagem; diga o que se move ou apague'], corte=False))
    cand = [c for c in cand if .05 < c['t'] < dur - 1]      # no último segundo não cabe a cauda
    G = []; livre = lambda t, f: all(abs(t - g['t']) >= f for g in G)
    for c in sorted(cand, key=lambda c: -c['n']):
        ng = sum(g['tam'] == 'grande' for g in G); grande = ng < max(1, int(dur / R['grande'])) and c['n'] >= 1.6 and c['t'] > 1.2 and c['corte'] and all(abs(c['t'] - g['t']) > 5 for g in G if g['tam'] == 'grande')
        if not livre(c['t'], R['folga'] * (1.3 if grande else 1)) or (not grande and len(G) - ng >= max(1, int(dur / R['medio']))) or c['n'] < .75: continue
        G.append(dict(t=c['t'], tam='grande' if grande else 'medio' if c['n'] > 1.1 and a.clima != 'leve' else 'pequeno', porque='; '.join(c['pq']) + (f' — fala: "{frase(M, c["t"], 1, 5)}"' if M['palavras'] else '')))
    G.sort(key=lambda g: g['t']); ant = 0
    for g in G:
        g['corpo'] = pega('corpo')
        if g['tam'] != 'pequeno': g['grave'] = pega('grave')
        if g['tam'] == 'grande' or 'clarão' in g['porque']: g['brilho'] = pega('brilho')
        esp = g['t'] - ant
        if not a.musica_nova and any(abs(g['t'] - b) < .35 for b in M.get('batidas', [])): g['db'] = -6; g['porque'] += ' (a trilha já bate aqui: só reforço)'
        if g['tam'] == 'grande' and esp > 1.5: g['subida'] = pega('subida'); g['subida_dur'] = round(min(1.8, esp - .5), 1)
        elif g['tam'] == 'medio' and esp > 3 and perfil != 'discreto' and uso.get('subida', 0) % 2 == 1: g['subida'] = pega('subida'); g['subida_dur'] = .8
        if esp < 1.2: g['vazio'] = round(max(0, esp * .25), 2)
        ant = g['t']
    sons = []; lado = .35
    for t in T:
        if not livre(t, .12): continue
        if dentro(t, M['rajadas']) and R['det'] and len([s for s in sons if abs(s['t'] - t) < .28]) == 0:
            sons.append(dict(t=t, som=DETALHE[(giro + len(sons)) % len(DETALHE)], db=-11, dur=.3, pan=lado, porque='uma imagem da rajada: ' + (frase(M, t, 0, 2) or 'veja o quadro'))); lado = -lado
    for t in M['movimentos']:
        if R['det'] and livre(t, .8) and all(abs(t - s['t']) > 2.5 for s in sons) and len([s for s in sons if s.get('marca')]) < dur / 8:
            sons.append(dict(t=t, som=pega('whoosh'), db=-13, marca='pico', antes=.35, dur=.95, porque='FRACO: movimento na imagem; diga o que se move ou apague'))
    for x, y in M['escuro']:
        if y - x > 1 and a.clima != 'leve': sons.append(dict(t=round(x + .25, 2), som=['ping_003', 'ping_036', 'ping_020'][len(sons) % 3], db=-15, dur=min(3, y - x), sala=2.5, porque='tela preta: um som só, com espaço'))
    camas = []; mus = []
    if a.musica_nova: mus = [dict(arq=os.path.abspath(a.musica_nova), de=a.de, ini=0, fim=dur, db=-11, sai=1.5)]
    elif M['fundo']: mus = [dict(arq='fundo.wav', de=0, ini=0, fim=dur, como_esta=True)]
    elif K['cama'] and perfil != 'discreto': camas = [dict(som=K['cama'], ini=0, fim=dur, db=-21)]
    J = dict(rascunho=True, perfil=perfil, clima=a.clima, video=M['video'], voz='voz.wav' if M['origem_voz'] else None, golpes_db=R['golpes_db'], sons_db=R['sons_db'], abre_fx=R['abre'], musica=mus, camas=camas, golpes=G, sons=sorted(sons, key=lambda s: s['t']))
    if not M['origem_voz']: J['voz'] = 'mudo.wav'; ff('-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '1', os.path.join(P, 'mudo.wav'))
    gravar(os.path.join(P, 'cinema.json'), J); print(f"rascunho {perfil}/{a.clima}: {len(G)} golpes ({sum(g['tam'] == 'grande' for g in G)} grandes), {len(sons)} detalhes → {P}/cinema.json")
    for g in sorted(G + sons, key=lambda g: g['t']): print(f"{g['t']:7.2f}s {g.get('tam', 'detalhe'):<8} {g.get('corpo', g.get('som')):<40} {g['porque'][:120]}")


# ---------------------------------------------------------------- conferir e montar
def conferir(P):
    J = ler(os.path.join(P, 'cinema.json')) or sys.exit('falta cinema.json: rode propor'); M = ler(os.path.join(P, 'momentos.json')); dur = M['dur']; R = PERFIL[J.get('perfil', 'medio')]; E, V = [], []; G = sorted(J['golpes'], key=lambda g: g['t'])
    if J.get('rascunho'): E.append('ainda é rascunho: olhe os quadros, ajuste som por som e apague "rascunho"')
    ids = set(C.catalogo()) | {b['id'] for b in ler(os.path.join(SK, 'efeitos-sonoros', 'biblioteca', 'biblioteca.json'))}
    for x in G + J['sons'] + J.get('camas', []):
        for k in ('som', 'corpo', 'grave', 'brilho', 'subida'):
            for s in ([x[k]] if isinstance(x.get(k), str) else x.get(k) or []):
                if s not in ids and not os.path.exists(s): E.append(f'som "{s}" não existe')
        if x.get('t', 0) > dur: E.append(f"{x['t']}s: depois do fim do vídeo")
    for x in G + J['sons']:
        if x.get('porque', '').startswith('FRACO') or not x.get('porque'): E.append(f"{x['t']}s: som sem motivo ({x.get('porque') or 'vazio'})")
    gr = [g['t'] for g in G if g['tam'] == 'grande']; ev = [c['t'] for c in M['cortes']] + [t for z in M['escuro'] for t in z] + M['movimentos'] + [w['ini'] for w in M['palavras']]
    if any(b - a < 4 for a, b in zip(gr, gr[1:])): V.append('dois golpes grandes a menos de 4 s: um deles deve ser médio')
    if len(gr) > max(1, dur / R['grande']) + 1: V.append(f'{len(gr)} golpes grandes: muito para o perfil {J.get("perfil")}')
    if len(G) > 1.4 * dur * (1 / R['medio'] + 1 / R['grande']) + 2: E.append(f'{len(G)} golpes em {dur:.0f} s é poluição para o perfil {J.get("perfil")}')
    for g in G:
        d = min([abs(g['t'] - t) for t in ev] or [0])
        if d > .09: V.append(f"{g['t']}s: golpe fora de corte, clarão, preto ou palavra ({d:.2f} s do mais perto)")
        if any(m.get('como_esta') for m in J.get('musica', [])) and g.get('db', 0) > -4 and any(abs(g['t'] - b) < .35 for b in M.get('batidas', [])): V.append(f"{g['t']}s: a trilha original já tem batida aqui; use db -6 ou tire")
    for a, b in zip(G, G[1:]):
        if a['corpo'] == b['corpo']: V.append(f"{b['t']}s: mesmo corpo do golpe anterior")
    raj = lambda t: any(x - .02 <= t <= y + .02 for x, y in M['rajadas']); fora = [c['t'] for c in M['cortes'] if not raj(c['t'])]; tudo = [x['t'] for x in G + J['sons']]
    if len(fora) >= 6:
        c = sum(any(abs(t - x) < .15 for x in tudo) for t in fora) / len(fora)
        if c > .65: V.append(f'{c:.0%} dos cortes comuns têm som: tire os que não contam nada')
    for e in E: print('ERRO   ', e)
    for v in V: print('ATENÇÃO', v)
    return not E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True)
    a = s.add_parser('preparar'); a.add_argument('video'); a.add_argument('--projeto', required=True); a.add_argument('--voz'); a.add_argument('--musica'); a.add_argument('--palavras')
    a = s.add_parser('propor'); a.add_argument('--projeto', required=True); a.add_argument('--clima', default='epico', choices=list(CLIMA)); a.add_argument('--perfil', choices=list(PERFIL)); a.add_argument('--musica-nova'); a.add_argument('--de', type=float, default=0)
    a = s.add_parser('montar'); a.add_argument('--projeto', required=True); a.add_argument('--saida', required=True); a = ap.parse_args()
    if a.c == 'preparar': preparar(a)
    if a.c == 'propor': propor(a)
    if a.c == 'montar':
        if not conferir(a.projeto): sys.exit(1)
        C.montar(os.path.join(a.projeto, 'cinema.json'), a.saida)


if __name__ == '__main__': main()
