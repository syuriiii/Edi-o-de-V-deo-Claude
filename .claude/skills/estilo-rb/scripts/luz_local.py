#!/usr/bin/env python3
"""Luz local natural (local tone mapping) por take: clareia as regiões ESCURAS (rosto em contraluz,
fundo de corredor) e segura as regiões ESTOURADAS (luminárias, vidro, parede muito clara), sem mexer na cor.
É o que a câmera do iPhone faz no "HDR inteligente": separa a imagem em "luz" (camada base, bem desfocada
com filtro guiado, sem halo) e "detalhe"; comprime só a luz e devolve o detalhe intacto.

- Aplicado em log da luminância; o RGB é multiplicado pela mesma razão (matiz e saturação preservados).
- O mesmo operador em todos os quadros (sem medir quadro a quadro), então não pisca.
- --sombras  : quanto clarear o que está abaixo do alvo (0–1). Padrão 0.45
- --altas    : quanto segurar o que está acima de 0,80 de luz (0–1). Padrão 0.35
- --alvo     : luz média alvo das regiões escuras (0–1). Padrão 0.50

Uso:
  python3 luz_local.py sdr/IMG_1998.mp4 --saida sdr_luz/IMG_1998.mp4 [--sombras 0.45 --altas 0.35]
  python3 luz_local.py --teste sdr/IMG_1998.mp4 2.0 antes_depois.jpg   (só um quadro, para conferir)
"""
import argparse
import subprocess
import sys

import cv2
import numpy as np

W, H = 1080, 1920
RAIO = 15   # ~120 px: do tamanho de um rosto, para clarear o rosto em contraluz


def guiado(I, p, r, eps):
    """filtro guiado (He et al.) com caixas, em imagem reduzida: borda preservada, sem halo"""
    m = lambda x: cv2.boxFilter(x, -1, (r, r))  # noqa: E731
    mI, mp = m(I), m(p)
    a = (m(I * p) - mI * mp) / (m(I * I) - mI * mI + eps)
    b = mp - a * mI
    return m(a) * I + m(b)


def processar(rgb, sombras, altas, alvo):
    x = rgb.astype(np.float32) / 255
    Y = np.maximum(x @ np.float32([0.2126, 0.7152, 0.0722]), 1e-4)
    lY = np.log2(Y)
    pequeno = cv2.resize(lY, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    base = guiado(pequeno, pequeno, RAIO, 0.05)        # "mapa de luz" (RAIO*8 px na resolução cheia)
    base = cv2.resize(base.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    base = guiado(lY, base, 9, 0.02)                    # refina na resolução cheia seguindo as bordas
    # metade região, metade o próprio ponto (suavizado sem perder borda): uma superfície inteira
    # (porta, parede) recebe a mesma luz, então não aparece faixa clara ao lado do cabelo (halo)
    perto = guiado(lY, lY, 4, 0.01)
    b = 0.5 * base + 0.5 * perto
    la, lh = np.log2(alvo), np.log2(0.80)
    ganho = np.where(b < la, (la - b) * sombras, 0.0)                # clareia o escuro
    ganho = np.minimum(ganho, 1.3)                                     # no máximo +1,3 EV
    ganho -= np.where(b > lh, (b - lh) * altas, 0.0)                   # segura o estourado
    # pixels quase pretos (cabelo, sombra dura) clareiam menos: evita cabelo avermelhado e ruído
    ganho = np.where(ganho > 0, ganho * np.clip((Y - 0.02) / 0.13, 0.25, 1.0), ganho)
    # o que já é claro (parede, porta) nunca é clareado, seja qual for a região: acaba com o halo
    ganho = np.where(ganho > 0, ganho * np.clip((0.72 - Y) / 0.27, 0.0, 1.0), ganho)
    novo = np.exp2(lY + ganho)
    # proteção final: o que já era quase branco não passa de 1 (rolloff suave em vez de clip)
    novo = np.where(novo > 0.9, 0.9 + (1 - np.exp(-(novo - 0.9) / 0.1)) * 0.1, novo)
    razao = (novo / Y)[..., None]
    # ao clarear, a cor não ganha saturação extra: mistura uma parte do aumento como cinza
    cinza = novo[..., None]
    out = x * razao
    k = np.clip((razao - 1) * 0.35, 0, 0.3)
    out = out * (1 - k) + cinza * k
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)


def quadro(v, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--saida")
    ap.add_argument("--sombras", type=float, default=0.45)
    ap.add_argument("--altas", type=float, default=0.35)
    ap.add_argument("--alvo", type=float, default=0.50)
    ap.add_argument("--teste", nargs=3, metavar=("VIDEO", "T", "JPG"))
    a = ap.parse_args()
    if a.teste:
        v, t, jpg = a.teste
        f = quadro(v, float(t))
        g = processar(f, a.sombras, a.altas, a.alvo)
        cv2.imwrite(jpg, cv2.cvtColor(np.hstack([f, g])[::2, ::2], cv2.COLOR_RGB2BGR))
        return
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip().split("\n")[0].strip(",")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", fps, "-i", "-", "-i", a.video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                            "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", a.saida],
                           stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        enc.stdin.write(processar(np.frombuffer(b, np.uint8).reshape(H, W, 3), a.sombras, a.altas, a.alvo).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print(f"ok {a.saida} ({n} quadros)", file=sys.stderr)


if __name__ == "__main__":
    main()
