#!/usr/bin/env python3
"""Mixagem final: voz + música + efeitos (eventos.json) sobre imagem.mp4.
uso: mixar.py <projeto> --musica musica.mp3 [--abaixo 11] [--duck 3] [--inicio-musica 0] [--saida final.mp4]
--abaixo = quantos LU a música fica abaixo da voz (menor = mais alta)."""
import argparse, json, os, re, subprocess
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--musica"); ap.add_argument("--abaixo", type=float, default=11)
ap.add_argument("--duck", type=float, default=3); ap.add_argument("--inicio-musica", type=float, default=0); ap.add_argument("--efeitos", type=float, default=1.0); ap.add_argument("--saida", default="final.mp4")
a = ap.parse_args(); P = os.path.expanduser(a.projeto); SR = 48000; SONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sons")
def ler(f, ss=0):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def ff(args, x): return subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *args], input=x.astype(np.float32).tobytes(), capture_output=True)
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ff(["-af", "ebur128", "-f", "null", "-"], x).stderr.decode())[-1])
ev = json.load(open(f"{P}/eventos.json")); N = int(ev["duracao"] * SR); db = lambda d: 10 ** (d / 20)
def encaixa(x): y = np.zeros((N, 2), np.float32); n = min(N, len(x)); y[:n] = x[:n]; return y
voz = ler(f"{P}/voz.wav"); voz = encaixa(voz * db(-16 - lufs(voz)))
# envelope da voz (para o ducking)
h = 480; e = np.sqrt((voz[:N // h * h].reshape(-1, h * 2) ** 2).mean(1)); g = np.zeros_like(e); s = 0.
for i, v in enumerate(e > .012): s += ((1. if v else 0.) - s) * (.25 if v else .04); g[i] = s
duck = np.interp(np.arange(N), np.arange(len(g)) * h, g)
mus = np.zeros((N, 2), np.float32); voz_l = lufs(voz)
if a.musica:
    m = ler(a.musica if os.path.isabs(a.musica) else f"{P}/{a.musica}", a.inicio_musica)
    if len(m) < N: x = SR // 2; r = np.linspace(0, 1, x)[:, None]
    while len(m) < N: m = np.concatenate([m[:-x], m[-x:] * (1 - r) + m[:x] * r, m[x:]])
    m = m[:N]; m = m * db(voz_l - a.abaixo + a.duck * .8 - lufs(m)); m *= db(-a.duck * duck)[:, None]
    f = int(.9 * SR); m[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]; mus = m
# efeitos: 3 são gerados aqui, o resto vem de sons/
def env(d, k): t = np.arange(int(d * SR)) / SR; return t, np.exp(-t * k)
R = np.random.default_rng(7)
def est(x): return np.repeat(x[:, None], 2, 1).astype(np.float32)
t, q = env(.05, 130); tecla = est((R.standard_normal(len(t)) * .5 + np.sin(2 * np.pi * 1900 * t) * .4) * q)
t, q = env(.09, 60); tique = est(np.sin(2 * np.pi * 2300 * t) * q)
t, q = env(.06, 90); clique = est((np.sin(2 * np.pi * 1200 * t) + .4 * R.standard_normal(len(t))) * q)
nivel = {"baque": .42, "tecla": .10, "tique": .13, "clique": .13, "pop": .34, "click": .30, "ding": .22, "whoosh_ui": .28, "swoosh_quick": .26}
t, q = env(.32, 16); baque = est((np.sin(2 * np.pi * (52 * t + 2.2 * (1 - np.exp(-t * 28)))) + .25 * np.convolve(R.standard_normal(len(t)), np.ones(24) / 24, "same")) * q)
bib = {"baque": baque, "tecla": tecla, "tique": tique, "clique": clique}; fx = np.zeros((N + SR * 4, 2), np.float32); falta = set(); ult = {}
for k in sorted(ev["sons"], key=lambda k: k["t"]):
    n = k["nome"]
    if k["t"] - ult.get(n, -9) < .03: continue
    ult[n] = k["t"]
    if n not in bib:
        f = os.path.join(SONS, n + ".mp3")
        if not os.path.exists(f): falta.add(n); continue
        x = ler(f); ac = np.flatnonzero(np.abs(x).max(1) > .02 * np.abs(x).max()); bib[n] = x[ac[0]:][:int(1.6 * SR)]
    x = bib[n]; x = x / np.abs(x).max() * nivel.get(n, .28) * k["vol"] * a.efeitos; i = int(k["t"] * SR); fx[i:i + len(x)] += x[:max(0, len(fx) - i)]
fx = fx[:N]; mix = voz + mus + fx; mix *= db(-14.3 - lufs(mix))
W = f"{P}/mix.wav"; ff(["-y", "-af", "alimiter=limit=0.84:attack=2:release=60:level=0", "-c:a", "pcm_s16le", W], mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/imagem.mp4", "-i", W, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{P}/{a.saida}"], check=True)
fala = duck > .7; r = lambda x: 20 * np.log10(np.sqrt((x[fala] ** 2).mean()) + 1e-9)
print(f"final {lufs(ler(W)):.1f} LUFS | música {r(voz) - r(mus):.1f} dB abaixo da voz durante a fala | {len(ev['sons'])} efeitos" + (f" | FALTAM sons: {falta}" if falta else ""))
