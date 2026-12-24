#!/usr/bin/env python3
"""Endireita takes tortos (celular inclinado), antes da decupagem.

Mede a inclinação de cada take pelas linhas verticais do cenário (portas, janelas, armários, painéis),
gira o take para deixá-las retas e dá o zoom mínimo para não aparecer canto preto.
O original vai para sdr_original/ e o take corrigido substitui o de sdr/ (o resto do fluxo não muda).
Gera endireitar.png (original em cima, corrigido embaixo, com linhas-guia) para conferir no olho.

Origem: no vídeo da reserva a cliente reclamou de "takes tortos"; os 6 takes estavam de 1,8° a 4,8°.

Uso:
  python3 endireitar.py ~/projetos/<nome>            # mede e corrige os takes com inclinação >= 1°
  python3 endireitar.py ~/projetos/<nome> --so-medir # só mostra as medidas
  python3 endireitar.py ~/projetos/<nome> --angulos IMG_1.mp4=2.5,IMG_2.mp4=0   # força ângulos (graus)
Ângulo positivo = gira no sentido horário (o ffmpeg rotate usa o mesmo sentido).

SEMPRE confira endireitar.png: a medida erra com espelho curvo/arco e câmera apontada para cima ou para baixo
(as verticais convergem por perspectiva). Caso real (vídeo "novo ciclo"): o take na poltrona deu +8,0°, mas o
caixilho da janela já estava reto; girar entortou a cena e cortou o ombro dela. Desfaça copiando de sdr_original/
ou force com --angulos ARQ=0. Por isso acima de 6° o script não gira sozinho.
"""
import argparse
import glob
import math
import os
import shutil
import subprocess

import cv2
import numpy as np


def medir(f, n=9):
    """Mediana da inclinação (graus) das linhas quase verticais em n quadros do take; e quantas linhas achou."""
    angs, pesos = [], []
    cap = cv2.VideoCapture(f)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    for k in np.linspace(total * 0.1, total * 0.9, n).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(k))
        ok, fr = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        e = cv2.Canny(g, 50, 150)
        L = cv2.HoughLinesP(e, 1, np.pi / 720, 120, minLineLength=g.shape[0] // 6, maxLineGap=10)
        if L is None:
            continue
        for x1, y1, x2, y2 in L[:, 0]:
            a = np.degrees(np.arctan2(x2 - x1, y2 - y1))
            a = (a + 90) % 180 - 90
            if abs(a) < 12:
                angs.append(a)
                pesos.append(math.hypot(x2 - x1, y2 - y1))
    if len(angs) < 5:
        return None, len(angs)
    # mediana ponderada pelo comprimento: linhas longas (batente, janela) mandam mais
    o = np.argsort(angs)
    a, w = np.array(angs)[o], np.array(pesos)[o]
    return float(a[np.searchsorted(np.cumsum(w), w.sum() / 2)]), len(angs)


def escala(graus, w=1080, h=1920):
    t = math.radians(abs(graus))
    return math.cos(t) + max(h / w, w / h) * math.sin(t) + 0.005


def girar(src, dst, graus):
    s = escala(graus)
    vf = (f"rotate={graus}*PI/180:c=black,crop=trunc(iw/{s}/2)*2:trunc(ih/{s}/2)*2,"
          f"scale=1080:1920:flags=lanczos,setsar=1")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", vf, "-c:v", "libx264", "-crf", "14",
                    "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-c:a", "copy", dst], check=True)


def folha(pares, saida):
    G = "drawgrid=w=iw/6:h=ih:t=2:c=cyan@0.7"
    args, n = [], len(pares)
    for a, b in pares:
        args += ["-ss", "2", "-i", a]
    for a, b in pares:
        args += ["-ss", "2", "-i", b]
    fc = "".join(f"[{k}]scale=270:480,{G}[s{k}];" for k in range(2 * n))
    fc += "".join(f"[s{k}]" for k in range(n)) + f"hstack={n}[a];" if n > 1 else "[s0]null[a];"
    fc += "".join(f"[s{k}]" for k in range(n, 2 * n)) + f"hstack={n}[b];" if n > 1 else "[s1]null[b];"
    fc += "[a][b]vstack[o]"
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + args + ["-filter_complex", fc, "-frames:v", "1", "-map", "[o]",
                                                           saida], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--minimo", type=float, default=1.0, help="só corrige a partir deste ângulo (graus)")
    ap.add_argument("--maximo", type=float, default=6.0, help="acima disso é suspeito (perspectiva, espelho curvo): "
                    "não corrige sozinho; confira no olho e use --angulos se precisar")
    ap.add_argument("--so-medir", action="store_true")
    ap.add_argument("--angulos", help="força ângulos: ARQ=graus,ARQ=graus")
    a = ap.parse_args()
    P = os.path.expanduser(a.projeto)
    sdr, orig = os.path.join(P, "sdr"), os.path.join(P, "sdr_original")
    forc = dict((k, float(v)) for k, v in (x.split("=") for x in a.angulos.split(","))) if a.angulos else {}
    pares = []
    for f in sorted(glob.glob(os.path.join(sdr, "*.mp4"))):
        nome = os.path.basename(f)
        base = os.path.join(orig, nome) if os.path.exists(os.path.join(orig, nome)) else f
        ang, n = (forc[nome], -1) if nome in forc else medir(base)
        if ang is None:
            print(f"{nome}: poucas linhas retas ({n}), não mexi; confira no olho")
            continue
        acao = "ok, reto" if abs(ang) < a.minimo else ("SUSPEITO (perspectiva?), não mexi" if abs(ang) > a.maximo
                                                       else f"girar {ang:+.1f}° (zoom {escala(ang):.2f})")
        print(f"{nome}: inclinação {ang:+.1f}° ({n} linhas) → {acao}")
        if a.so_medir or not (a.minimo <= abs(ang) <= a.maximo):
            continue
        os.makedirs(orig, exist_ok=True)
        if not os.path.exists(os.path.join(orig, nome)):
            shutil.copy2(f, os.path.join(orig, nome))
        girar(os.path.join(orig, nome), f, ang)
        pares.append((os.path.join(orig, nome), f))
    if pares:
        s = os.path.join(P, "endireitar.png")
        folha(pares, s)
        print(f"PRONTO: conferir {s} (em cima original, embaixo corrigido; verticais devem seguir as linhas-guia)")


if __name__ == "__main__":
    main()
