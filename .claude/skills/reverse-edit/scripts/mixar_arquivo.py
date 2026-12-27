#!/usr/bin/env python3
"""Mixagem do estilo arquivo-ensaio, sem renderizar o vídeo de novo.
   mixar_arquivo.py video.mp4 roteiro.json pasta_public saida.mp4 [--alvo 12]
Voz na frente do resto por ~alvo dB (medido só onde há fala), música com ducking leve, -14 LUFS, pico <= -1,5 dBTP."""
import json, re, subprocess as sp, sys
import numpy as np
SR = 48000
def ler(src, ss=0, t=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src] + (["-t", str(t)] if t else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(sp.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def soma(b, x, at, g=1.0):
    i = int(at * SR); n = min(len(x), len(b) - i)
    if n > 0: b[i:i + n] += x[:n] * g
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12)
a = sys.argv[1:]; alvo = 12.0
if "--alvo" in a: k = a.index("--alvo"); alvo = float(a[k + 1]); del a[k:k + 2]
video, rot, pub, saida = a
R = json.load(open(rot)); R = R.get("roteiro", R); N = int(R["dur"] * SR); z = lambda: np.zeros((N, 2))
voz, mus, fx = z(), z(), z()
soma(voz, ler(f"{pub}/{R['audio']}"), 0, R.get("audioVol", 1))
if R.get("musica"): soma(mus, ler(f"{pub}/{R['musica']}", R.get("musicaIni", 0), R["dur"]), 0)
cache = {}
for s in R.get("sfx", []):
    x = cache.setdefault(s["src"], None)
    if x is None: x = cache[s["src"]] = ler(f"{pub}/{s['src']}")
    soma(fx, x, max(0, s["at"]), s.get("vol", .5))
# envelope da voz (janelas de 20 ms) -> onde há fala e quanto a música abaixa
w = SR // 50; e = np.sqrt(np.array([np.mean(voz[i:i + w] ** 2) for i in range(0, N, w)]))
fala = e > np.percentile(e, 95) * .1
d = np.convolve(fala.astype(float), np.ones(15) / 15, "same")
duck = np.interp(np.arange(N), np.arange(len(e)) * w + w / 2, 10 ** (-3.5 * d / 20))[:, None]
sai = np.clip((N - np.arange(N)) / (.6 * SR), 0, 1)[:, None]
mus = mus * duck * sai; m = np.repeat(fala, w)[:N]; vdb = db(voz[m])
if R.get("musica"): mus *= 10 ** ((vdb - alvo - 1 - db(mus[m])) / 20)
exc = db(fx[m]) - (vdb - alvo - 5)       # efeitos: no máximo ~5 dB abaixo do "resto"
if exc > 0: fx *= 10 ** (-exc / 20)
print(f"voz acima da música: {vdb - db(mus[m]):.1f} dB | acima de música+efeitos: {vdb - db((mus + fx)[m]):.1f} dB")
tmp = saida + ".wav"
def grava(x):
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", tmp], input=x.astype(np.float32).tobytes(), check=True)
def mede(f):
    r = sp.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return tuple(float(re.search(k + r'" : "([^"]+)', r)[1]) for k in ("input_i", "input_tp"))
grava(voz + mus + fx); g = -14 - mede(tmp)[0]
for _ in range(3):
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
            f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.8:level=0:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", saida], check=True)
    i, tp = mede(saida)
    if abs(i + 14) < .3: break
    g += -14 - i
print(f"final: {i} LUFS, pico {tp} dBTP"); sp.run(["rm", tmp])
