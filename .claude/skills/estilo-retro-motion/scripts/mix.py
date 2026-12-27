"""mix.py voz musica eventos.json dur saida.wav musica_db sfx_db — voz + música audível (ducking leve) + efeitos sintetizados."""
import sys, json, subprocess
import numpy as np
voz, mus, evs, dur, out, mdb, sdb = sys.argv[1:]; dur = float(dur); SR = 48000; N = int(dur * SR); R = np.random.default_rng(3)
def le(p):
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]), np.float32).reshape(-1, 2).copy(); return x
def rms(x):  # RMS só dos trechos com som
    b = np.sqrt((x[:len(x) // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2))); return b[b > b.max() * .1].mean()
v = le(voz); v = np.pad(v, ((0, max(0, N - len(v))), (0, 0)))[:N]; v *= .13 / rms(v)
m = le(mus)
while len(m) < N: m = np.concatenate([m, m])
m = m[:N] * (.13 * 10 ** (float(mdb) / 20) / rms(m[:N]))
env = np.convolve(np.abs(v).max(1)[::480], np.ones(25) / 25, "same"); g = 1 - .22 * np.clip(env / .1, 0, 1); m *= np.interp(np.arange(N), np.arange(len(g)) * 480, g)[:, None]
f = int(.5 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
def ruido(n, lo, hi):
    F = np.fft.rfft(R.normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-((np.log2(np.maximum(q, 1)) - np.log2((lo * hi) ** .5)) / (np.log2(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, n); return x / np.abs(x).max()
def t(d): return np.arange(int(d * SR)) / SR
def vento(d, lo, hi, pico):
    x = t(d); e = np.where(x < pico, (x / pico) ** 2, np.exp(-(x - pico) * 9)); mixr = np.clip(x / d, 0, 1); return e * (ruido(len(x), lo, lo * 4) * (1 - mixr) + ruido(len(x), hi / 4, hi) * mixr) * .75
def som(n):
    if n == "vento": return vento(.5, 250, 5000, .17)
    if n == "gira": return np.concatenate([vento(.34, 500, 7000, .15), np.zeros(0)])
    if n == "desliza": return vento(.6, 180, 2500, .25) * .9
    if n == "impacto": x = t(.55); return np.sin(2 * np.pi * (48 * x + 9 * (1 - np.exp(-x * 25)))) * np.exp(-x * 8) + ruido(len(x), 800, 4000) * np.exp(-x * 60) * .5
    if n == "clique": x = t(.12); return ruido(len(x), 1500, 7000) * (np.exp(-x * 90) + .7 * np.exp(-np.abs(x - .055) * 260))
    if n == "cacos": x = t(.4); e = np.zeros(len(x)); [e.__iadd__(np.where(x >= a, np.exp(-(x - a) * 130), 0) * R.uniform(.3, .8)) for a in np.sort(R.uniform(0, .3, 9))]; return ruido(len(x), 900, 6000) * e * .6
    if n == "fogo": x = t(1.8); e = np.minimum(x / .12, 1) * np.exp(-x * 1.5); return (ruido(len(x), 80, 900) + ruido(len(x), 1500, 7000) * (R.random(len(x) // 600 + 1) > .8).repeat(600)[:len(x)] * .5) * e * .8
    if n == "lapis": x = t(.6); return ruido(len(x), 1800, 6500) * np.abs(np.sin(x * 21)) * np.minimum(1, (.6 - x) * 9) * .3
    if n == "tecla": x = t(.06); return ruido(len(x), 1200, 6000) * np.exp(-x * 110) * R.uniform(.5, .8)
    x = t(.11); return np.sin(2 * np.pi * (420 * x + 900 * x * x)) * np.exp(-x * 42) * .6  # pop
s = np.zeros((N, 2)); G = 10 ** (float(sdb) / 20) * .55
for e in json.load(open(evs)):
    x = som(e["som"]) * G * e["vol"]; i = max(0, int(e["t"] * SR)); x = x[:max(0, N - i)]; p = R.uniform(-.25, .25); s[i:i + len(x), 0] += x * (1 - p); s[i:i + len(x), 1] += x * (1 + p)
x = v + m + s
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", str(SR), out], input=x.astype(np.float32).tobytes(), check=True)
