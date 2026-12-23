#!/usr/bin/env python3
"""Depois do tratamento de voz: devolve palavra ou "s" final que o tratamento abafou, usando a versão DeepFilterNet (audio/voz_df.wav) no volume certo.
Só mexe dentro das palavras do texto (não traz de volta voz de fundo). Uso: firmar_voz.py <projeto>"""
import json, os, subprocess, sys, numpy as np
P = sys.argv[1].rstrip("/"); SR = 48000
L = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
T, D, B = L(P + "/audio/voz_tratada.wav"), L(P + "/audio/voz_df.wav"), L(P + "/final/decupado.mp4"); n = min(map(len, (T, D, B))); D, B = D[:n], B[:n]
S = json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]; W = json.load(open(P + "/trabalho/final/palavras.json"))["palavras"]
h = int(.02 * SR); q = lambda x: np.array([10 * np.log10((x[i:i + h] ** 2).mean() + 1e-10) for i in range(0, n - h, h)]); gt, gd, gb = q(T), q(D), q(B); w = np.zeros(len(gt)); g = np.zeros(len(gt)); M = np.zeros(len(gt)); t = 0.; feito = []
for s in S:
    a, b = int(t / .02), min(int((t + s["fim"] - s["ini"]) / .02), len(gt)); t += s["fim"] - s["ini"]
    if b - a < 10: continue
    alto = gb[a:b] > np.percentile(gb[a:b], 60)
    if not alto.any(): continue
    mt, md = np.median((gt - gb)[a:b][alto]), np.median((gd - gb)[a:b][alto])
    for k, p in enumerate(W):
        i, j = int(p["ini"] / .02), int(p["fim"] / .02)
        if not a <= i < b: continue
        j = min(max(j, i + 3), b); r = [(i, j)]; ult = k + 1 == len(W) or W[k + 1]["ini"] > t - .02
        if p["w"].strip(" .,?!:;").lower().endswith(("s", "z", "r", "l")) and ult: r.append((max(i, j - 7), j))
        for u, v in r:
            f = np.median((gt - gb)[u:v]) - mt; ouvivel = np.percentile(gb[u:v], 70) > np.percentile(gb[a:b], 85) - 27
            if f < -6 and ouvivel:
                w[u:v] = 1; g[u:v] = mt - md; feito.append((p["w"], round(p["ini"], 2), round(float(f))))
                fd = np.convolve(np.pad(gd - gb, 2, "edge"), np.ones(5) / 5, "valid")[u:v] - md   # onde a DeepFilterNet também apagou a letra, vale o som original
                som = (fd < -6) & (gb[u:v] > np.percentile(gb[a:b], 85) - 24); M[u:v][som] = 10 ** (md / 20)
if feito:
    M = np.repeat(np.convolve(M, [.25, .5, .25], "same"), h); M = np.pad(M, (0, max(0, n - len(M))))[:n]; D = D * np.clip(1 - M / max(M.max(), 1e-9), 0, 1) + B * M if M.any() else D
    x = np.arange(n) / h - .5; K = np.interp(x, np.arange(len(w)), np.convolve(w, [.25, .5, .25], "same")); gg = g.copy(); gg[w == 0] = np.interp(np.flatnonzero(w == 0), np.flatnonzero(w), g[w > 0]); H = 10 ** (np.interp(x, np.arange(len(gg)), gg) / 20)
    y = T.copy(); y[:n] = T[:n] * (1 - K) + D * H * K; y = np.where(abs(y) > .8, np.sign(y) * (.8 + .15 * np.tanh((abs(y) - .8) / .15)), y).astype(np.float32); o = P + "/audio/voz_firme.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", o], input=y.tobytes(), check=True); os.replace(o, P + "/audio/voz_tratada.wav")
# nada de som antes da 1ª palavra nem depois da última (logo da parede, abertura): só fala entra
T = L(P + "/audio/voz_tratada.wav"); a, b = int(max(0, W[0]["ini"] - .1) * SR), int((W[-1]["fim"] + .12) * SR); e = np.zeros(len(T), np.float32); e[a:b] = 1; r = int(.05 * SR); e[b:b + r] = np.linspace(1, 0, len(e[b:b + r])); e[max(0, a - r // 2):a] = np.linspace(0, 1, a - max(0, a - r // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", P + "/audio/f.wav"], input=(T * e).tobytes(), check=True); os.replace(P + "/audio/f.wav", P + "/audio/voz_tratada.wav")
# "s" final fraco antes da emenda some debaixo da música (caso real: "consulta(s)"): sobe só esse "s", até 7 dB
T = L(P + "/audio/voz_tratada.wav"); gt = q(T); G = np.zeros(len(T)); t = 0.; esses = []
for s in S:
    a = t; t += s["fim"] - s["ini"]; z = [p for p in W if a - .02 <= p["ini"] < t - .02]
    if not z or z[-1]["w"].strip(" .,?!:;").lower()[-1:] not in ("s", "z"): continue
    pk = np.percentile(gt[int(a / .02):int(t / .02)], 85); j = min(int(t / .02), len(gt) - 1); i = j
    while i > 0 and j - i < 16 and gt[i - 1] < pk - 9: i -= 1
    m = [v for v in gt[i:j] if v > pk - 27]
    if len(m) < 3: continue
    ga = min(7., pk - 8 - float(np.median(m)))
    if ga > 1.5: u, v = int((i * .02 + .01) * SR), int((t - .01) * SR); r = int(.015 * SR); G[u:v] = ga; G[u:u + r] = np.linspace(0, ga, r); G[v - r:v] = np.linspace(ga, 0, r); esses.append((z[-1]["w"], round(ga, 1)))
if esses: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", P + "/audio/f.wav"], input=(T * 10 ** (G / 20)).astype(np.float32).tobytes(), check=True); os.replace(P + "/audio/f.wav", P + "/audio/voz_tratada.wav")
print("s final reforçado:", esses)
print("voz firmada em:", feito or "nada a corrigir")
