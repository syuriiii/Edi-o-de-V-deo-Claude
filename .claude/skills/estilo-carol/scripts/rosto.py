#!/usr/bin/env python3
"""Rastreia o rosto no decupado (a cada 8 quadros) → remotion/src/faces.ts e imprime os takes com o rosto mediano
(para colar em SEGS do plan.ts). uso: python3 rosto.py --projeto ~/projetos/x"""
import argparse, json, os
import cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--projeto", required=True); A = ap.parse_args()
P = os.path.abspath(os.path.expanduser(A.projeto))
r = json.load(open(f"{P}/final/decupado_relatorio.json"))["segmentos_detalhe"]
t = 0; segs = []
for s in r:
    d = s["fim"] - s["ini"]; segs.append([round(t, 3), round(t + d, 3)]); t += d
cap = cv2.VideoCapture(f"{P}/final/decupado.mp4"); fps = cap.get(5); n = int(cap.get(7))
W, H = int(cap.get(3)), int(cap.get(4))
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
out = []
for f in range(0, n, 8):
    cap.set(1, f); ok, im = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(im, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
    d = casc.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
    if len(d):
        x, y, w, h = max(d, key=lambda b: b[2] * b[3])
        if 45 <= w <= 165: out.append([f / fps, x * 2, y * 2, w * 2, h * 2])
a = np.array(out, float)
# descarta falso positivo (mão, reflexo): tamanho > 25% diferente da mediana do take
# (pelo tamanho, não pela posição: a pessoa pode andar/sentar no meio do take)
keep = np.ones(len(a), bool)
for o0, o1 in segs:
    m = (a[:, 0] >= o0) & (a[:, 0] < o1)
    if m.sum() < 3: continue
    wm = np.median(a[m][:, 3])
    keep[np.where(m)[0][np.abs(a[m][:, 3] / wm - 1) > 0.25]] = False
a = a[keep]; sm = a.copy()
for i in range(len(a)):
    j = [k for k in range(max(0, i - 2), min(len(a), i + 3)) if abs(a[k, 0] - a[i, 0]) < 0.6]
    sm[i, 1:] = np.median(a[j, 1:], 0)
open(f"{P}/remotion/src/faces.ts", "w").write("export const FACES: [number,number,number,number,number][] = " +
    json.dumps([[round(v[0], 2)] + [int(x) for x in v[1:]] for v in sm]) + ";\n")
print(f"total {t:.3f}s | faces.ts com {len(sm)} pontos\nSEGS:")
for o0, o1 in segs:
    fs = sm[(sm[:, 0] >= o0) & (sm[:, 0] < o1)]
    med = np.median(fs[:, 1:], 0).astype(int).tolist() if len(fs) else [W // 2 - 80, H // 3, 160, 160]
    print(f"  {{ o0: {o0}, o1: {o1}, face: {med} }},")
