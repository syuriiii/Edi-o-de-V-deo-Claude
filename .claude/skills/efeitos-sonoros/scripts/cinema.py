#!/usr/bin/env python3
"""Som de cinema em camadas: cada golpe = vazio antes + subida + corpo + grave + brilho + cauda larga. Leia CINEMA.md.

  cinema.py kit                                   baixa o kit profissional (133 sons, ~180 MB) para ~/.cache/sons-pro
  cinema.py buscar "riser" [--max 15]             acha no kit e no índice de 7.488 sons profissionais (inglês)
  cinema.py baixar N --id nome --funcao whoosh    baixa um som do índice (N da busca) e mede
  cinema.py montar cinema.json --saida V.mp4      mixa, mede contra a referência e grava o relatório ao lado do json
"""
import argparse, concurrent.futures as cf, gzip, json, os, re, subprocess, sys, urllib.parse
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); PRO = os.path.join(AQUI, '..', 'pro'); CACHE = os.path.expanduser('~/.cache/sons-pro'); SR = 48000
ler = lambda p, d=None: json.load(open(p)) if os.path.exists(p) else d
db = lambda x: 10 ** (x / 20)
EXTRA = os.path.join(CACHE, 'extra.json')


def carregar(p, ini=0, dur=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ini)] if ini else []) + (['-t', str(dur)] if dur else []) + ['-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def filtro(x, tipo, f, ordem=4):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(ordem, f, tipo, fs=SR, output='sos'), x, axis=0) if len(x) > 200 else x


def nivel(x, w=.15, h=.01):
    p = (x ** 2).mean(1); W = min(len(p), int(w * SR)); c = np.r_[0, np.cumsum(p)]; i = np.arange(0, max(1, len(p) - W + 1), int(h * SR))
    return 10 * np.log10((c[i + W] - c[i]) / W + 1e-12)


def ataque(x):      # primeiro instante a 10 dB do pico: é onde o ouvido marca a pancada
    e = nivel(x, .02, .005); return float(np.nonzero(e > e.max() - 10)[0][0] * .005)


def largura(x):
    m, s = x.mean(1), (x[:, 0] - x[:, 1]) / 2; return 10 * np.log10(((s ** 2).mean() + 1e-15) / ((m ** 2).mean() + 1e-15))


# ---------------------------------------------------------------- sons
def catalogo():
    K = {k['id']: k for k in ler(os.path.join(PRO, 'kit.json'))}; K.update({k['id']: k for k in ler(EXTRA, [])}); return K


def baixar1(k):
    o = os.path.join(CACHE, k['id'] + '.flac')
    if os.path.exists(o): return True
    os.makedirs(CACHE, exist_ok=True); t = o + '.wav'
    r = subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '120', '-o', t, f"https://archive.org/download/sonniss-gdc-{k['ano']}-game-audio-bundle-normalized/" + urllib.parse.quote(k['arquivo'])])
    if r.returncode == 0: r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t, '-ac', '2', '-ar', str(SR), '-sample_fmt', 's32', '-f', 'flac', o + '.tmp'])
    if os.path.exists(t): os.remove(t)
    if r.returncode: return False
    os.replace(o + '.tmp', o); return True


def som(i):
    K = catalogo()
    if i in K:
        if not baixar1(K[i]): sys.exit(f'{i}: não baixou (archive.org fora do ar?). Tente de novo.')
        return carregar(os.path.join(CACHE, i + '.flac'))
    B = {b['id']: b for b in ler(os.path.join(AQUI, '..', 'biblioteca', 'biblioteca.json'))}      # a biblioteca antiga continua valendo (foley, ambiente)
    if i in B: return carregar(os.path.join(AQUI, '..', 'biblioteca', B[i]['arquivo']))
    if os.path.exists(i): return carregar(i)
    sys.exit(f'som "{i}" não existe no kit, na biblioteca nem como arquivo')


