#!/usr/bin/env python3
"""Direção musical: entende a faixa (batida, partes, subidas, quedas, impactos) e encaixa no vídeo. Leia o SKILL.md.

  musica.py analisar FAIXA [--saida f.json]                     mapa da música
  musica.py buscar "tenso misterioso" [--bpm 80-110] [--dur 60] [--max 10]   catálogo local (1.443 faixas, CC BY: exige crédito)
  musica.py referencia AUDIO_OU_VIDEO --clima "épico" [--max 8]  faixas do catálogo com andamento parecido com o da referência
  musica.py baixar "Título" --saida pasta                        baixa a faixa e grava o crédito
  musica.py plano FAIXA --projeto P [--alvo 14.2]                escolhe o trecho para a virada da música cair no grande momento
  musica.py mixar --projeto P [--sob-voz -10] [--nas-pausas 4]   gera P/som/musica.wav no tempo do vídeo, baixando sob a fala
Depois: som.py montar --projeto P --musica P/som/musica.wav --musica-pronta --saida V.mp4
"""
import argparse, gzip, json, os, re, subprocess, sys, unicodedata, urllib.request
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); CAT = os.path.join(AQUI, '..', 'catalogo', 'incompetech.json.gz')
sem = lambda s: unicodedata.normalize('NFD', str(s).lower()).encode('ascii', 'ignore').decode()
HUMOR = {'tenso': 'suspenseful dark', 'suspense': 'suspenseful mysterious eerie', 'misterio': 'mysterious mystical', 'medo': 'eerie unnerving dark', 'triste': 'somber', 'emocao': 'somber uplifting calming', 'saudade': 'somber calming relaxed',
         'esperanca': 'uplifting bright', 'alegre': 'bright bouncy uplifting', 'epico': 'epic driving', 'acao': 'action driving aggressive intense', 'energia': 'driving grooving intense', 'esporte': 'driving action aggressive', 'calmo': 'calming relaxed',
         'elegante': 'grooving relaxed', 'groove': 'grooving', 'humor': 'humorous bouncy', 'comico': 'humorous bouncy', 'fe': 'uplifting calming mystical', 'investigacao': 'mysterious suspenseful', 'urgente': 'intense driving', 'agressivo': 'aggressive intense'}
TOM = ['Dó', 'Dó#', 'Ré', 'Ré#', 'Mi', 'Fá', 'Fá#', 'Sol', 'Sol#', 'Lá', 'Lá#', 'Si']


def ler(p, d=None): return json.load(open(p)) if os.path.exists(p) else d
def gravar(p, d): os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)


