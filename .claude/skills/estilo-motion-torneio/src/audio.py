"""
Design sonoro 100% sintetizado (sem samples externos): drone subgrave, riser, whooshes,
impactos secos, ticks das letras, brilho dourado, batida instrumental 120 bpm e pad.
Cada evento da cena e posicionado no tempo exato do quadro correspondente.
"""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
rng = np.random.default_rng(2024)

def env_ad(n, a, d, sr=SR):
    t = np.arange(n) / sr
    e = np.where(t < a, t / max(a, 1e-4), np.exp(-(t - a) / max(d, 1e-4)))
    return e.astype(np.float32)

def sweep_sine(dur, f0, f1, curve='exp'):
    n = int(dur * SR); t = np.arange(n) / SR
    if curve == 'exp': f = f0 * (f1 / f0) ** (t / dur)
    else: f = f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32)

def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos'); return sosfilt(sos, x).astype(np.float32)
def lp(x, f, order=2):
    sos = butter(order, f, btype='low', fs=SR, output='sos'); return sosfilt(sos, x).astype(np.float32)
def hp(x, f, order=2):
    sos = butter(order, f, btype='high', fs=SR, output='sos'); return sosfilt(sos, x).astype(np.float32)

def noise(dur): return rng.standard_normal(int(dur * SR)).astype(np.float32)

def swept_noise(dur, f0, f1, q=0.6, chunks=48):
    """ruido filtrado com banda que varre (whoosh)"""
    x = noise(dur); n = len(x); out = np.zeros(n, np.float32)
    edges = np.linspace(0, n, chunks + 1).astype(int)
    win = 2048
    for i in range(chunks):
        a, b = edges[i], edges[i + 1]
        fc = f0 * (f1 / f0) ** (i / (chunks - 1))
        lo, hi = max(30, fc * (1 - q / 2)), min(SR / 2 - 100, fc * (1 + q / 2))
        seg = x[max(0, a - win):min(n, b + win)]
        y = bp(seg, lo, hi)
        out[a:b] = y[a - max(0, a - win):a - max(0, a - win) + (b - a)]
    return out / (np.abs(out).max() + 1e-6)

# ------------------------------------------------------------- sons
def s_kick(k=1.0):
    body = sweep_sine(0.45, 140, 42) * env_ad(int(.45 * SR), .002, .12)
    click = hp(noise(0.02), 2000) * env_ad(int(.02 * SR), .0005, .004) * 0.6
    leather = bp(noise(0.08), 600, 2500) * env_ad(int(.08 * SR), .001, .02) * 0.5
    out = np.zeros(int(.45 * SR), np.float32); out += body
    out[:len(click)] += click; out[:len(leather)] += leather
    return out * k, 0.25

def s_impact(k=1.0):
    d = 1.2
    sub = sweep_sine(d, 95, 28) * env_ad(int(d * SR), .002, .28)
    crack = lp(noise(0.25), 3500) * env_ad(int(.25 * SR), .001, .05) * 0.8
    thump = sweep_sine(.25, 220, 70) * env_ad(int(.25 * SR), .001, .05) * 0.6
    out = sub * 1.1; out[:len(crack)] += crack; out[:len(thump)] += thump
    return out * k, 0.35

def s_gold_hit(k=1.0):
    a, _ = s_impact(0.6)
    d = 1.4; n = int(d * SR); t = np.arange(n) / SR
    bell = sum(np.sin(2 * np.pi * f * t) * w for f, w in ((880, .5), (1318.5, .3), (1760, .18), (2637, .08)))
    bell = (bell * np.exp(-t / 0.45)).astype(np.float32) * 0.35
    out = np.zeros(max(len(a), n), np.float32); out[:len(a)] += a; out[:n] += bell
    return out * k, 0.45

def s_whoosh(dur=0.45, f0=300, f1=3200, rev=False, k=1.0):
    x = swept_noise(dur, f0, f1)
    n = len(x); t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 2 if not rev else t ** 3 * (t < .97) + (t >= .97) * (1 - (t - .97) / .03)
    return (x * e).astype(np.float32) * k * 0.55, 0.2

