#!/usr/bin/env python3
"""Correção de cor natural por clipe: balanço de branco automático pelas superfícies brancas
(paredes, teto, mármore) + leve contraste/saturação. Deixa os clipes iguais entre si e tira o
amarelado sem deixar a pele "fria".

Uso:
  python3 cor_auto.py sdr/*.mp4 --saida sdr_cor/ [--calor 1.015] [--forca 0.9]

--calor : quanto de calor sobra no branco (R/B alvo). 1.00 = branco neutro; 1.0 é o padrão RB (a saturação +5% já devolve um calor leve)
--forca : quanto da correção aplicar (0–1). 0.9 = corrige 90% (mais natural que 100%)
"""
import argparse
import json
import os
import subprocess

import numpy as np


def amostrar(path, tempos=(0.4, 1.2, 2.0, 3.0)):
    brancos = []
    for t in tempos:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf",
                            "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(r) != 270 * 480 * 3:
            continue
        a = np.frombuffer(r, np.uint8).reshape(480, 270, 3).astype(float)
        L, mx, mn = a.mean(2), a.max(2), a.min(2)
        m = (L > 165) & (L < 250) & ((mx - mn) / (mx + 1) < 0.25)
        if m.sum() > 2000:
            brancos.append(a[m].mean(0))
    return np.mean(brancos, 0) if brancos else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--calor", type=float, default=1.0)
    ap.add_argument("--forca", type=float, default=0.9)
    ap.add_argument("--contraste", type=float, default=1.04)
    ap.add_argument("--saturacao", type=float, default=1.05)
    ap.add_argument("--brilho", type=float, default=0.01)
    ap.add_argument("--so-branco", action="store_true", help="só tira o amarelado: sem contraste/saturação/brilho")
    a = ap.parse_args()
    if a.so_branco:
        a.contraste, a.saturacao, a.brilho = 1.0, 1.0, 0.0
    os.makedirs(a.saida, exist_ok=True)
    rel = {}
    for v in a.videos:
        rgb = amostrar(v)
        if rgb is None:
            gr = gg = gb = 1.0
        else:
            alvo = np.array([a.calor, 1 + (a.calor - 1) / 3, 1.0])
            alvo = alvo / alvo.mean() * rgb.mean()           # mantém o brilho
            g = 1 + (alvo / rgb - 1) * a.forca
            gr, gg, gb = g
        dest = os.path.join(a.saida, os.path.basename(v))
        vf = (f"colorchannelmixer=rr={gr:.4f}:gg={gg:.4f}:bb={gb:.4f},"
              + (f"eq=contrast={a.contraste}:saturation={a.saturacao}:brightness={a.brilho}"
                 if not a.so_branco else "null"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", vf, "-c:v", "libx264", "-preset", "fast",
                        "-crf", "16", "-c:a", "copy", dest], check=True)
        rel[os.path.basename(v)] = {"branco_antes": None if rgb is None else [round(x, 1) for x in rgb],
                                    "ganhos_rgb": [round(gr, 4), round(gg, 4), round(gb, 4)]}
        print(os.path.basename(v), rel[os.path.basename(v)], flush=True)
    json.dump(rel, open(os.path.join(a.saida, "cor_relatorio.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
