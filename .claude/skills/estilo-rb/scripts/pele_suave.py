#!/usr/bin/env python3
"""Ameniza pele muito laranja/vermelha (luz quente, câmera saturando) só nos tons de pele: reduz a
saturação e puxa o matiz um pouco para o amarelo/natural. Neutros (parede, branco), azul, rosa das luvas
e o resto da imagem ficam como estão. Gera um LUT .cube e aplica no take.

Uso: python3 pele_suave.py sdr/IMG.mp4 --saida sdr_fix/IMG.mp4 [--forca 0.75] [--matiz 5]
--forca: multiplicador da saturação da pele (1 = nada; 0.75 = -25%)   --matiz: graus para o amarelo
"""
import argparse, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from igualar_tom import rgb_lab, lab_rgb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--saida", required=True)
ap.add_argument("--forca", type=float, default=0.75); ap.add_argument("--matiz", type=float, default=5)
a = ap.parse_args()
N = 33
g = np.linspace(0, 1, N); b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
rgb = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], 1)
lab = rgb_lab(rgb); L, A, B = lab[:, 0], lab[:, 1], lab[:, 2]
C = np.hypot(A, B); h = np.degrees(np.arctan2(B, A))
w = np.exp(-0.5 * ((h - 45) / 18) ** 2)                  # faixa da pele (laranja/vermelho)
w *= np.clip((C - 12) / 14, 0, 1)                         # neutros não mexem
w *= np.clip((L - 12) / 15, 0, 1) * np.clip((97 - L) / 10, 0, 1)
k = 1 - (1 - a.forca) * w
hn = np.radians(h + a.matiz * w)
lab2 = np.stack([L, C * k * np.cos(hn), C * k * np.sin(hn)], 1)
out = np.clip(lab_rgb(lab2), 0, 1)
os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
cube = os.path.splitext(a.saida)[0] + ".cube"
with open(cube, "w") as f:
    f.write(f'TITLE "pele_suave"\nLUT_3D_SIZE {N}\n'); f.writelines(f"{x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"lut3d=file='{cube}':interp=tetrahedral",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-colorspace", "bt709", "-c:a", "copy", a.saida], check=True)
print("ok", a.saida)