def buscar(q, n):
    T = [t.lower() for t in re.findall(r'\w+', q)]; bate = lambda s: all(t in s.lower() for t in T)
    for k in catalogo().values():
        if bate(k['id'] + ' ' + k['arquivo'] + ' ' + k['funcao']): print(f"KIT  {k['id']:<42}{k['funcao']:<9}{k['dur']:>6.1f}s  grave {k['sub']:>2}%  agudo {k['ar']:>4}%  largura {k['larg']}")
    I = json.load(gzip.open(os.path.join(PRO, 'indice_sonniss.json.gz'), 'rt')); L = [(i, x) for i, x in enumerate(I) if bate(x[1])]
    for i, x in L[:n]: print(f'{i:<6}{x[2]:>6.1f}s {x[3]:>5.1f}MB  {x[1]}')
    print(f'{len(L)} no índice. Baixe com: cinema.py baixar N --id nome --funcao golpe|grave|subida|whoosh|braam|textura|detalhe')


def baixar(n, nome, funcao):
    a, arq, *_ = json.load(gzip.open(os.path.join(PRO, 'indice_sonniss.json.gz'), 'rt'))[n]; k = dict(id=nome, funcao=funcao, ano=a, arquivo=arq)
    if not baixar1(k): sys.exit('não baixou')
    x = carregar(os.path.join(CACHE, nome + '.flac')); F = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    k.update(dur=round(len(x) / SR, 2), larg=round(float(largura(x)), 1), sub=round(float(100 * F[f < 70].sum() / F.sum())), ar=round(float(100 * F[f > 6000].sum() / F.sum()), 1), pico=round(float(nivel(x, .05).argmax() * .01), 2))
    L = [e for e in ler(EXTRA, []) if e['id'] != nome] + [k]; json.dump(L, open(EXTRA, 'w'), ensure_ascii=False, indent=0); print(k)


# ---------------------------------------------------------------- golpe em camadas
# níveis medidos na referência (reels da Lightyear): janela de 150 ms, contra a voz
TAM = {'grande': dict(alvo=2, vazio=.45, fundo=-22, subida=1.6, cauda=2.6), 'medio': dict(alvo=-1.5, vazio=.28, fundo=-14, subida=.7, cauda=1.5), 'pequeno': dict(alvo=-7, vazio=0, fundo=0, subida=0, cauda=.6)}


def cauda(x, seg, semente):      # sala grande em estéreo: ruído diferente em cada lado, agudo morre antes do grave
    from scipy.signal import fftconvolve
    r = np.random.default_rng(semente); n = int(seg * 1.4 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for lo, hi, m in ((120, 600, 1.0), (600, 2500, .75), (2500, 9000, .4)): ir += filtro(r.standard_normal((n, 2)), 'bandpass', [lo, hi], 2) * (10 ** (-3 * t / (seg * m)))[:, None]
    ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); m = x.mean(1); return np.stack([fftconvolve(m, ir[:, c]) for c in (0, 1)], 1)


def por(dest, y, t):
    a = int(round(t * SR)); c = max(0, -a); a = max(0, a); y = y[c:c + max(0, len(dest) - a)]; dest[a:a + len(y)] += y


def aparar(x, dur=None, sai=.25):
    x = x[:int(dur * SR)].copy() if dur else x.copy(); n = min(int(sai * SR), len(x) // 2)
    if n: x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None] ** 2
    x[:48] *= np.linspace(0, 1, 48)[:, None]; return x


def golpe(g, N, i):
    """devolve (batida, subida) no tempo do vídeo, ainda sem volume final"""
    T = TAM[g['tam']]; t = g['t']; bat = np.zeros((N, 2)); sob = np.zeros((N, 2)); C = [('corpo', 0), ('grave', -1), ('brilho', -10)]
    for papel, ganho in C:
        for s in ([g[papel]] if isinstance(g.get(papel), str) else g.get(papel) or []):
            x = som(s); a = ataque(x); x = aparar(x[max(0, int((a - .03) * SR)):], g.get('dur', T['cauda'] + 1.5), 1); ref = nivel(x).max()
            if papel == 'corpo' and g.get('grave'): x = filtro(x, 'highpass', 70, 2)      # só uma camada manda no subgrave, senão embola
            if papel == 'grave': x = filtro(x, 'lowpass', 160, 2); x = np.repeat(x.mean(1)[:, None], 2, 1)      # subgrave no centro: firme no celular e no carro
            if papel == 'brilho': x = filtro(x, 'highpass', 500, 2)
            por(bat, x * db(ganho + g.get('db_' + papel, 0) - ref), t - min(a, .03))
    if g.get('grave'):      # harmônico do grave: sem isso o golpe some no alto-falante do celular
        h = filtro(np.tanh(3 * bat / (np.abs(bat).max() + 1e-9)), 'bandpass', [140, 900], 2); bat += h * db(nivel(bat).max() - 9 - nivel(h).max())
    a = int(t * SR); c = cauda(filtro(bat[max(0, a - 1500):a + int(.5 * SR)], 'highpass', 110, 2), T['cauda'], i + 7); por(bat, c * db(nivel(bat).max() - 9 + g.get('db_cauda', 0) - nivel(c).max()), t)
    if g.get('subida'):
        x = som(g['subida']); d = g.get('subida_dur', T['subida']); e = nivel(x, .1); p = int((e.argmax() * .01 + .1) * SR); x = x[max(0, p - int(d * SR)):p].copy(); n = len(x); u = np.linspace(0, 1, n)[:, None]
        x *= u ** 1.6; x[-240:] *= np.linspace(1, 0, 240)[:, None]; por(sob, x * db(-nivel(x).max()), t - .03 - n / SR)
    return bat, sob


