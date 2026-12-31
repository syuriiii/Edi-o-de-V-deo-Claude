#!/usr/bin/env python3
"""Triagem dos takes: mede nitidez, tremida e luz por segundo, acha os melhores trechos e faz a folha para o olho humano.
Uso: python3 triagem.py PASTA_DOS_TAKES --saida PROJ/triagem   -> triagem.json, triagem.md, pagNN.jpg (8 takes por folha)
A folha existe porque crianca, bebe, coco no nariz, celular na mao e cara estranha NAO se medem: olhe todas."""
import argparse, glob, json, os, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np

def quadros(f, fps=4, h=360):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-an', '-vf', f'fps={fps},scale=-2:{h}', '-f', 'image2pipe', '-c:v', 'bmp', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    b = p.stdout.read(); i = 0
    while i + 6 < len(b):
        n = int.from_bytes(b[i + 2:i + 6], 'little'); yield cv2.imdecode(np.frombuffer(b[i:i + n], np.uint8), 1); i += n

def um(f):
    q = list(quadros(f))
    if not q: return dict(arq=f, erro='nao abriu')
    g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in q]
    nit = [float(cv2.Laplacian(x, cv2.CV_32F).std()) for x in g]; luz = [float(x.mean()) for x in g]
    trem = [0.] + [float(np.hypot(*cv2.phaseCorrelate(np.float32(a), np.float32(b))[0])) for a, b in zip(g, g[1:])]
    nota = np.array(nit) / (np.median(nit) + 1e-6) - np.array(trem) / 25 - np.array([max(0, 45 - l) / 40 + max(0, l - 205) / 40 for l in luz])
    jan = 6; m = np.convolve(nota, np.ones(jan) / jan, 'valid') if len(nota) >= jan else nota; bons = []
    for i in np.argsort(-m):
        t = i / 4
        if all(abs(t - b) >= 1.5 for b in bons): bons.append(round(float(t), 2))
        if len(bons) == 4: break
    n = 8; r = []
    for k in range(n):
        i = min(len(q) - 1, int(len(q) * (k + .5) / n)); x = q[i].copy(); x = cv2.resize(x, (int(x.shape[1] * 300 / x.shape[0]), 300)); cv2.putText(x, f'{i / 4:.1f}', (4, 22), 0, .65, (0, 255, 255), 2); r.append(x)
    r = np.hstack(r); cv2.putText(r, os.path.basename(f), (4, 292), 0, .6, (0, 255, 0), 2)
    return dict(arq=f, dur=len(q) / 4, nitidez=round(float(np.median(nit)), 1), tremida=round(float(np.median(trem)), 1), luz=round(float(np.mean(luz))), melhores=sorted(bons), _t=r)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('pasta'); a.add_argument('--saida', required=True); a = a.parse_args(); os.makedirs(a.saida, exist_ok=True)
    F = sorted(f for f in glob.glob(a.pasta + '/**/*', recursive=True) if f.lower().endswith(('.mp4', '.mov', '.m4v')))
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(um, F))
    T = [r.pop('_t') for r in R if '_t' in r]; w = max(t.shape[1] for t in T)
    for k in range(0, len(T), 8): cv2.imwrite(f'{a.saida}/pag{k // 8:02d}.jpg', np.vstack([np.pad(t, ((0, 6), (0, w - t.shape[1]), (0, 0))) for t in T[k:k + 8]]))
    json.dump(R, open(a.saida + '/triagem.json', 'w'), ensure_ascii=False, indent=1)
    with open(a.saida + '/triagem.md', 'w') as o:
        o.write('| take | dur | nitidez | tremida | luz | melhores trechos (s) |\n|---|---|---|---|---|---|\n')
        for r in R: o.write(f"| {os.path.relpath(r['arq'], a.pasta)} | {r.get('dur', '-')} | {r.get('nitidez', r.get('erro'))} | {r.get('tremida', '-')} | {r.get('luz', '-')} | {r.get('melhores', '-')} |\n")
    print(len(R), 'takes;', (len(T) + 7) // 8, 'folhas em', a.saida)
