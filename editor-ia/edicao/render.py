"""Compositor único: planos de câmera (com zoom suave) + fotos + legenda → um encode só, quadro exato.

Imagem: cada plano lê a câmera em (tempo_mestre + offset), aplica a conversão de cor padrão e o zoom
subpixel. Som: vem pronto do mix (mestre) — mesmo número de quadros, então nunca dessincroniza.
"""
import math
import subprocess

import numpy as np
from PIL import Image

from .multicam import tempo_cam
from .fotos import Cartela, Foto, Mural, _afim, _ease
from .util import filtro_cor, sonda

SOBRA = 1.25  # a câmera é lida 25% maior que a saída, para o zoom não perder nitidez


def _zoom(pl, k, fps, socos):
    """Zoom do quadro k do plano: base (aberto/fechado), push/pull lento e 'soco' nos destaques."""
    z = pl["zoom"]
    n = max(pl["n"], 1)
    prog = k / n
    if isinstance(z, str):  # "push:1.0-1.08" / "pull:1.1-1.0"
        a, b = [float(v) for v in z.split(":")[1].split("-")]
        val = a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * prog))
    else:
        val = float(z)
    t = (pl["q0"] + k) / fps
    for s in socos:  # soco de zoom: +6% em 0,12 s, volta em 0,35 s
        d = t - s
        if 0 <= d < 0.47:
            val *= 1 + 0.06 * (_ease(d / 0.12) if d < 0.12 else 1 - _ease((d - 0.12) / 0.35))
    return val


def _leitor(cam, src, n, W, H, fps):
    info = sonda(cam["arq"])
    w, h = int(W * SOBRA) // 2 * 2, int(H * SOBRA) // 2 * 2
    vf = (f"{filtro_cor(info)},fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={w}:{h},format=rgb24")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tempo_cam(cam, src):.4f}", "-i", cam["arq"],
                          "-frames:v", str(n), "-vf", vf, "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    tam = w * h * 3
    ult = None
    for _ in range(n):
        b = p.stdout.read(tam)
        if len(b) == tam:
            ult = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        yield ult if ult is not None else np.zeros((h, w, 3), np.uint8)
    p.stdout.close()
    p.wait()


def renderizar(planos, fotos, mc, W, H, fps, total_quadros, audio, saida, ass=None, socos=(), cfg_cam=None,
               rascunho=False):
    vf = [f"ass={ass}"] if ass else []
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
         "-i", "-", "-i", audio, "-map", "0:v", "-map", "1:a", *(["-vf", ",".join(vf)] if vf else []),
         "-c:v", "libx264", "-preset", "veryfast" if rascunho else "medium", "-crf", "23" if rascunho else "17",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    centros = (cfg_cam or {}).get("centro", {})
    fotos_ativas = []
    for f in fotos:  # f: {q0, n, arq, fase, estilo}
        fotos_ativas.append(f)
    escritos, ultimo_cam = 0, None
    for pl in planos:
        if "cartela" in pl:
            ct = Cartela(pl["cartela"], W, H, fps, pl["n"] / fps, ultimo_cam, pl.get("fundo"))
            for k in range(pl["n"]):
                out = ct.quadro(k)
                enc.stdin.write(np.ascontiguousarray(out).tobytes())
                escritos += 1
            continue
        cam = mc["cameras"][pl["cam"]]
        cx, cy = centros.get(str(pl["cam"]), [0.5, 0.5])
        for k, fr in enumerate(_leitor(cam, pl["src"], pl["n"], W, H, fps)):
            q = pl["q0"] + k
            z = _zoom(pl, k, fps, socos)
            m = 0.5 / max(z, 1.0)                     # metade da janela visível (fração da imagem)
            img = _afim(Image.fromarray(fr), W, H, z / SOBRA, min(max(cx, m), 1 - m), min(max(cy, m), 1 - m))
            ultimo_cam = img
            rgb = None
            for f in fotos_ativas:
                if f["q0"] <= q < f["q0"] + f["n"]:
                    if "obj" not in f:
                        f["obj"] = (Mural([f["arq"], *f.get("vizinhas", [])], W, H, fps, f["n"] / fps, f["q0"], f.get("fundo"))
                                    if f.get("estilo") == "mural" else
                                    Foto(f["arq"], W, H, fps, f["n"] / fps, f.get("fase", "depois"), f.get("estilo"), f.get("fundo")))
                    fo, a = f["obj"].quadro(q - f["q0"])
                    base = np.asarray(img, np.float32) if rgb is None else rgb
                    rgb = base * (1 - a) + fo * a
                elif "obj" in f and q >= f["q0"] + f["n"]:
                    del f["obj"]
            out = np.asarray(img) if rgb is None else rgb.astype(np.uint8)
            enc.stdin.write(np.ascontiguousarray(out).tobytes())
            escritos += 1
    while escritos < total_quadros:  # nunca deveria acontecer; garante duração = áudio
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        escritos += 1
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("encode falhou")
    return saida
