#!/usr/bin/env python3
"""Gera a biblioteca de efeitos sonoros dos destaques (sintetizados, estéreo 48 kHz, -1 dBFS de pico).

Clima: spa / premium — suave, aéreo, nada agressivo. Cada som casa com uma fase da animação:
  sobe_1..3     swoosh curto e aéreo (linha de cima subindo)
  impacto_1..3  "tum" grave e macio + transiente de ar (letras grandes assentando)
  brilho_1..3   cintilado leve (brilho do impacto)
  sai_1..2      swoosh reverso baixinho (saída)
Variações (1, 2, 3) para não repetir o mesmo som em todo destaque.

Uso: python3 gerar_sfx.py            (grava em assets/sons/ como .mp3, os arquivos usados pelo legendar.py)
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons")
os.makedirs(OUT, exist_ok=True)


def salvar(nome, x):
    x = np.asarray(x, np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x / (np.abs(x).max() + 1e-9) * 0.89  # -1 dBFS
    tmp = os.path.join(OUT, nome + ".tmp.wav")
    with wave.open(tmp, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(OUT, nome + ".mp3")], check=True)
    os.remove(tmp)


def reverb(x, dur=0.9, mix=0.22, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir_l = rng.normal(0, 1, n) * np.exp(-t * 6.5)
    ir_r = rng.normal(0, 1, n) * np.exp(-t * 6.5)
    lp = butter(2, 6000, "low", fs=SR, output="sos")
    ir_l, ir_r = sosfilt(lp, ir_l), sosfilt(lp, ir_r)
    ir_l /= np.abs(ir_l).sum() ** 0.5 * 8; ir_r /= np.abs(ir_r).sum() ** 0.5 * 8
    xm = x if x.ndim == 1 else x.mean(1)
    wl = fftconvolve(xm, ir_l)[: len(xm) + n]
    wr = fftconvolve(xm, ir_r)[: len(xm) + n]
    dry = np.pad(x if x.ndim == 2 else np.stack([x, x], 1), ((0, n), (0, 0)))
    wet = np.zeros_like(dry)
    w = np.stack([wl, wr], 1)[: len(dry)]
    wet[: len(w)] = w
    return dry * (1 - mix) + wet * mix * 6


def swoosh(dur, f0, f1, seed, reverso=False, ar=0.6):
    """ruído filtrado com banda varrendo f0→f1 + leve pan estéreo."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    ruido = rng.normal(0, 1, n)
    out = np.zeros(n)
    blocos = 64
    tam = n // blocos
    for b in range(blocos):
        p = b / (blocos - 1)
        fc = f0 * (f1 / f0) ** p
        sos = butter(2, [max(80, fc * 0.55), min(SR / 2 - 100, fc * 1.8)], "band", fs=SR, output="sos")
        seg = ruido[b * tam:(b + 1) * tam if b < blocos - 1 else n]
        out[b * tam:b * tam + len(seg)] = sosfilt(sos, seg)
    t = np.linspace(0, 1, n)
    env = (np.sin(np.pi * t ** ar)) ** 2
    out *= env
    if reverso:
        out = out[::-1]
    pan = 0.5 + 0.35 * (t - 0.5) * (1 if seed % 2 else -1)
    st = np.stack([out * np.sqrt(1 - pan), out * np.sqrt(pan)], 1)
    return reverb(st, 0.6, 0.18, seed)


def impacto(seed, grave=58, dur=0.55):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = grave * (1 + 1.4 * np.exp(-t * 28))           # pitch cai rápido (tum)
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    corpo += 0.25 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.exp(-t * 14)
    ar = sosfilt(butter(2, [900, 5000], "band", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 45) * 0.35
    x = corpo + ar
    x[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    x = np.tanh(x * 1.3)
    return reverb(x, 0.8, 0.16, seed)


def brilho(seed, dur=0.9):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    notas = rng.choice([2093, 2349, 2637, 3136, 3520, 4186, 4699], 6, replace=False)
    for k, fr in enumerate(sorted(notas)):
        atraso = k * 0.035 + rng.random() * 0.01
        tt = np.clip(t - atraso, 0, None)
        env = (t >= atraso) * np.exp(-tt * (6 + rng.random() * 3)) * (1 - np.exp(-tt * 400))
        s = np.sin(2 * np.pi * fr * tt + rng.random() * 6) * env * (0.7 ** k)
        pan = rng.random()
        x[:, 0] += s * np.sqrt(1 - pan); x[:, 1] += s * np.sqrt(pan)
    ar = sosfilt(butter(2, 7000, "high", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 10) * 0.05
    x += np.stack([ar, ar], 1)
    return reverb(x, 1.0, 0.3, seed)


for i, (f0, f1, d) in enumerate([(500, 3200, 0.42), (380, 2600, 0.48), (650, 4200, 0.36)], 1):
    salvar(f"sobe_{i}", swoosh(d, f0, f1, seed=10 + i, ar=0.55))
for i, (g, d) in enumerate([(58, 0.55), (52, 0.6), (64, 0.5)], 1):
    salvar(f"impacto_{i}", impacto(20 + i, g, d))
for i in range(1, 4):
    salvar(f"brilho_{i}", brilho(30 + i))
for i, (f0, f1) in enumerate([(2800, 600), (3400, 800)], 1):
    salvar(f"sai_{i}", swoosh(0.38, f0, f1, seed=40 + i, ar=1.6))
print("ok:", sorted(os.listdir(OUT)))