def s_riser(dur=1.05, k=1.0):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    nz = swept_noise(dur, 300, 6000, q=0.8) * t ** 2.2 * 0.5
    tone = sweep_sine(dur, 110, 880) * t ** 2 * 0.25
    return (nz + tone).astype(np.float32) * k, 0.3

def s_tick(k=1.0):
    d = 0.09; n = int(d * SR); t = np.arange(n) / SR
    blip = np.sin(2 * np.pi * 1250 * t) * np.exp(-t / 0.012)
    nz = hp(noise(d), 3000) * np.exp(-t / 0.006) * 0.5
    low = np.sin(2 * np.pi * 160 * t) * np.exp(-t / 0.03) * 0.8
    return ((blip * 0.5 + nz + low) * k).astype(np.float32), 0.2

def s_thud(k=1.0):
    d = .25; n = int(d * SR); t = np.arange(n) / SR
    x = sweep_sine(d, 200, 90) * np.exp(-t / .05) + lp(noise(d), 1200) * np.exp(-t / .02) * .4
    return (x * k).astype(np.float32), 0.2

def s_swish(k=1.0): return s_whoosh(0.2, 1500, 7000, False, k * 0.8)

def s_lamp(k=1.0):
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    clunk = sweep_sine(d, 90, 50) * np.exp(-t / .05)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * np.exp(-t / .18) * 0.12
    buzz = lp(buzz.astype(np.float32), 2500)
    sn = hp(noise(.03), 2500) * np.exp(-np.arange(int(.03 * SR)) / SR / .005) * 0.4
    x = clunk + buzz; x[:len(sn)] += sn
    return (x * k).astype(np.float32), 0.3

def s_shimmer(k=1.0):
    d = 1.0; n = int(d * SR); t = np.arange(n) / SR
    fs = [1567.98, 2093.0, 2637.0, 3136.0, 4186.0]
    x = np.zeros(n)
    for i, f in enumerate(fs):
        on = i * 0.05
        x += np.sin(2 * np.pi * f * t) * np.clip((t - on) / 0.01, 0, 1) * np.exp(-np.clip(t - on, 0, None) / 0.35) / (1 + i * .3)
    return (x * 0.18 * k).astype(np.float32), 0.55

def s_drone(T, k=1.0, fade_end=None):
    n = int(T * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 41.2 * t) * 0.6 + np.sin(2 * np.pi * 55 * t + np.sin(t * 0.7)) * 0.4
    x += lp(noise(T), 180) * 0.25
    e = np.clip(t / 0.7, 0, 1) ** 1.5 * (0.55 + 0.45 * np.clip(1 - (t - 0.7) / 1.2, 0, 1))
    if fade_end: e *= np.clip((fade_end - t) / 1.5, 0, 1)
    return (x * e * k).astype(np.float32)

def saw(f, t): return 2 * ((f * t) % 1) - 1

