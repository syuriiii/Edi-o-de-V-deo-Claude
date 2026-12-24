#!/usr/bin/env python3
"""Acha os respiros entre as palavras. Onde o corte não aparece na imagem, CORTA; onde daria pulo feio, deixa o vídeo e TIRA SÓ O SOM.

Uso: python3 respiros.py <projeto> [--manter-inicio] [--limite 9] [--ver]
Lê   final/decupado.mp4, decupado_relatorio.json, trabalho/final/palavras.json e audio/voz_tratada.wav (limpa).
Grava trabalho/cortes.json novo (o antigo vira cortes_antes.json), trabalho/respiros.json: "mudo" (tempo novo) e "mapa" (tempo antigo → novo, usado por remapear.py).
"""
import argparse, json, os, shutil, subprocess
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--manter-inicio", action="store_true"); ap.add_argument("--limite", type=float, default=9); ap.add_argument("--ver", action="store_true"); ap.add_argument("--so-som", action="store_true", help="não corta nada: só grava os trechos que ficam sem som")
a = ap.parse_args(); P = a.projeto; V = P + "/final/decupado.mp4"; SR = 16000; H = SR // 100
W = json.load(open(P + "/trabalho/final/palavras.json"))["palavras"]; S = json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", P + "/audio/voz_tratada.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
r = np.array([10 * np.log10(np.mean(x[i:i + 2 * H] ** 2) + 1e-10) for i in range(0, len(x) - H, H)])
L = np.percentile(r, 80) - 27                       # abaixo disso não é voz
fps = eval(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", V], text=True).strip().strip(","))
def fim_voz(t, lim):                                # onde a cauda da palavra acaba
    i, j = int(t * 100), int(min(t + .22, lim) * 100)
    for k in range(i, j):
        if r[k] < L and r[min(k + 1, len(r) - 1)] < L: return k / 100
    return (i + int(np.argmin(r[i:j]))) / 100 if j > i else t
def ini_voz(t, lim):                                # onde o ataque da palavra começa
    j, i = int(t * 100) + 1, int(max(t - .14, lim) * 100)
    for k in range(j, i, -1):
        if r[min(k, len(r) - 1)] < L and r[k - 1] < L: return k / 100
    return (i + int(np.argmin(r[i:j]))) / 100 if j > i else t
def so_respiro(f, i):                               # trava: volume de voz (> voz - 15 dB) nunca é respiro; recua as pontas até sobrar só ele
    u, v = int(round(f * 100)), int(round(i * 100)); alto = L + 27 - 15
    while u < v and r[u] > alto: u += 1
    while v > u and r[v - 1] > alto: v -= 1
    return (u / 100, v / 100) if v > u and r[u:v].max() <= alto else (f, f)
def quadro(t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b[:14400], np.uint8).reshape(160, 90).astype(float)
def pulo(t0, t1):                                   # diferença visual, descontando câmera que só andou um pouco
    A, B = quadro(t0), quadro(t1)
    return min(np.abs(A[8:-8, 8:-8] - np.roll(B, (dy, dx), (0, 1))[8:-8, 8:-8]).mean() for dx in range(-2, 3) for dy in range(-2, 3)) * 1.6
novos, mapa, mudo, info, t, novo, pares = [], [], [], [], 0.0, 0.0, []
for n, s in enumerate(S):
    d = s["fim"] - s["ini"]; ws = [w for w in W if t - .02 <= w["ini"] < t + d - .02]; ult = n == len(S) - 1
    if not ws:                                      # clipe sem fala (caixa, logo da parede): fica a imagem, sem som
        novos.append({"arq": s["arq"], "ini": s["ini"], "fim": s["fim"], "exato": True}); mapa.append([t, t + d, novo]); mudo.append([t, t + d]); novo += d; t += d; continue
    q0 = ini_voz(ws[0]["ini"], t); tira = []
    if n == 0 and a.manter_inicio: mudo.append([0, q0 - .02])
    elif q0 - t > .08: tira.append([t, q0 - .05]); mudo.append([q0 - .05, q0 - .015])
    for p, q in zip(ws, ws[1:]):
        if q["ini"] - p["fim"] < .13: continue
        f, i = fim_voz(p["fim"] - .02, q["ini"]), ini_voz(q["ini"], p["fim"]); f, i = so_respiro(f, i)
        if i - f < .09: continue
        frase = p["w"][-1] in ".?!:"; resto = .16 if frase else .09
        if i - f > resto + .10:
            c = [f + resto / 2, i - resto / 2]; k = pulo(c[0], c[1])
            info.append((round(f, 2), p["w"] + "|" + q["w"], round(i - f, 2), round(k, 1), "corta" if k <= a.limite else "só som")); pares.append((c[0], c[1], k))
            if k <= a.limite: tira.append(c)
        mudo.append([f + .02, i - .015])
    f = fim_voz(ws[-1]["fim"] - .02, t + d)
    while f < t + d - .02 and r[min(int(f * 100), len(r) - 1)] > L + 12: f += .01   # ainda é voz
    if not ult and t + d - f > .14: tira.append([f + .10, t + d])
    if t + d - f > .06: mudo.append([f + .03, t + d])
    # pedaços que ficam, em quadros inteiros
    cur, primeiro = t, True
    for c in tira + [[t + d, t + d]]:
        if c[0] - cur > .12:
            nq = max(1, round((c[0] - cur) * fps)); dur = nq / fps
            novos.append({"arq": s["arq"], "ini": round(s["ini"] + cur - t, 4), "fim": round(s["ini"] + cur - t + dur, 4), "exato": True, "cont": not primeiro})
            mapa.append([cur, cur + dur, novo]); novo += dur; primeiro = False
        cur = c[1]
    t += d
def m(z):
    for i, (u, v, k) in enumerate(mapa):
        if z < u: return k
        if z <= v: return k + z - u
    return mapa[-1][2] + z - mapa[-1][0]
print(f"{len(info)} respiros/pausas | {t:.1f}s → {novo:.1f}s")
for l in info: print("  ", l)
print("sem som:", " ".join(f"{u:.2f}-{v:.2f}({max(r[int(u*100):int(v*100)+1]):.0f}dB)" for u, v in mudo if v - u > .03), "| voz", round(float(L + 27)))
if a.so_som:
    json.dump({"mudo": [[round(u, 3), round(v, 3)] for u, v in mudo if v - u > .03], "mapa": [[0, t, 0]]}, open(P + "/trabalho/respiros.json", "w"), indent=1)
elif a.ver and not pares: print("sem cortes internos para mostrar")
elif a.ver:
    from PIL import Image
    I = Image.new("RGB", (len(pares) * 190, 330))
    for k, (u, v, _) in enumerate(pares):
        for q, z in enumerate((u, v)):
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{z:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=93:165,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
            I.paste(Image.frombytes("RGB", (93, 165), b), (k * 190 + q * 94, 0))
    I.crop((0, 0, I.width, 165)).save(P + "/respiros.png")
else:
    if not os.path.exists(P + "/trabalho/cortes_antes.json"): shutil.copy(P + "/trabalho/cortes.json", P + "/trabalho/cortes_antes.json")
    json.dump({"clipes": novos}, open(P + "/trabalho/cortes.json", "w"), indent=1)
    json.dump({"mudo": [[round(m(u), 3), round(m(v), 3)] for u, v in mudo if m(v) - m(u) > .03], "mapa": mapa}, open(P + "/trabalho/respiros.json", "w"), indent=1)
