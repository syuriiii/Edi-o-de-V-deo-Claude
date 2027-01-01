#!/usr/bin/env python3
"""Cama de som contínua (modo cinema): o som do LUGAR costura as cenas, em vez de efeito solto em palavra.

  cama.py montar --projeto P --voz som/voz.wav --musica som/musica.wav --video mudo.mp4 --saida final.mp4 [--lufs -16]
  cama.py conferir --projeto P --voz som/voz.wav          só a conferência (não mixa o vídeo)

Lê P/som/cama.json (modelo em exemplos/cama_vigilia.json) e grava P/som/cama.wav e P/som/cama.md.
ambientes: som do lugar. Entra ANTES da imagem (J-cut) e sai DEPOIS (L-cut); "abafado" = ouvido atrás de parede/vidro.
acoes:     só o que se VÊ acontecer ("na_tela" é obrigatório). O pico cai em "t".
subidas:   a própria música, ao contrário, chegando na virada: não soa colada porque está no tom da faixa.
db = nível contra a voz (0 = igual à voz)."""
import argparse, json, os, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.join(AQUI, '..', 'biblioteca')
db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12) if len(x) else -120.0


def ler(arq, af=None):
    c = ['ffmpeg', '-v', 'error', '-i', arq] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    y = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    if not len(y): sys.exit(f'som vazio: {arq}')
    return y.copy()


