#!/usr/bin/env python3
"""Varredura independente: procura som de ar (sem tom de voz, ≥0,12 s) que tenha sobrado na voz tratada. Uso: varrer_respiros.py <projeto> [--mutar]
--mutar: tira o som do que está ENTRE palavras e não é consoante (s, f, t, ch têm muita energia acima de 4 kHz; respiro não). Depois rodar preparar_remotion.sh."""
import json, subprocess, sys
import numpy as np
P = sys.argv[1]; W = json.load(open(P + "/trabalho/final/palavras.json"))["palavras"]; SR = 24000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", P + "/audio/voz_tratada.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
H, N = 240, 960; ar = []
rm = np.array([10 * np.log10(np.mean(x[i:i + N] ** 2) + 1e-10) for i in range(0, len(x) - N, H)]); voz = np.percentile(rm, 80)
for k, i in enumerate(range(0, len(x) - N, H)):
    f = x[i:i + N] - x[i:i + N].mean(); c = np.correlate(f, f, "full")[N - 1:]
    ar.append(voz - 34 < rm[k] < voz - 11 and c[60:345].max() / (c[0] + 1e-9) < .42)
def agudo(k):                                       # % da energia acima de 4 kHz, quadro a quadro
    f = x[k * H:k * H + 720]; e = np.abs(np.fft.rfft(f * np.hanning(len(f)))) ** 2
    return e[np.fft.rfftfreq(len(f), 1 / SR) > 4000].sum() / (e.sum() + 1e-12)
i = 0; n = 0; tira = []
while i < len(ar):
    if ar[i]:
        j = i
        while j < len(ar) and ar[j]: j += 1
        if j - i >= 10:
            t0, t1 = i / 100, (j + 3) / 100; w = [q["w"] for q in W if q["fim"] > t0 - .15 and q["ini"] < t1 + .15]
            ant = max([q["fim"] for q in W if q["ini"] < t0] or [0]); prox = min([q["ini"] for q in W if q["ini"] > t0 - .02] or [len(x) / SR])
            u, v = int(max(t0, ant + .02) * 100), int(min(t1 + .03, prox - .03) * 100)
            while u < v and rm[u] > voz - 15: u += 1          # recua das pontas até sair da voz
            while v > u and rm[v - 1] > voz - 15: v -= 1
            g = [agudo(k) for k in range(u, v) if rm[k] > voz - 34]
            resp = v - u >= 8 and len(g) > 3 and .10 < np.median(g) < .40 and max(g) < .62; u, v = u / 100, v / 100
            if resp: tira.append((u, v))
            print("RESPIRO " if resp else "consoante/fim de palavra ", f"{t0:.2f}-{t1:.2f}s {rm[i:j].max() - voz:.0f}dB da voz | perto de: {' '.join(w)} | {u:.2f}-{v:.2f} agudo {100 * np.median(g or [0]):.0f}%"); n += 1
        i = j
    i += 1
print(P, "->", n, "trechos de ar")
if "--mutar" in sys.argv and tira:
    import os
    e = "*".join(f"(1-clip((t-{u:.3f})/0.015,0,1)*clip(({v:.3f}-t)/0.015,0,1))" for u, v in tira); a = P + "/audio/voz_tratada.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"asetnsamples=64,volume='{e}':eval=frame,anull", "-c:a", "pcm_s24le", a + ".tmp.wav"], check=True); os.replace(a + ".tmp.wav", a); print("sem som:", tira)
