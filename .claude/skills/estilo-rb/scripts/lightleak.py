#!/usr/bin/env python3
"""Gera a trilha de transições "light leak quente" (clarão laranja/rosa/amarelo com raios
verticais), como no vídeo de referência, para aplicar com blend=screen.

Uso:
  python3 lightleak.py --tempos 1.71,14.73,22.08 --duracao 33.5 --saida trabalho/leak.mp4 [--dur-leak 0.6]

Cada tempo é o instante do corte. O clarão começa 45% antes do corte e termina depois dele,
com o pico (tela quase toda tomada pela luz quente) exatamente no corte, escondendo a troca de cena.
"""
import argparse
import subprocess

import numpy as np

W, H = 540, 960          # gerado em meia resolução (é luz difusa) e ampliado no render
FPS = 30


def quadro(p, rng_seed):
    rng = np.random.default_rng(rng_seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    xn, yn = x / W, y / H
    env = np.sin(np.pi * p) ** 1.3                      # sobe e desce
    img = np.zeros((H, W, 3), np.float32)
    cores = np.array([[255, 150, 50], [255, 95, 150], [255, 215, 110], [255, 180, 120]], np.float32) / 255
    # manchas grandes que atravessam a tela da esquerda para a direita
    for k in range(4):
        cx = -0.4 + 1.8 * p + rng.uniform(-0.3, 0.3)
        cy = rng.uniform(0.1, 0.9)
        r = rng.uniform(0.35, 0.6)
        d = ((xn - cx) / r) ** 2 + ((yn - cy) / (r * 1.6)) ** 2
        img += np.exp(-d)[..., None] * cores[k] * 0.6
    # raios verticais finos e brilhantes
    for k in range(3):
        sx = rng.uniform(0.1, 0.9) + (p - 0.5) * rng.uniform(-0.5, 0.5)
        lw = rng.uniform(0.006, 0.02)
        raio = np.exp(-((xn - sx) / lw) ** 2) * (0.6 + 0.4 * np.sin(yn * 9 + k))
        img += raio[..., None] * np.array([1.0, 0.9, 0.7]) * 0.9
    # lavagem quente no pico
    img += np.array([1.0, 0.55, 0.18]) * max(0, env - 0.3) * 0.85
    img *= env
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tempos", required=True)
    ap.add_argument("--duracao", type=float, required=True)
    ap.add_argument("--dur-leak", type=float, default=0.6)
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    tempos = [float(t) for t in a.tempos.split(",") if t]
    n = int(round(a.duracao * FPS)) + 1
    preto = np.zeros((H, W, 3), np.uint8).tobytes()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                          a.saida], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        f = None
        for k, tc in enumerate(tempos):
            ini = tc - a.dur_leak * 0.45
            if ini <= t < ini + a.dur_leak:
                f = quadro((t - ini) / a.dur_leak, k * 7 + 3)
                break
        p.stdin.write(f.tobytes() if f is not None else preto)
    p.stdin.close()
    p.wait()
    print("leak:", a.saida)


if __name__ == "__main__":
    main()