# ---------------------------------------------------------------- mixagem
def montar(arq, saida):
    import soundfile as sf
    J = json.load(open(arq)); P = os.path.dirname(os.path.abspath(arq)); cam = lambda p: p if os.path.isabs(p) else os.path.join(P, p)
    V = cam(J['video']); dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V], capture_output=True, text=True, check=True).stdout); N = int(dur * SR)
    enc = lambda x: np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
    for e_ in [V] + [cam(x) for x in [J.get('voz')] + [m['arq'] for m in J.get('musica', [])] if x]:
        if os.path.realpath(e_) == os.path.realpath(saida): sys.exit(f'a saída tem o mesmo nome de um arquivo de entrada ({saida}): isso apagaria o original. Use outro nome.')
    tem = lambda p: 'audio' in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout
    vz = cam(J.get('voz') or J['video']); voz = enc(carregar(vz)) if tem(vz) else np.zeros((N, 2)); ev = nivel(voz, .3); VZ = float(np.percentile(ev[ev > ev.max() - 25], 70)) if ev.max() > -50 else -18.      # sem fala: referência fixa
    if J.get('rascunho'): sys.exit('ainda é rascunho: olhe os quadros, ajuste cada som e apague "rascunho"')
    sem_porque = [x['t'] for x in J.get('golpes', []) + J.get('sons', []) if len(str(x.get('porque', ''))) < 6]
    if sem_porque: sys.exit(f'som sem "porque" em {sem_porque}: escreva o motivo ou tire')
    gr = [g['t'] for g in J['golpes'] if g['tam'] == 'grande']
    if len(gr) > max(2, dur / 8): print(f'ATENÇÃO: {len(gr)} golpes grandes em {dur:.0f}s. Se tudo é grande, nada é.')
    # 1) música e camas
    fundo = np.zeros((N, 2))
    for m in J.get('musica', []):
        a, b = m.get('ini', 0), m.get('fim', dur); x = carregar(cam(m['arq']), m.get('de', 0), b - a); L = np.percentile(nivel(x, .3), 70); f = m.get('entra', .02), m.get('sai', .3); k = [max(1, int(q * SR)) for q in f]
        x[:k[0]] *= np.linspace(0, 1, k[0])[:len(x), None]; x[-k[1]:] *= np.linspace(1, 0, k[1])[-len(x):, None]; por(fundo, x * (1 if m.get('como_esta') else db(VZ + m.get('db', -11) - L)), a)      # como_esta: a música já veio no volume certo
    for c in J.get('camas', []):
        x = som(c['som']); n = int((c['fim'] - c['ini']) * SR); q = int(1.0 * SR); L = np.percentile(nivel(x, .3), 70); y = x.copy()
        while len(y) < n and len(x) > 2 * q: w = np.linspace(0, 1, q)[:, None]; y = np.vstack([y[:-q], y[-q:] * np.sqrt(1 - w) + x[:q] * np.sqrt(w), x[q:]])      # emenda sem estalo
        y = y[:n]; e = min(int(c.get('entra', .6) * SR), len(y) // 2); s = min(int(c.get('sai', .6) * SR), len(y) // 2)
        if e: y[:e] *= np.linspace(0, 1, e)[:, None]
        if s: y[-s:] *= np.linspace(1, 0, s)[:, None]
        por(fundo, y * db(VZ + c.get('db', -20) - L), c['ini'])
    # 2) o vazio: a música perde primeiro o grave, depois quase tudo, logo antes do golpe
    g_tudo, g_grave = np.zeros(N), np.zeros(N)
    def buraco(env, a, b, f, solta): 
        t = np.arange(N) / SR; r = min(.12, max(.03, (b - a) / 2)); q = np.clip((t - a) / r, 0, 1) * np.clip((b + solta - t) / solta, 0, 1); np.minimum(env, f * q, out=env)
    for g in J['golpes']:
        T = TAM[g['tam']]; v = g.get('vazio', T['vazio'])
        if v: buraco(g_grave, g['t'] - v * 1.6, g['t'] - .01, -30, .012); buraco(g_tudo, g['t'] - v, g['t'] - .01, g.get('fundo', T['fundo']), .012)
    for s in J.get('vazios', []): buraco(g_grave if s.get('so') == 'grave' else g_tudo, s['ini'], s['fim'], s.get('db', -30), s.get('solta', .05))
    baixo = filtro(fundo, 'lowpass', 150); fundo = (baixo * db(g_grave)[:, None] + (fundo - baixo)) * db(g_tudo)[:, None]
    # 3) golpes e sons soltos
    fx = np.zeros((N, 2))
    G = sorted(J['golpes'], key=lambda g: g['t']); A0 = 4.0      # cada golpe é feito num trecho curto (4 s antes, 9 s depois), em paralelo
    def um(ig): i, g = ig; b, s = golpe(dict(g, t=A0), int((A0 + 9) * SR), i); return b, s
    with cf.ThreadPoolExecutor(4) as ex: feitos = list(ex.map(um, enumerate(G)))
    for g, (bat, sob) in zip(G, feitos):
        T = TAM[g['tam']]; alvo = VZ + T['alvo'] + g.get('db', 0) + J.get('golpes_db', 0); v = g.get('vazio', T['vazio'])
        if v: e = np.zeros(N); buraco(e, g['t'] - v, g['t'] + .3, g.get('fundo', T['fundo']), .3); a = int((g['t'] + .3) * SR); e[a:] = -9; fx *= db(np.minimum(e, 0))[:, None]      # o golpe novo cala a cauda do anterior
        por(fx, bat * db(alvo - nivel(bat).max()) + (sob * db(alvo - 7 + g.get('db_subida', 0) - nivel(sob).max()) if sob.any() else 0), g['t'] - A0)
    for s in J.get('sons', []):
        x = som(s['som']); e = nivel(x, .05); m = s.get('marca', 'ataque'); p = ataque(x) if m == 'ataque' else e.argmax() * .01 + .02 if m == 'pico' else 0
        antes = min(p, s.get('antes', p)); x = aparar(x[int((p - antes) * SR):], s.get('dur'), s.get('sai', .2))
        if s.get('inverte_lados'): x = x[:, ::-1]
        if s.get('pan'): x = x * np.array([min(1, 1 - s['pan']), min(1, 1 + s['pan'])])
        if s.get('sala'): c = cauda(x, s['sala'], 3); x = np.pad(x, ((0, len(c) - len(x)), (0, 0))) + c * db(nivel(x).max() - 10 - nivel(c).max())
        por(fx, x * db(VZ + s.get('db', -12) + J.get('sons_db', 0) - nivel(x).max()), s['t'] - antes)
    fx -= (1 - db(-J.get('escuro', 8))) * filtro(fx, 'highpass', 2200, 1)      # som de cinema é escuro: agudo sobrando é o que soa barato
    # 4) a voz abre espaço só na faixa dela (300 Hz a 5 kHz): o grave e o ar do efeito passam inteiros
    fala = np.interp(np.arange(N) / SR, np.arange(len(ev)) * .01 + .15, np.clip((ev - (VZ - 14)) / 8, 0, 1)); k = int(.12 * SR); fala = np.convolve(fala, np.ones(k) / k, 'same')
    def abre(x, d): m = filtro(x, 'bandpass', [300, 5000], 2); return x - m * ((1 - db(-d)) * fala)[:, None]
    fx = abre(fx, J.get('abre_fx', 6)); fundo = abre(fundo, J.get('abre_fundo', 4))
    # 5) saída: soma, volume de rede social e limitador
    d = os.path.join(P, 'som'); os.makedirs(d, exist_ok=True); mix = voz + fx + fundo; tmp = os.path.join(d, '_mix.wav'); sf.write(tmp, mix, SR, subtype='FLOAT')
    def lufs(p, f=''): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', f + 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
    alvo = J.get('lufs', -14); G = alvo - lufs(tmp); lim = 'alimiter=limit=0.84:attack=3:release=120:level=0:latency=1'; G += alvo - lufs(tmp, f'volume={G}dB,{lim},')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={G:.2f}dB,{lim}', '-ar', str(SR), '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', saida], check=True); os.remove(tmp)
    for n, x in (('efeitos', fx), ('fundo', fundo)): sf.write(os.path.join(d, n + '.wav'), np.clip(x, -1, 1), SR, subtype='PCM_24')
    # 6) prova: mede no MP4 pronto, descontada a voz, contra a referência
    fora = fx + fundo; E = nivel(fora); R = ['# Prova do som', '', f'Voz {VZ:.1f} dB. Saída {lufs(saida):.1f} LUFS.', '', '| Tempo | Golpe | Contra a voz | Salto sobre o que vem antes | Largura | Por quê |', '|---|---|---|---|---|---|']; ruim = 0
    for g in sorted(J['golpes'], key=lambda g: g['t']):
        i = int(g['t'] * 100); pk = E[max(0, i - 5):i + 25].max(); an = np.median(E[max(0, i - 40):max(1, i - 16)]); seg = fora[int(g['t'] * SR):int((g['t'] + 1.2) * SR)]; w = max(largura(filtro(z, 'highpass', 150, 2)) for z in (seg, fx[int(g['t'] * SR):int((g['t'] + 1.2) * SR)])); av = ''
        if g.get('vazio', TAM[g['tam']]['vazio']) and pk - an < {'grande': 8.5, 'medio': 6, 'pequeno': 2}[g['tam']]: av += ' ⚠ sem contraste: aumente o vazio ou baixe o que vem antes'
        if w < -14: av += ' ⚠ estreito'
        ruim += bool(av); R.append(f"| {g['t']:.2f}s | {g['tam']} | {pk - VZ:+.1f} dB | {pk - an:+.1f} dB | {w:.1f} dB{av} | {g['porque']} |")
    mv = filtro(voz, 'bandpass', [1000, 4000]); mf = filtro(fora, 'bandpass', [1000, 4000]); a, b = nivel(mv, .3), nivel(mf, .3); q = (a > np.percentile(a, 50)) & (a > -60); d_ = (a - b)[q] if q.any() else np.array([99.]); cob = 100 * np.mean(d_ < 3)
    R += ['', f'Voz contra todo o resto na faixa da fala (1 a 4 kHz): {np.median(d_):+.1f} dB; coberta em {cob:.0f}% do tempo' + (' ⚠' if cob > 8 else '') + '.', '', '## Sons soltos', ''] + [f"- {s['t']:.2f}s {s['som']}: {s['porque']}" for s in J.get('sons', [])]
    open(os.path.join(d, 'prova.md'), 'w').write('\n'.join(R) + '\n'); print('\n'.join(R[:R.index('## Sons soltos')])); print(f"{'REVER' if ruim or cob > 8 else 'OK'}: {saida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True); s.add_parser('kit')
    a = s.add_parser('buscar'); a.add_argument('q'); a.add_argument('--max', type=int, default=15)
    a = s.add_parser('baixar'); a.add_argument('n', type=int); a.add_argument('--id', required=True); a.add_argument('--funcao', required=True)
    a = s.add_parser('montar'); a.add_argument('json'); a.add_argument('--saida', required=True); a = ap.parse_args()
    if a.c == 'kit':
        K = ler(os.path.join(PRO, 'kit.json'))
        with cf.ThreadPoolExecutor(8) as ex: r = list(ex.map(baixar1, K))
        print(f'{sum(r)} de {len(r)} sons em {CACHE}'); sys.exit(0 if all(r) else 1)
    if a.c == 'buscar': buscar(a.q, a.max)
    if a.c == 'baixar': baixar(a.n, a.id, a.funcao)
    if a.c == 'montar': montar(a.json, a.saida)


if __name__ == '__main__': main()
