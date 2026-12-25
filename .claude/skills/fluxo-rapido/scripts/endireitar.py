"""Endireita takes tortos no decupado (rode depois do `editar.py decupar`, antes do `finalizar`).

Mede a rotação de cada trecho do decupado contra um quadro RETO de referência do mesmo cenário (SIFT + similaridade
na parte de cima do quadro: parede, logo, teto) e gira só os trechos com inclinação >= --min graus, com o zoom
mínimo para não aparecer borda (cos θ + 16/9·sen θ). O áudio é copiado sem mudança; tempo e quadros não mudam.

  python3 endireitar.py --projeto ~/projetos/x --ref 1:5.0 --area 0,0,0.65,0.47 [--min 1.0] [--so-medir]

--ref arq:segundo = quadro reto do bruto (sdr/) que serve de régua (um por cenário; use o take em que a parede/logo
está no prumo). Cada trecho é comparado com todas as réguas e usa a que casar melhor.
A conferência de sincronia do `finalizar` dá FALSO alerta nos trechos girados (ela compara com o bruto sem rotação).
"""
import argparse
import glob
import json
import math
import os
import shutil
import subprocess

import cv2
import numpy as np


def quadro(arq, t):
    c = cv2.VideoCapture(arq)
    c.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = c.read()
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--ref", action="append", required=True)
    ap.add_argument("--min", type=float, default=1.0)
    ap.add_argument("--so-medir", action="store_true")
    ap.add_argument("--area", default="0,0,1,0.47", help="x0,y0,x1,y1 (frações) da RÉGUA: só parede/logo, sem árvore,"
                    " planta ou pessoa (objetos em outra profundidade estragam a medida). Ex.: 0,0,0.65,0.47")
    a = ap.parse_args()
    P = os.path.expanduser(a.projeto)
    sdr = sorted(glob.glob(os.path.join(P, "sdr", "*.mp4")))
    fin = os.path.join(P, "final")
    segs = json.load(open(os.path.join(fin, "decupado_relatorio.json")))["segmentos_detalhe"]
    sift, bf = cv2.SIFT_create(4000), cv2.BFMatcher()
    refs = []
    for r in a.ref:
        arq, t = r.split(":")
        g = quadro(sdr[int(arq)], float(t))
        x0, y0, x1, y1 = [float(v) for v in a.area.split(",")]
        H, W = g.shape
        m = np.zeros_like(g); m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 255
        refs.append(sift.detectAndCompute(g, m))

    def rot(g):
        m = np.zeros_like(g); m[: int(g.shape[0] * 0.47)] = 255
        k2, d2 = sift.detectAndCompute(g, m)
        best = None
        for k1, d1 in refs:
            if d1 is None or d2 is None:
                continue
            ms = [x for x, y in bf.knnMatch(d1, d2, k=2) if x.distance < 0.7 * y.distance]
            if len(ms) < 15:
                continue
            p1 = np.float32([k1[x.queryIdx].pt for x in ms]); p2 = np.float32([k2[x.trainIdx].pt for x in ms])
            M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=4)
            if M is not None and inl.sum() >= 12 and (best is None or inl.sum() > best[1]):
                best = (math.degrees(math.atan2(M[1, 0], M[0, 0])), int(inl.sum()))
        return best

    angs = []
    for s in segs:
        v = sdr[s["arq"]]
        med = [rot(quadro(v, t)) for t in np.linspace(s["ini"] + 0.2, s["fim"] - 0.2, 4)]
        med = [x[0] for x in med if x]
        ang = -float(np.median(med)) if med else 0.0  # correção = oposto da inclinação medida
        ang = ang if abs(ang) >= a.min else 0.0
        angs.append(ang)
        print(f"arq{s['arq']} {s['ini']:6.2f}-{s['fim']:6.2f}s  inclinação {('%.2f°' % np.median(med)) if med else 'sem régua':>9}"
              f"  → gira {ang:+.1f}°")
    if a.so_medir or not any(angs):
        return
    dec = os.path.join(fin, "decupado.mp4"); orig = os.path.join(fin, "decupado_torto.mp4")
    if not os.path.exists(orig):
        shutil.copy(dec, orig)
    t, f, parts = 0.0, [], []
    for i, (s, ang) in enumerate(zip(segs, angs)):
        d = s["fim"] - s["ini"]
        fim = f":end={t + d:.4f}" if i < len(segs) - 1 else ""
        ch = f"[0:v]trim=start={t:.4f}{fim},setpts=PTS-STARTPTS"
        t += d
        if ang:
            th = math.radians(abs(ang)); z = math.cos(th) + 1920 / 1080 * math.sin(th) + 0.004
            ch += (f",rotate={math.radians(ang):.5f}:ow=iw:oh=ih:c=black,scale=iw*{z:.4f}:-2:flags=lanczos,"
                   "crop=1080:1920")
        f.append(ch + f",setsar=1[v{i}]"); parts.append(f"[v{i}]")
    fc = ";".join(f) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=1:a=0,format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", orig, "-filter_complex", fc, "-map", "[v]", "-map",
                    "0:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-fps_mode", "passthrough", dec], check=True)
    print(f"PRONTO: {dec} (original em decupado_torto.mp4)")


if __name__ == "__main__":
    main()