def s_pad(dur, k=1.0, chord=(110.0, 130.81, 164.81, 220.0), att=0.8, rel=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for f in chord:
        for det in (-0.12, 0.12): x += saw(f * (1 + det / 100), t)
    x = lp(x.astype(np.float32), 900, 2)
    e = np.clip(t / att, 0, 1) * np.clip((dur - t) / rel, 0, 1)
    return (x * e * 0.07 * k).astype(np.float32)

def beat_track(T, start, end, step, k=1.0):
    n = int(T * SR); out = np.zeros(n, np.float32)
    kk, _ = s_kick(0.55)
    hat = (hp(noise(0.05), 7000) * np.exp(-np.arange(int(.05 * SR)) / SR / 0.012)).astype(np.float32) * 0.18
    bassn = int(step * SR)
    tb = np.arange(bassn) / SR
    bass = (np.sin(2 * np.pi * 55 * tb) + 0.3 * np.sin(2 * np.pi * 110 * tb)) * np.exp(-tb / (step * .5)) * 0.25
    t = start; i = 0
    while t < end - 0.05:
        a = int(t * SR)
        place(out, kk * (0.9 if i % 2 == 0 else 0.7), a)
        place(out, bass.astype(np.float32), a)
        place(out, hat, int((t + step / 2) * SR))
        t += step; i += 1
    return out * k

def place(buf, x, a):
    if a >= len(buf) or a + len(x) <= 0: return
    s0 = max(0, -a); b = min(len(buf), a + len(x))
    buf[max(0, a):b] += x[s0:s0 + (b - max(0, a))]

def reverb_ir(dur=1.6, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / 0.42)
    ir = lp(ir.astype(np.float32), 6000); ir[0] = 0
    return ir / np.sqrt((ir ** 2).sum())

def render_audio(scene, path):
    T = scene.T; n = int(T * SR)
    dry = np.zeros((2, n), np.float32); send = np.zeros((2, n), np.float32)
    def put(x, t, pan=0.0, rev=0.25):
        a = int(round(t * SR))
        l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        place(dry[0], x * l, a); place(dry[1], x * r, a)
        place(send[0], x * l * rev, a); place(send[1], x * r * rev, a)
    d0 = scene.dissolve[0]
    for t, kind, k in scene.events:
        if kind == 'drone':
            x = s_drone(T, k, fade_end=T); put(x, 0, 0, 0.1)
        elif kind == 'riser': x, rv = s_riser(1.05, k); put(x, t, 0, rv)
        elif kind == 'riser_s': x, rv = s_riser(0.8, k); put(x, t, 0, rv)
        elif kind == 'kick': x, rv = s_kick(k); put(x, t, 0.15, rv)
        elif kind == 'impact': x, rv = s_impact(k); put(x, t, 0, rv)
        elif kind == 'gold_hit': x, rv = s_gold_hit(k); put(x, t, 0.1, rv)
        elif kind == 'whoosh': x, rv = s_whoosh(0.45, 250, 3500, False, k); put(x, t - 0.2, -0.3, rv)
        elif kind == 'whoosh_s': x, rv = s_whoosh(0.28, 600, 5000, False, k); put(x, t - 0.1, 0.3, rv)
        elif kind == 'whoosh_r': x, rv = s_whoosh(0.35, 400, 4000, True, k); put(x, t - 0.34, 0, rv)
        elif kind == 'tick': x, rv = s_tick(k); put(x, t, float(rng.uniform(-.5, .5)), rv)
        elif kind == 'thud': x, rv = s_thud(k); put(x, t, float(rng.uniform(-.5, .5)), rv)
        elif kind == 'swish': x, rv = s_swish(k); put(x, t, float(rng.uniform(-.4, .4)), rv)
        elif kind == 'lamp': x, rv = s_lamp(k); put(x, t, -0.6 if rng.random() < .5 else 0.6, rv)
        elif kind == 'shimmer': x, rv = s_shimmer(k); put(x, t, 0, rv)
        elif kind == 'pad_swell':
            put(s_pad(d0 - t + 0.4, k, att=1.0, rel=0.5), t, 0, 0.4)
        elif kind == 'final':
            x, rv = s_impact(0.5 * k); put(x, t, 0, 0.5)
            put(s_pad(T - t, 1.1 * k, chord=(110.0, 164.81, 220.0, 261.63, 329.63), att=0.05, rel=1.6), t, 0, 0.5)
            x, rv = s_shimmer(0.8 * k); put(x, t + 0.02, 0, 0.6)
        elif kind == 'beat_start':
            b0, b1, st = scene.beat
            bt = beat_track(T, b0, b1, st, 0.75)
            dry[0] += bt; dry[1] += bt
    ir = reverb_ir()
    wetL = fftconvolve(send[0], ir)[:n]; wetR = fftconvolve(send[1], reverb_ir(seed=2))[:n]
    mix = dry + np.stack([wetL, wetR]) * 0.9
    # bus: limitador suave + normalizacao com pico abaixo de -1 dBFS
    mix = mix / (np.abs(mix).max() + 1e-6) * 1.4
    mix = np.tanh(mix) / np.tanh(1.4)
    mix *= 10 ** (-1.5 / 20) / (np.abs(mix).max() + 1e-6)
    # fade-out curto no fim (sem estalo)
    fo = int(0.25 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
    import wave
    pcm = (np.clip(mix.T, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return float(20 * np.log10(np.abs(mix).max()))