def pcm(p, sr, canais=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-ac', str(canais), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32); return x.reshape(-1, 2).astype(np.float64) if canais == 2 else x


def batidas(y, sr):
    try:
        import torch; from beat_this.inference import Audio2Beats
        b, d = Audio2Beats(checkpoint_path='final0', device='cpu', dbn=False)(y, sr)
        if len(b) > 8: return np.array(b), np.array(d), 'beat_this'
    except Exception as e: print(f'(beat_this indisponível: {str(e)[:80]}; usando librosa, menos preciso)', file=sys.stderr)
    import librosa
    b = librosa.beat.beat_track(y=y, sr=sr, units='time', tightness=200)[1]; return b, b[::4], 'librosa'


def analisar(faixa):
    import librosa
    sr = 22050; y = pcm(faixa, sr); dur = len(y) / sr; bt, dn, motor = batidas(y, sr)
    k = min(16, max(1, len(bt) // 2)); per = np.median((bt[k:] - bt[:-k]) / k) if len(bt) > 2 else .5; ibi = np.diff(bt) if len(bt) > 1 else np.array([.5]); firme = float((np.abs(ibi / per - 1) < .08).mean())
    H = 512; S = np.abs(librosa.stft(y, n_fft=2048, hop_length=H)) ** 2; f = librosa.fft_frequencies(sr=sr); fr = sr / H
    db = lambda m: 10 * np.log10(m + 1e-10); tot = db(S.sum(0)); gr = db(S[f < 150].sum(0)); ag = db(S[f > 3000].sum(0)); tot -= np.percentile(tot, 95); gr -= np.percentile(gr, 95); ag -= np.percentile(ag, 95)
    med = lambda v, a, b: float(10 * np.log10(np.mean(10 ** (v[int(a * fr):max(int(a * fr) + 1, int(b * fr))] / 10)) + 1e-10))
    g = dn if len(dn) > 7 else bt[::4] if len(bt) > 28 else np.arange(0, dur, 2.); g = np.unique(np.concatenate([[0], g[g > .2], [dur]])); g = g[np.concatenate([[True], np.diff(g) > .4])]
    ch = librosa.feature.chroma_stft(S=S, sr=sr); C = [ch[:, int(a * fr):max(int(a * fr) + 1, int(b * fr))].mean(1) for a, b in zip(g, g[1:])]
    X = np.array([[med(tot, a, b), med(gr, a, b), med(ag, a, b)] for a, b in zip(g, g[1:])]); X = np.maximum(X, -40); Z = np.hstack([X / 6, np.array(C) * 2])
    nov = np.zeros(len(Z)); w = 4                                                   # onde o "antes" é diferente do "depois" = muda a parte
    for i in range(2, len(Z) - 1): nov[i] = np.linalg.norm(Z[max(0, i - w):i].mean(0) - Z[i:i + w].mean(0))
    lim = nov.mean() + .6 * nov.std(); pc = [i for i in range(2, len(Z) - 1) if nov[i] > lim and nov[i] == nov[max(0, i - 3):i + 4].max()]; fr_ = [0] + pc + [len(Z)]
    partes = []
    for a, b in zip(fr_, fr_[1:]):
        e = float(X[a:b, 0].mean()); partes.append(dict(ini=round(float(g[a]), 2), fim=round(float(g[b]), 2), energia=round(e, 1), nivel='cheia' if e > -5 else 'média' if e > -11 else 'baixa' if e > -22 else 'quase silêncio', grave=round(float(X[a:b, 1].mean()), 1)))
    s = np.convolve(np.maximum(tot, -45), np.ones(int(fr * 1.5)) / int(fr * 1.5), 'same'); passo = int(fr / 2); e2 = s[::passo]; sub = []; i = 0
    while i < len(e2) - 4:                                                          # crescendo: sobe 5 dB ou mais em 3 a 16 s quase sem recuar
        j = i
        while j + 1 < len(e2) and e2[j + 1] > e2[j] - .5 and j - i < 32: j += 1
        if e2[j] - e2[i] >= 5 and j - i >= 6: sub.append(dict(ini=round(i / 2, 1), fim=round(j / 2, 1), ganho_db=round(float(e2[j] - e2[i]), 1))); i = j
        i += 1
    # entrada/queda: degrau de energia (1,5 s antes x 1,5 s depois), só o pico de cada degrau, com o instante refinado em 0,1 s
    p1 = max(1, int(fr / 10)); T_ = np.maximum(tot, -40)[:len(tot) // p1 * p1].reshape(-1, p1).mean(1); G_ = np.maximum(gr, -40)[:len(gr) // p1 * p1].reshape(-1, p1).mean(1); u = p1 / fr; w = int(1.5 / u); deg = np.zeros(len(T_))
    for i in range(w, len(T_) - w): deg[i] = .5 * (T_[i:i + w].mean() - T_[i - w:i].mean()) + .5 * (G_[i:i + w].mean() - G_[i - w:i].mean())
    ent, que = [], []; v = int(3 / u)
    for i in range(w, len(T_) - w):
        fica = T_[i:i + 4 * w].mean() - T_[max(0, i - 4 * w):i].mean()      # respiro de frase não conta: a mudança tem de durar uns 6 s
        d = deg[i] if abs(fica) > 2.5 and fica * deg[i] > 0 else 0; viz = deg[max(0, i - v):i + v + 1]
        if d > 4.5 and d == viz.max(): ent.append(dict(t=round(i * u, 2), forca=round(float(d), 1)))
        if d < -5 and d == viz.min(): que.append(dict(t=round(i * u, 2), forca=round(float(-d), 1)))
    for e in ent + que:                                                             # prende no tempo mais próximo
        if len(bt) and np.abs(bt - e['t']).min() < .2: e['t'] = round(float(bt[np.argmin(np.abs(bt - e['t']))]), 2)
    sub = [c for c in sub if not any(c['ini'] - .8 <= e['t'] <= c['fim'] and e['forca'] > .75 * c['ganho_db'] for e in ent)]    # degrau não é crescendo
    on = librosa.onset.onset_strength(S=db(S[f < 200]), sr=sr, hop_length=H); on[0] = 0
    imp = [i for i in range(4, len(on) - 4) if on[i] > np.percentile(on, 98.5) and on[i] == on[i - 4:i + 5].max() and gr[i:i + 6].max() > -6]; imp = sorted(sorted(imp, key=lambda i: -on[i])[:40]); q = np.array(imp) / fr if imp else np.zeros(0)
    q = np.array([bt[np.argmin(np.abs(bt - t))] if len(bt) and np.abs(bt - t).min() < .07 else t for t in q]); sil = []; m = tot < -38; a = None
    for i, v in enumerate(np.append(m, False)):
        if v and a is None: a = i
        if not v and a is not None:
            if (i - a) / fr > .25: sil.append(dict(ini=round(a / fr, 2), fim=round(i / fr, 2)))
            a = None
    pt = {}
    for t in bt: pt[round(float(t), 3)] = 1
    for t in dn: pt[round(float(t), 3)] = 2
    for t in q:
        z = min(pt, key=lambda x: abs(x - t), default=None)
        if z is not None and abs(z - t) < .08: pt[z] = max(pt[z], 3)
    for p in partes[1:] + ent:
        z = min(pt, key=lambda x: abs(x - p.get('ini', p.get('t'))), default=None)
        if z is not None and abs(z - p.get('ini', p.get('t'))) < .3: pt[z] = 4
    cm = ch.mean(1); MA = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]; MI = [6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
    tom = max(((np.corrcoef(np.roll(q_, k), cm)[0, 1], f'{TOM[k]} {n}') for k in range(12) for q_, n in ((MA, 'maior'), (MI, 'menor'))))[1]
    return dict(faixa=os.path.abspath(faixa), dur=round(dur, 2), bpm=round(60 / float(per), 1), grade_firme=round(firme, 2), motor=motor, tom=tom, partes=partes, crescendos=sub, entradas=ent, quedas=que, impactos=[round(float(t), 3) for t in q], silencios=sil,
                pontos_de_corte=[[t, p] for t, p in sorted(pt.items())])


def resumo(A):
    print(f"{os.path.basename(A['faixa'])}: {A['dur']:.0f}s, {A['bpm']} BPM, {A['tom']} ({A['motor']})" + ('' if A['grade_firme'] > .8 else '  ATENÇÃO: andamento solto; não corte pela grade, corte pela frase'))
    print('partes:   ', ' | '.join(f"{p['ini']:.0f}-{p['fim']:.0f}s {p['nivel']}" for p in A['partes'])); print('sobe em:  ', ', '.join(f"{c['ini']}→{c['fim']}s (+{c['ganho_db']} dB)" for c in A['crescendos']) or '-')
    print('entra forte:', ', '.join(f"{e['t']}s" for e in A['entradas']) or '-', '| esvazia:', ', '.join(f"{e['t']}s" for e in A['quedas']) or '-', '| silêncio:', ', '.join(f"{e['ini']}s" for e in A['silencios']) or '-')


def catalogo(): return json.load(gzip.open(CAT))


def buscar(clima, bpm=None, dur=None, n=10):
    q = [t for w in re.findall(r'\w+', sem(clima)) if len(w) > 2 or w == 'fe' for t in next((v for k, v in HUMOR.items() if w[:4] == k[:4]), w).split()]; L = []
    for t, d, b, fe, ins, de, u in catalogo():
        a, c = sem(fe), sem(de + ' ' + t + ' ' + ins); p = sum(3 * (x in a) + (x in c) for x in q)
        if not p: continue
        if bpm and b: p -= min(abs(np.log2(b / x)) for x in np.linspace(bpm[0], bpm[1], 9)) * 8
        elif bpm: p -= 2
        if dur and d < dur: p -= 2
        L.append((p, t, d, b, fe, ins))
    for p, t, d, b, fe, ins in sorted(L, key=lambda x: (-x[0], x[1]))[:n]: print(f'{t[:34]:<36}{d // 60}:{d % 60:02d}  {b or "?":>4} BPM  {fe[:46]:<48}{ins[:50]}')
    print('Kevin MacLeod (incompetech.com), CC BY 4.0: uso comercial livre COM crédito na descrição do vídeo.\nSem crédito obrigatório: fluxo-rapido/scripts/buscar_musica.py (Mixkit).')


def baixar(t, saida):
    x = next((x for x in catalogo() if sem(x[0]) == sem(t)), None) or sys.exit('título não está no catálogo'); os.makedirs(saida, exist_ok=True); p = os.path.join(saida, re.sub(r'\W+', '_', sem(x[0])) + '.mp3')
    open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(x[6], headers={'User-Agent': 'Mozilla/5.0'}), timeout=90).read())
    cr = f'"{x[0]}" Kevin MacLeod (incompetech.com), licença CC BY 4.0 (creativecommons.org/licenses/by/4.0)'; open(os.path.join(saida, 'CREDITOS.txt'), 'a').write(cr + '\n'); print(p, '\nPONHA NA DESCRIÇÃO DO VÍDEO:', cr)


def plano(faixa, P, alvo):
    A = analisar(faixa); M = ler(os.path.join(P, 'som', 'momentos.json')) or sys.exit('rode antes: som.py analisar VIDEO --projeto P'); S = ler(os.path.join(P, 'som', 'som.json'), {}); D = M['dur']
    if alvo is None: alvo = next((m['t'] for m in S.get('momentos', []) if m.get('grande_momento')), None)
    en = lambda t: next((p['energia'] for p in A['partes'] if p['ini'] <= t < p['fim']), -40); cand = []
    ev = [(e['t'], 3 + e['forca'] / 6, 'a música entra forte') for e in A['entradas']] + [(c['fim'], 2 + c['ganho_db'] / 8, 'auge do crescendo') for c in A['crescendos']] + [(p['ini'], 1.5, 'muda a parte') for p in A['partes'][1:]] + [(t, 1.2, 'impacto') for t in A['impactos']]
    pc = np.array([t for t, p in A['pontos_de_corte'] if p >= 2] or [0]); cor = np.array(M.get('cortes', []))
    if alvo is None: ev = [(p['ini'], 1 + (p['energia'] + 12) / 10, 'começo de parte') for p in A['partes']]
    for t, p, pq in ev:
        o = t - (alvo or 0)
        if o < -.02: continue
        o = max(0, o); n = p; mot = [pq + (f' aos {t:.1f}s da faixa, em cima de {alvo:.1f}s do vídeo' if alvo else '')]
        if en(o + .5) < -14: n -= 1.5; mot.append('começa baixa')
        if o + D > A['dur']: n -= 1; mot.append('falta música no fim (emenda por compasso)')
        if len(cor):
            q = np.mean([np.abs(pc - (c + o)).min() < .1 for c in cor]); n += q; mot.append(f'{q:.0%} dos cortes já caem no tempo forte')
        cand.append(dict(inicio_faixa=round(float(o), 3), nota=round(float(n), 2), porque='; '.join(mot)))
    cand = sorted(cand, key=lambda x: -x['nota'])[:4] or [dict(inicio_faixa=0, nota=0, porque='sem encaixe melhor')]
    pl = dict(faixa=A['faixa'], bpm=A['bpm'], alvo=alvo, inicio_faixa=cand[0]['inicio_faixa'], porque=cand[0]['porque'], outras=cand[1:], analise=A); gravar(os.path.join(P, 'som', 'musica.json'), pl); resumo(A); print(f"\ntrecho: começa em {pl['inicio_faixa']}s da faixa. {pl['porque']}")
    if A['grade_firme'] > .8 and len(cor):
        aj = [(c, float(pc[np.argmin(np.abs(pc - (c + pl['inicio_faixa'])))] - pl['inicio_faixa'])) for c in cor]; aj = [(c, round(z, 2)) for c, z in aj if .04 < abs(z - c) < .3]
        if aj: print('cortes perto do tempo forte (mude SÓ os que não cortam fala):', ', '.join(f'{c}→{z}s' for c, z in aj[:12]))


def estender(x, sr, A, o, N):
    """a faixa acaba antes do vídeo: volta para um compasso parecido, emendando no tempo forte"""
    y = x[int(o * sr):]; d = [t for t, p in A['pontos_de_corte'] if p >= 2]
    while len(y) < N:
        cauda = [t for t in d if o + 8 < t < A['dur'] - 6]
        if len(cauda) < 8: y = np.concatenate([y, y]); break
        f = lambda t: x[int(t * sr):int(t * sr) + int(2 * sr)]; z = cauda[-1]; az = np.abs(np.fft.rfft(f(z).mean(1), 65536))[:16000]; v = min((t for t in cauda if t < z - 10), key=lambda t: -np.corrcoef(az, np.abs(np.fft.rfft(f(t).mean(1), 65536))[:16000])[0, 1], default=cauda[0])
        c = int((z - A['dur']) * sr) + len(y); k = int(.04 * sr); w = np.linspace(0, 1, k)[:, None]; n = x[int(v * sr) - k:]; y = np.concatenate([y[:c - k], y[c - k:c] * (1 - w) + n[:k] * w, n[k:]])
    return y[:N]


def mixar(P, sob, pausa, fim):
    import soundfile as sf
    pl = ler(os.path.join(P, 'som', 'musica.json')) or sys.exit('rode plano antes'); M = ler(os.path.join(P, 'som', 'momentos.json')); sr = 48000; N = int(M['dur'] * sr); y = estender(pcm(pl['faixa'], sr, 2), sr, pl['analise'], pl['inicio_faixa'], N)
    sys.path.insert(0, os.path.join(AQUI, '..', '..', 'efeitos-sonoros', 'scripts')); import som
    W = M.get('palavras', []); tem = som.temaudio(M['video']); voz = som.nivel_voz(som.carregar(M['video']), W) if tem else -20.
    nm = float(np.percentile(som.rms_db(y, 7200, 4800), 70)); y = np.pad(y, ((0, max(0, N - len(y))), (0, 0)))
    h = 480; n = N // h + 1; g = np.full(n, float(pausa)); t = np.arange(n) / 100
    if tem and not W: g[:] = 0
    for i, w in enumerate(W):                                                       # baixa um pouco antes da fala; só sobe em pausa de verdade
        prox = W[i + 1]['ini'] if i + 1 < len(W) else w['fim'] + 9; z = prox if prox - w['fim'] < .9 else w['fim'] + .25; g[(t >= w['ini'] - .2) & (t <= z)] = 0
    a = np.exp(-1 / 12); b = np.exp(-1 / 35); s = g.copy()
    for i in range(1, n): c = a if g[i] < s[i - 1] else b; s[i] = c * s[i - 1] + (1 - c) * g[i]
    y *= 10 ** ((voz + sob - nm + np.interp(np.arange(N) / h, np.arange(n), s)) / 20)[:, None]; k = int(fim * sr); y[-k:] *= (np.linspace(1, 0, k) ** 1.5)[:, None]; e = int(.03 * sr); y[:e] *= np.linspace(0, 1, e)[:, None]
    p = os.path.join(P, 'som', 'musica.wav'); sf.write(p, np.clip(y, -1, 1), sr, subtype='PCM_24'); print(f'{p}: voz {voz:.1f} dB, música {sob:+.0f} dB sob a fala e {sob + pausa:+.0f} dB nas pausas')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True)
    a = s.add_parser('analisar'); a.add_argument('faixa'); a.add_argument('--saida')
    a = s.add_parser('buscar'); a.add_argument('clima'); a.add_argument('--bpm'); a.add_argument('--dur', type=int); a.add_argument('--max', type=int, default=10)
    a = s.add_parser('referencia'); a.add_argument('faixa'); a.add_argument('--clima', required=True); a.add_argument('--max', type=int, default=8)
    a = s.add_parser('baixar'); a.add_argument('titulo'); a.add_argument('--saida', required=True)
    a = s.add_parser('plano'); a.add_argument('faixa'); a.add_argument('--projeto', required=True); a.add_argument('--alvo', type=float)
    a = s.add_parser('mixar'); a.add_argument('--projeto', required=True); a.add_argument('--sob-voz', type=float, default=-10); a.add_argument('--nas-pausas', type=float, default=4); a.add_argument('--fim', type=float, default=1.5)
    a = ap.parse_args()
    if a.c == 'analisar': A = analisar(a.faixa); resumo(A); a.saida and gravar(a.saida, A)
    if a.c == 'buscar': buscar(a.clima, tuple(map(float, a.bpm.split('-'))) if a.bpm else None, a.dur, a.max)
    if a.c == 'referencia': A = analisar(a.faixa); resumo(A); print(); buscar(a.clima, (A['bpm'] * .95, A['bpm'] * 1.05), None, a.max)
    if a.c == 'baixar': baixar(a.titulo, a.saida)
    if a.c == 'plano': plano(a.faixa, a.projeto, a.alvo)
    if a.c == 'mixar': mixar(a.projeto, a.sob_voz, a.nas_pausas, a.fim)


if __name__ == '__main__': main()
