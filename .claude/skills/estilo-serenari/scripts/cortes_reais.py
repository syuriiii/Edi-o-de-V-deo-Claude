#!/usr/bin/env python3
"""Mede, quadro a quadro, o 1º quadro de cada take novo no vídeo decupado (perto dos cortes do relatório).
Use a saída em `broll.py --cortes` e `legendar.py --transicoes` (o B-roll precisa ir até o quadro exato do corte).
  python3 cortes_reais.py final/decupado_cauda.mp4 final/decupado_relatorio.json  → 5.6,9.5
"""
import json
import subprocess
import sys

import numpy as np

v, rel = sys.argv[1], sys.argv[2]
r = json.load(open(rel))["segmentos_detalhe"]
t, cs = 0.0, []
for s in r[:-1]:
    t += s["fim"] - s["ini"]
    cs.append(t)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=90:160,format=gray,fps=30", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(float)
d = np.abs(np.diff(F, axis=0)).mean((1, 2))
out = []
for c in cs:
    k = int(round(c * 30))
    lo, hi = max(1, k - 4), min(len(d), k + 4)
    out.append(round((lo + int(np.argmax(d[lo:hi])) + 1) / 30, 3))
print(",".join(map(str, out)))
