#!/usr/bin/env python3
"""Reenquadra um vídeo HORIZONTAL para o painel de baixo (1080×1236) seguindo o orador.

Orador = pessoa detectada (Faster R-CNN do torchvision) com a cabeça mais alta no quadro (está em pé),
com continuidade em relação à posição anterior. A "câmera virtual" tem zona morta e movimento suave,
para não ficar tremendo atrás de cada gesto.

Uso: python3 reenquadrar.py entrada.mp4 saida.mp4 [--zoom 1.0] [--alvo-x 0.5,0.4 ...]
  --zoom   >1 aproxima (1.0 = altura inteira do quadro)
  --fixo   x fixo (0..1) em vez de seguir (ex.: plano parado)
"""
import argparse
import json
import subprocess
import sys

import numpy as np

W_OUT, H_OUT = 1080, 1236


def info(f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:format=duration", "-of", "json", f],
                                  capture_output=True, text=True).stdout)
    s = r["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(r["format"]["duration"])


def detectar(f, w, h, amostra_fps=3.0):
    import torch
    from torchvision.models.detection import (FasterRCNN_MobileNet_V3_Large_FPN_Weights as Wt,
                                              fasterrcnn_mobilenet_v3_large_fpn as F)
    torch.set_num_threads(max(1, (__import__("os").cpu_count() or 4)))
    m = F(weights=Wt.DEFAULT).eval()
    sw, sh_ = 640, int(640 * h / w)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps={amostra_fps},scale={sw}:{sh_}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, sh_, sw, 3)
    out = []
    with torch.no_grad():
        for i in range(0, len(fr), 8):
            lote = [torch.from_numpy(x.copy()).permute(2, 0, 1).float() / 255 for x in fr[i:i + 8]]
            for r in m(lote):
                ps = []
                for b, l, s in zip(r["boxes"].numpy(), r["labels"].numpy(), r["scores"].numpy()):
                    if l == 1 and s > 0.6:
                        x1, y1, x2, y2 = b / [sw, sh_, sw, sh_]
                        if y2 - y1 > 0.30:          # ignora gente pequena ao fundo (atrás do vidro)
                            ps.append(((x1 + x2) / 2, y1, y2 - y1))
                out.append(ps)
    return out


def trilha(dets, fixo=None, fps_a=3.0):
    """x/y da cabeça e altura do orador por amostra. Orador ausente > 1 s → enquadra os ouvintes (plano aberto)."""
    n = len(dets)
    if fixo is not None:
        return np.full(n, fixo), np.full(n, 0.2), np.full(n, 1.0)
    xs, ys, hs, prev = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan), None
    for i, ps in enumerate(dets):
        if ps:
            # em pé = cabeça alta e corpo grande; continuidade pesa pouco (não pode travar em quem está sentado)
            def custo(p):
                return p[1] - 0.6 * p[2] + (0.25 * abs(p[0] - prev) if prev is not None else 0)
            p = min(ps, key=custo)
            prev = p[0]; xs[i], ys[i], hs[i] = p
    if (~np.isnan(hs)).any():   # escolheu alguém bem menor que o orador → ausente
        ruim = hs < 0.75 * np.nanmedian(hs)
        xs[ruim] = ys[ruim] = hs[ruim] = np.nan
    # buracos longos: plano aberto nos ouvintes (centro das pessoas detectadas)
    falta = np.isnan(xs); k = 0
    while k < n:
        if falta[k]:
            e = k
            while e < n and falta[e]:
                e += 1
            if (e - k) / fps_a > 1.0:
                for q in range(k, e):
                    if dets[q]:
                        xs[q] = float(np.mean([p[0] for p in dets[q]]))
                    ys[q] = 0.0; hs[q] = 9.0          # hs alto = sem zoom
            k = e
        else:
            k += 1
    for a, padrao in ((xs, 0.5), (ys, 0.2), (hs, 9.0)):
        ok = ~np.isnan(a)
        if not ok.any():
            a[:] = padrao
        else:
            a[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), a[ok])
    med = lambda a: np.array([np.median(a[max(0, i - 3):i + 4]) for i in range(n)])  # noqa: E731
    return med(xs), med(ys), med(hs)


def camera(alvo, fps_amostra, fps, n_frames, zona=0.06, vel_max=0.35):
    """câmera virtual: só anda quando o alvo sai da zona morta; velocidade limitada (fração da largura/s)."""
    t_a = np.arange(len(alvo)) / fps_amostra
    t_f = np.arange(n_frames) / fps
    a = np.interp(t_f, t_a, alvo)
    c = np.empty(n_frames); c[0] = a[0]; v = 0.0
    for i in range(1, n_frames):
        erro = a[i] - c[i - 1]
        desejo = 0.0 if abs(erro) < zona else (erro - np.sign(erro) * zona) * 2.5
        desejo = np.clip(desejo, -vel_max, vel_max)
        v += (desejo - v) * 0.12                    # aceleração suave
        c[i] = c[i - 1] + v / fps
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("saida")
    ap.add_argument("--zoom", type=float, default=1.0); ap.add_argument("--fixo", type=float)
    a = ap.parse_args()
    w, h, fps, d = info(a.entrada)
    n = int(round(d * fps))
    dets = detectar(a.entrada, w, h)
    xs, ys, hs = trilha(dets, a.fixo)
    ch_max = int(h / a.zoom)
    if int(ch_max * W_OUT / H_OUT) > w:
        sys.exit("vídeo estreito demais para reenquadrar")
    # zoom adaptativo: orador ocupa ~75% da altura do recorte; no máximo 1,45x além do --zoom
    alvo_ch = np.clip(hs * h / 0.75, ch_max / 1.45, ch_max)
    cx = camera(xs, 3.0, fps, n)
    cy = camera(ys, 3.0, fps, n, zona=0.05, vel_max=0.2)
    chs = camera(alvo_ch / h, 3.0, fps, n, zona=0.04, vel_max=0.15) * h
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.entrada, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_OUT}x{H_OUT}",
                            "-r", f"{fps}", "-i", "-", "-i", a.entrada, "-map", "0:v", "-map", "1:a?",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", a.saida], stdin=subprocess.PIPE)
    import cv2
    tam = w * h * 3
    for i in range(n):
        b = dec.stdout.read(tam)
        if len(b) < tam:
            break
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        j = min(i, n - 1)
        ch = int(min(max(chs[j], 100), h)); cw = min(int(ch * W_OUT / H_OUT), w)
        x0 = int(np.clip(cx[j] * w - cw / 2, 0, w - cw))
        y0 = int(np.clip(cy[j] * h - 0.10 * ch, 0, h - ch))
        q = cv2.resize(np.ascontiguousarray(f[y0:y0 + ch, x0:x0 + cw]), (W_OUT, H_OUT),
                       interpolation=cv2.INTER_AREA if ch >= H_OUT else cv2.INTER_CUBIC)
        enc.stdin.write(q.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"PRONTO: {a.saida} (seguindo o orador, zoom adaptativo)")


if __name__ == "__main__":
    main()
