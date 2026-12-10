#!/usr/bin/env python3
"""Acha o "melhor ponto viral" de cada música (entrada do drop/refrão = maior subida de energia sustentada).

Uso:
  python3 musica.py <pasta_ou_arquivos...>            → tabela: duração, ponto viral, energia, brilho (agudos)
  python3 musica.py arquivo.mp3 --ouvir 37.5 --saida trecho.mp3   → recorta 20 s a partir do ponto para conferir

No destaques.json use "musica_ini": <ponto> para a música começar cheia nesse ponto no 1º quadro.
O vídeo começa no drop: o ponto é recuado para o tempo forte mais próximo (pico de ataque).
"""
import argparse
import glob
import os
import subprocess
import sys

import numpy as np

SR = 11025


def carregar(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def ponto_viral(a, janela=8.0, passo=0.25):
    n = int(passo * SR)
    rms = np.array([np.sqrt((a[i:i + n] ** 2).mean() + 1e-12) for i in range(0, len(a) - n, n)])
    db = 20 * np.log10(rms + 1e-9)
    k = int(janela / passo)
    melhor, t_m = -99, 0.0
    for i in range(max(k, int(4 / passo)), len(db) - k):   # nunca nos primeiros 4 s
        ganho = db[i:i + k].mean() - db[i - k:i].mean()
        nivel = db[i:i + k].mean() - db.max()                # o trecho depois tem que ser forte
        s = ganho + 0.5 * nivel
        if s > melhor:
            melhor, t_m = s, i * passo
    # recua para o ataque mais forte em ±0,5 s (tempo forte)
    i0, i1 = int(max(0, t_m - 0.5) * SR), int((t_m + 0.5) * SR)
    env = np.abs(np.diff(np.abs(a[i0:i1]))) if i1 > i0 + 10 else np.array([0])
    w = int(0.01 * SR)
    env = np.convolve(env, np.ones(w) / w, "same")
    t_m = (i0 + int(np.argmax(env))) / SR
    pos = a[int(t_m * SR):int((t_m + janela) * SR)]
    nivel = 20 * np.log10(np.sqrt((pos ** 2).mean()) + 1e-9)
    esp = np.abs(np.fft.rfft(pos[:SR * 4])) if len(pos) > SR * 4 else np.array([1.0])
    fr = np.fft.rfftfreq(SR * 4, 1 / SR) if len(pos) > SR * 4 else np.array([0.0])
    brilho = float((esp * fr).sum() / (esp.sum() + 1e-9))
    return t_m, melhor, nivel, brilho


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fontes", nargs="+"); ap.add_argument("--ouvir", type=float); ap.add_argument("--saida")
    a = ap.parse_args()
    if a.ouvir is not None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.ouvir), "-t", "20", "-i", a.fontes[0], a.saida], check=True)
        print("->", a.saida); return
    arqs = []
    for f in a.fontes:
        arqs += sorted(glob.glob(os.path.join(f, "*.mp3")) + glob.glob(os.path.join(f, "*.m4a")) + glob.glob(os.path.join(f, "*.wav"))) if os.path.isdir(f) else [f]
    print(f"{'música':48s} {'dur':>6s} {'ponto':>6s} {'subida':>6s} {'nível':>6s} {'brilho':>6s}")
    for f in arqs:
        x = carregar(f)
        if len(x) < SR * 20:
            continue
        t, s, nv, br = ponto_viral(x)
        print(f"{os.path.basename(f)[:48]:48s} {len(x) / SR:6.0f} {t:6.1f} {s:6.1f} {nv:6.1f} {br:6.0f}")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
