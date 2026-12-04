#!/usr/bin/env python3
"""LUT natural "sem amarelado" por take: neutraliza o tom (cast) da luz em SOMBRAS, MEIOS e ALTAS
separadamente (como as rodas de cor de um colorista), sem mexer em brilho e contraste.

- Mede a cor média dos tons quase neutros (parede, teto, sombras cinzas) em cada faixa de luz.
- Leva cada faixa para um neutro levemente quente (a*≈+0,5, b*≈+1,5): tira o amarelo/laranja sem esfriar a pele.
- Cores fortes (pele, roupa, plantas) recebem só parte da correção (protegidas), então não ficam pálidas.
- Gera um .cube por take (abre no DaVinci/Premiere) e aplica com ffmpeg lut3d.

Uso:
  python3 lut_natural.py sdr_bruto/*.mp4 --saida sdr/ [--forca 0.9] [--calor 1.5]
--calor : b* alvo dos neutros (0 = branco/cinza puro; 1.5 padrão = natural; 3 = mais quente)
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from igualar_tom import lab_rgb, rgb_lab  # noqa: E402

N = 33
FAIXAS = [(12, 45, 32), (45, 72, 60), (72, 98, 86)]   # (L mín, L máx, centro)


def amostra(path, n=6):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip() or 1)
    px = []
    for k in range(n):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{d * (k + 0.5) / n:.2f}", "-i", path, "-frames:v", "1",
                            "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True).stdout
        if len(r) == 270 * 480 * 3:
            px.append(np.frombuffer(r, np.uint8).reshape(-1, 3))
    return np.concatenate(px).astype(float) / 255


def medir_cast(lab):
    C = np.hypot(lab[:, 1], lab[:, 2])
    out = []
    for lo, hi, c in FAIXAS:
        m = (lab[:, 0] >= lo) & (lab[:, 0] < hi) & (C < 20)
        out.append((c, float(lab[m, 1].mean()), float(lab[m, 2].mean())) if m.sum() > 200 else (c, None, None))
    # faixa sem amostra suficiente herda da vizinha
    val = [o for o in out if o[1] is not None]
    if not val:
        return [(c, 0.0, 0.0) for _, _, c in FAIXAS]
    return [o if o[1] is not None else (o[0], min(val, key=lambda v: abs(v[0] - o[0]))[1],
                                        min(val, key=lambda v: abs(v[0] - o[0]))[2]) for o in out]


def aplicar(rgb, desl):
    """desl = [(centro_L, da, db), ...] deslocamento a*/b* por faixa de luz"""
    lab = rgb_lab(np.clip(rgb, 0, 1))
    cs = np.array([c for c, _, _ in desl])
    da = np.interp(lab[:, 0], cs, [x for _, x, _ in desl])
    db = np.interp(lab[:, 0], cs, [y for _, _, y in desl])
    C = np.hypot(lab[:, 1], lab[:, 2])
    w = np.clip(1 - (C - 15) / 30 * 0.45, 0.55, 1.0)       # protege cores fortes (pele/roupa recebem ~55–70%)
    sombra_preta = np.clip(lab[:, 0] / 12, 0, 1)            # não tinge o preto absoluto
    lab[:, 1] += da * w * sombra_preta
    lab[:, 2] += db * w * sombra_preta
    return lab_rgb(lab)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--forca", type=float, default=0.9)
    ap.add_argument("--calor", type=float, default=1.5)
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    g = np.linspace(0, 1, N)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
    grade = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], 1)
    rel = {}
    for v in a.videos:
        nome = os.path.splitext(os.path.basename(v))[0]
        px = amostra(v)
        cast = medir_cast(rgb_lab(px))
        # deslocamento por faixa, refinado medindo o resultado na própria amostra (converge no alvo)
        desl = [[c, 0.0, 0.0] for c, _, _ in cast]
        for _ in range(6):
            med = medir_cast(rgb_lab(aplicar(px, desl)))
            for d, (_, ma, mb), (_, a0, b0) in zip(desl, med, cast):
                d[1] = float(np.clip(d[1] + ((0.5 - a0) * a.forca + a0 - ma) * 0.8, -12, 12))
                d[2] = float(np.clip(d[2] + ((a.calor - b0) * a.forca + b0 - mb) * 0.8, -14, 14))
        cube = os.path.join(a.saida, nome + ".cube")
        out = aplicar(grade, desl)
        with open(cube, "w") as f:
            f.write(f'TITLE "lut_natural {nome}"\nLUT_3D_SIZE {N}\n')
            f.writelines(f"{x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in out)
        dest = os.path.join(a.saida, os.path.basename(v))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"lut3d=file='{cube}':interp=tetrahedral",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "copy", dest], check=True)
        depois = medir_cast(rgb_lab(amostra(dest)))
        rel[nome] = {"antes": [[c, round(x, 1), round(y, 1)] for c, x, y in cast],
                     "depois": [[c, round(x, 1), round(y, 1)] for c, x, y in depois]}
        fmt = lambda cc: " | ".join(f"L{c}: a{x:+.1f} b{y:+.1f}" for c, x, y in cc)  # noqa: E731
        print(f"{nome}  antes [{fmt(cast)}]\n{' ' * len(nome)}  depois [{fmt(depois)}]", flush=True)
    json.dump(rel, open(os.path.join(a.saida, "lut_relatorio.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
