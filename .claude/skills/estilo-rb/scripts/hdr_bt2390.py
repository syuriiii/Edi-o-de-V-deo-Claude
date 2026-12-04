#!/usr/bin/env python3
"""HDR (iPhone HLG/Dolby Vision base HLG) -> SDR Rec.709 com tone mapping BT.2390 (ITU-R BT.2390, EETF).
É o mesmo tipo de conversão que editores como o CapCut ("converter espaço de cor → Rec.709 SDR"), o
libplacebo/mpv e o DaVinci fazem: em vez do hable (que achata contraste e lava a cor), o BT.2390 mantém
sombras, meios e cores como gravados e só "dobra" suavemente (joelho) o que passa do branco do SDR.

Por que existe: o caminho oficial é `libplacebo=tonemapping=bt.2390` (skill ffmpeg-hdr-color do
damionrashford/media-os), mas ele precisa de GPU/Vulkan; no Vulkan por software (lavapipe) sai com
blocos/manchas. Aqui a fórmula é a mesma, em numpy, sem GPU.

Etapas por quadro:
 1. zscale: HLG -> luz linear de tela (OOTF para tela de 1000 nits), primárias BT.2020 -> BT.709
 2. EETF BT.2390 na luminância, no domínio PQ: 1000 nits -> pico do SDR (--pico, padrão 203 nits = branco
    de referência do HDR). Abaixo do joelho fica igual. RGB escalado pela mesma razão (matiz preservado).
 3. Gamut: o que sai do Rec.709 é trazido para dentro sem mudar o matiz.
 4. Codifica Rec.709 (BT.1886, gama 2,4) e marca o arquivo como bt709.

Uso:
  python3 hdr_bt2390.py brutos/IMG.MOV --saida sdr_2390/IMG.mp4 [--pico 203] [--gama 2.4]
  python3 hdr_bt2390.py --teste brutos/IMG.MOV 2.0 quadro.png
"""
import argparse
import subprocess
import sys

import numpy as np

W, H = 1080, 1920
M1, M2 = 2610 / 16384, 2523 / 4096 * 128
C1, C2, C3 = 3424 / 4096, 2413 / 4096 * 32, 2392 / 4096 * 32


def pq(nits):
    y = np.clip(nits / 10000.0, 0, 1) ** M1
    return ((C1 + C2 * y) / (1 + C3 * y)) ** M2


def pq_inv(e):
    e = np.clip(e, 0, 1) ** (1 / M2)
    return 10000.0 * (np.maximum(e - C1, 0) / (C2 - C3 * e)) ** (1 / M1)


def eetf(nits, lw=1000.0, lmax=203.0):
    """ITU-R BT.2390-x, EETF (sem elevação de preto). nits -> nits"""
    pw = pq(np.float64(lw))
    e1 = pq(nits) / pw
    maxl = pq(np.float64(lmax)) / pw
    ks = 1.5 * maxl - 0.5
    t = (e1 - ks) / (1 - ks)
    p = ((2 * t ** 3 - 3 * t ** 2 + 1) * ks + (t ** 3 - 2 * t ** 2 + t) * (1 - ks)
         + (-2 * t ** 3 + 3 * t ** 2) * maxl)
    e2 = np.where(e1 < ks, e1, p)
    return pq_inv(np.minimum(e2, maxl) * pw)


def mapear(lin, pico, gama, desat):
    """lin: (3,H,W) RGB linear Rec.709, 1.0 = 1000 nits -> RGB uint8 (H,W,3) Rec.709"""
    r, g, b = lin[0], lin[1], lin[2]
    Y = np.maximum(0.2126 * r + 0.7152 * g + 0.0722 * b, 1e-7)
    nits = Y * 1000.0
    novo = eetf(nits, 1000.0, pico) / pico                       # 0..1 no SDR
    razao = (novo / Y).astype(np.float32)
    rgb = np.stack([r, g, b], -1) * razao[..., None]
    # dessatura de leve só o que foi muito comprimido (luminária, reflexo): evita brilho "neon"
    comp = np.clip(1 - novo / np.maximum(nits / pico, 1e-6), 0, 1)[..., None] * desat
    rgb = rgb * (1 - comp) + novo[..., None] * comp
    # gamut: negativos (fora do 709) e >1 trazidos para dentro mantendo matiz
    mn = rgb.min(-1, keepdims=True)
    rgb = np.where(mn < 0, (rgb - mn) * (novo[..., None] / np.maximum(novo[..., None] - mn, 1e-6)), rgb)
    mx = rgb.max(-1, keepdims=True)
    rgb = np.where(mx > 1, novo[..., None] + (rgb - novo[..., None]) * np.clip((1 - novo[..., None]) / np.maximum(mx - novo[..., None], 1e-6), 0, 1), rgb)
    v = np.clip(rgb, 0, 1) ** (1 / gama)
    return (v * 255 + 0.5).astype(np.uint8)


def ler_cmd(src, extra_ss=None):
    c = ["ffmpeg", "-v", "error"]
    if extra_ss is not None:
        c += ["-ss", str(extra_ss)]
    c += ["-i", src, "-vf", f"scale={W}:{H}:flags=lanczos,zscale=t=linear:npl=1000:tin=arib-std-b67,"
          "format=gbrpf32le,zscale=p=bt709", "-f", "rawvideo", "-pix_fmt", "gbrpf32le"]
    return c


def para_rgb(buf):
    a = np.frombuffer(buf, np.float32).reshape(3, H, W)
    return np.stack([a[2], a[0], a[1]])   # gbrp -> r,g,b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--saida")
    ap.add_argument("--pico", type=float, default=203.0, help="nits do HDR que viram o branco do SDR")
    ap.add_argument("--gama", type=float, default=2.4)
    ap.add_argument("--desat", type=float, default=0.5)
    ap.add_argument("--teste", nargs=3, metavar=("VIDEO", "T", "PNG"))
    a = ap.parse_args()
    if a.teste:
        v, t, png = a.teste
        buf = subprocess.run(ler_cmd(v, float(t)) + ["-frames:v", "1", "-"], capture_output=True).stdout
        from PIL import Image
        Image.fromarray(mapear(para_rgb(buf), a.pico, a.gama, a.desat)).save(png)
        return
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip().split("\n")[0].strip(",")
    dec = subprocess.Popen(ler_cmd(a.video) + ["-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", fps, "-i", "-", "-i", a.video, "-map", "0:v", "-map", "1:a:0", "-c:v", "libx264",
                            "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                            "-c:a", "aac", "-b:a", "256k", a.saida], stdin=subprocess.PIPE)
    n, tam = 0, 3 * H * W * 4
    while True:
        b = dec.stdout.read(tam)
        if len(b) < tam:
            break
        enc.stdin.write(mapear(para_rgb(b), a.pico, a.gama, a.desat).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print(f"ok {a.saida} ({n} quadros)", file=sys.stderr)


if __name__ == "__main__":
    main()