def perto(b, n=SR // 20):
    c = np.concatenate([[0], np.cumsum(b)]); i = np.arange(len(b)); return c[np.minimum(i + n, len(b))] > c[np.maximum(i - n, 0)]


def achar(P, nome):
    """id da biblioteca, id baixado (P/som/baixados.json) ou caminho."""
    for f in (nome, os.path.join(P, nome)):
        if os.path.isfile(f): return f
    for j, base in ((os.path.join(P, 'som', 'baixados.json'), P), (os.path.join(BIB, 'biblioteca.json'), BIB)):
        if not os.path.exists(j): continue
        for x in json.load(open(j)):
            if x['id'] == nome:
                f = x.get('caminho') or x['arquivo']
                return f if os.path.isabs(f) else os.path.join(base, f)
    d = os.path.join(P, 'som', 'baixados')                                                                     # baixado do índice, mesmo fora do json
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if os.path.splitext(f)[0] == nome.replace('cc0_', ''): return os.path.join(d, f)
    sys.exit(f'não achei o som "{nome}"')


def trecho_firme(y, n):
    """o pedaço mais constante do ambiente: evita buzina, latido ou batida no meio, que viram "som do nada"."""
    if len(y) <= n:
        x = int(min(.5 * SR, len(y) / 3)); r = np.linspace(0, 1, x)[:, None]
        while len(y) < n: y = np.vstack([y[:-x], y[-x:] * np.sqrt(1 - r) + y[:x] * np.sqrt(r), y[x:]])   # emenda cruzada
        return y[:n]
    h = SR // 10; e = np.array([db(y[i:i + h]) for i in range(0, len(y) - h, h)]); k = max(1, n // h)
    c = [(e[i:i + k].std() + .35 * (e[i:i + k].max() - np.median(e[i:i + k])) + (9 if np.median(e[i:i + k]) < np.median(e) - 8 else 0), i) for i in range(0, max(1, len(e) - k), 2)]
    i = min(c)[1] * h
    return y[i:i + n]


def sala(y, tipo):
    """todo som passa pelo mesmo espaço da cena: é o que cola o efeito na imagem."""
    if tipo == 'seco': return y
    t, wet, corte = dict(quarto=(.35, .22, 5000), aberto=(1.1, .16, 3500), grande=(2.4, .35, 4200)).get(tipo, (.35, .2, 5000))
    n = int(t * SR); g = np.random.default_rng(7); ir = g.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    F = np.fft.rfft(ir, axis=0); f = np.fft.rfftfreq(n, 1 / SR); ir = np.fft.irfft(F / (1 + (f / corte) ** 4)[:, None], n, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    N = len(y) + n; m = np.fft.irfft(np.fft.rfft(y, N, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0); m[:len(y)] += y / wet
    return m * wet


def curva(n, e, s):
    g = np.ones(n); a, b = min(n, int(e * SR)), min(n, int(s * SR))
    if a: g[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: g[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return g[:, None]


def construir(P, C, voz, musica):
    N = len(voz); fala = perto(np.abs(voz).max(1) > .02); ref = db(voz[fala])
    amb, ac = np.zeros((N, 2)), np.zeros((N, 2)); erros = []
    def por(alvo, y, a):
        a = int(a); y = y[max(0, -a):]; a = max(0, a); y = y[:max(0, N - a)]; alvo[a:a + len(y)] += y
    for x in C.get('ambientes', []):
        af = [f"highpass=f={x.get('grave', 70)}"] + ([f"lowpass=f={x['abafado']}"] * 2 if x.get('abafado') else [])
        n = int((x['fim'] - x['ini']) * SR); y = trecho_firme(ler(achar(P, x['som']), ','.join(af)), n)
        y = y * 10 ** ((ref + x['db'] - db(y)) / 20)
        teto = 10 ** ((ref + x['db'] + 9) / 20); y = np.tanh(y / teto / 1.6) * teto * 1.6                                   # segura pico solto
        por(amb, y * curva(n, x.get('entra', .4), x.get('sai', .5)), x['ini'] * SR)
        if not x.get('porque'): erros.append(f"ambiente {x['som']} sem porquê")
    for x in C.get('acoes', []):
        if not x.get('na_tela'): erros.append(f"{x['t']}s {x['som']}: não diz o que acontece NA TELA. Som sem ação visível = som do nada"); continue
        f = [f"lowpass=f={x['abafado']}"] * 2 if x.get('abafado') else None
        y = ler(achar(P, x['som']), ','.join(f) if f else None); y = y[int(x.get('de', 0) * SR):]
        if x.get('dur'): y = y[:int(x['dur'] * SR)]
        y = y * curva(len(y), x.get('entra', .004), x.get('sai', min(.25, len(y) / SR / 2)))
        h = SR // 10; e = [db(y[i:i + h]) for i in range(0, max(1, len(y) - h), h // 2)]
        y = y * 10 ** ((ref + x['db'] - max(e)) / 20); p = 0 if x.get('marca') == 'inicio' else np.abs(y).max(1).argmax()
        por(ac, sala(y, x.get('sala', 'quarto')), x['t'] * SR - p)
    for x in C.get('subidas', []):
        a, d = int(x['t'] * SR), int(x['dur'] * SR); y = sala(musica[a:a + d], 'grande')[:d][::-1]
        y = y * (np.linspace(0, 1, len(y)) ** x.get('curva', 2.2))[:, None]; q = y[-SR // 4:]
        por(ac, y * 10 ** ((ref + x['db'] - db(q)) / 20) * curva(len(y), 0, .03), a - len(y))
    return amb, ac, ref, fala, erros


def conferir(C, voz, musica, amb, ac, ref, fala, erros):
    N = len(voz); T = N / SR; fx = amb + ac; L = []; h = SR // 25
    def dados(y): return np.array([db(y[i:i + h]) for i in range(0, N - h, h)])
    E = dados(fx); vis = [(x['t'], x.get('dur', 1)) for x in C.get('acoes', [])] + [(x['t'], 0) for x in C.get('subidas', [])]
    # 1. som do nada: subida brusca sem ação na tela por perto
    for i in range(10, len(E) - 2):
        t = i * h / SR; sobe = E[i:i + 2].mean() - np.median(E[i - 10:i])
        if sobe > 10 and E[i] > ref - 24 and not any(a - .5 <= t <= a + d + .3 for a, d in vis): L.append((t, f'SOM DO NADA: sobe {sobe:.0f} dB sem ação na tela'))
    # 2. buraco: nem lugar nem música
    G = dados(fx + musica)
    for i in range(len(G)):
        if G[i] < ref - 42 and i * h / SR < T - 1 and not any(a <= i * h / SR <= b for a, b in C.get('silencios', [])): L.append((i * h / SR, 'BURACO: nem ambiente nem música'))
    # 3. troca seca: um lugar acaba e o próximo só começa depois
    A = sorted(C.get('ambientes', []), key=lambda x: x['ini']); fim = 0
    for x in A:
        if x['ini'] > fim + .05: L.append((x['ini'], f"TROCA SECA: {x['ini'] - fim:.1f} s sem lugar antes de {x['som']}"))
        fim = max(fim, x['fim'])
    # 4. corte e som no mesmo quadro o tempo todo = montagem de efeito, não cinema
    for t in C.get('cortes', []):
        if any(abs(x['ini'] - t) < .04 for x in A): L.append((t, 'AMBIENTE ENTRA COLADO NO CORTE: adiante 0,2 a 0,4 s (J-cut)'))
    # 5. voz
    mg = db(voz[fala]) - db((fx + musica)[fala])
    if mg < 8: L.append((0, f'VOZ COBERTA: só {mg:.1f} dB acima do resto (mínimo 8)'))
    fora = []
    for t, m in L:
        if not fora or t - fora[-1][0] > .4 or m[:8] != fora[-1][1][:8]: fora.append((t, m))
    return [(0, e) for e in erros] + fora, mg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('c', choices=['montar', 'conferir']); ap.add_argument('--projeto', default='.'); ap.add_argument('--voz', required=True)
    ap.add_argument('--musica'); ap.add_argument('--video'); ap.add_argument('--saida'); ap.add_argument('--lufs', type=float, default=-16)
    a = ap.parse_args(); P = os.path.abspath(a.projeto); j = lambda f: f if os.path.isabs(f) else os.path.join(P, f)
    C = json.load(open(j('som/cama.json'))); voz = ler(j(a.voz)); m = ler(j(a.musica)) if a.musica else np.zeros_like(voz)
    m = np.vstack([m, np.zeros((max(0, len(voz) - len(m)), 2))])[:len(voz)]
    amb, ac, ref, fala, er = construir(P, C, voz, m); prob, mg = conferir(C, voz, m, amb, ac, ref, fala, er)
    sf.write(j('som/cama.wav'), amb + ac, SR, subtype='FLOAT')
    R = [f'# Cama de som\nVoz {mg:.1f} dB acima do resto · {len(C.get("ambientes", []))} ambientes · {len(C.get("acoes", []))} ações · {len(prob)} problema(s)\n']
    R += [f'- ⚠ {t:.2f}s {x}' for t, x in prob] + ['\n| tempo | som | nível | porquê |\n|---|---|---|---|']
    R += [f"| {x['ini']:.2f}–{x['fim']:.2f} | {x['som']}{' (abafado)' if x.get('abafado') else ''} | {x['db']} | {x.get('porque', '')} |" for x in C.get('ambientes', [])]
    R += [f"| {x['t']:.2f} | {x['som']} | {x['db']} | NA TELA: {x.get('na_tela', '')} |" for x in C.get('acoes', [])]
    open(j('som/cama.md'), 'w').write('\n'.join(R) + '\n'); print('\n'.join(R[:1 + len(prob)]))
    if a.c == 'montar':
        t = j('som/_mix.wav'); sf.write(t, voz + m + amb + ac, SR, subtype='FLOAT')
        e = subprocess.run(['ffmpeg', '-nostats', '-i', t, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        I = float(e.rsplit('I:', 1)[1].split('LUFS')[0]); g = a.lufs - I
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', j(a.video), '-i', t, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=4:release=80:asc=1:latency=1',
                        '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', j(a.saida)], check=True); os.remove(t); print('mix', round(I, 1), '->', a.lufs, 'LUFS', a.saida)
    sys.exit(1 if prob and a.c == 'conferir' else 0)


if __name__ == '__main__': main()
