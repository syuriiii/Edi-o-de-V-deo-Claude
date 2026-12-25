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
import os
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


def trilha(dets, fixo=None, fps_a=3.0, planos=None):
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
    # cada plano (entre dois cortes) é tratado sozinho: nada de interpolar/suavizar atravessando um corte
    planos = np.zeros(n, int) if planos is None else np.asarray(planos)
    for pl in np.unique(planos):
        m = np.flatnonzero(planos == pl)
        if np.isnan(xs[m]).mean() > 0.5:   # orador fora do quadro na maior parte do plano → contraplano nos ouvintes
            ouv = [p[0] for q in m for p in dets[q] if p[2] < 0.6]   # quem está sentado
            xs[m] = float(np.mean(ouv)) if ouv else 0.5; ys[m] = 0.0; hs[m] = 9.0
        for a, padrao in ((xs, np.nanmedian(xs) if (~np.isnan(xs)).any() else 0.5), (ys, 0.2), (hs, 9.0)):
            seg = a[m]; ok = ~np.isnan(seg)
            if not ok.any():
                seg[:] = padrao
            else:
                seg[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), seg[ok])
            a[m] = [np.median(seg[max(0, i - 3):i + 4]) for i in range(len(seg))]
    return xs, ys, hs


def mentorados(dets, xs, k):
    """pessoas SENTADAS à esquerda do orador (cabeça na altura de quem está sentado; fora quem está em pé atrás do
    vidro) na amostra k → (centro_x, topo_y, largura). Quem está meio escondido atrás do monitor nem sempre é
    detectado: com uma pessoa só, o recorte se estende para o lado esquerdo dela (onde fica o colega de mesa)."""
    ps = [p for p in dets[k] if p[2] < 0.62 and p[1] > 0.40 and p[0] < xs[k] - 0.08]
    if not ps:
        return None
    ps = sorted(ps, key=lambda p: -p[2])[:2]
    if len(ps) == 1:
        x0, x1 = ps[0][0] - 0.30, ps[0][0] + 0.12
    else:
        x0 = min(p[0] - 0.12 for p in ps); x1 = max(p[0] + 0.12 for p in ps)
    return (x0 + x1) / 2, min(p[1] for p in ps), x1 - x0


def aplicar_ouvintes(dets, xs, ys, hs, intervalos, w, h, fps_a=3.0):
    """troca o alvo para os mentorados dentro de cada intervalo (s); devolve os intervalos que deram certo."""
    feitos = []
    for a, b in intervalos:
        ks = [k for k in range(len(dets)) if a <= k / fps_a < b]
        grupos = [g for g in (mentorados(dets, xs, k) for k in ks) if g]
        if not ks or len(grupos) < 0.6 * len(ks):     # mentorados não aparecem no bruto aqui → fica no orador
            continue
        cx = float(np.median([g[0] for g in grupos])); top = float(np.median([g[1] for g in grupos]))
        larg = float(np.median([g[2] for g in grupos]))
        ch = np.clip(larg * w / (W_OUT / H_OUT) * 1.15, h / 1.45, h)   # cabe o grupo com folga
        for k in ks:
            xs[k] = cx; ys[k] = top - 0.05; hs[k] = ch * 0.75 / h       # hs → altura do recorte (ver alvo_ch)
        feitos.append((a, b))
    return feitos


def camera(alvo, fps_amostra, fps, n_frames, zona=0.06, vel_max=0.35, cortes_f=()):
    """câmera virtual: só anda quando o alvo sai da zona morta; velocidade limitada (fração da largura/s).
    Em cada corte (cortes_f = quadros) ela pula direto para o alvo do plano novo."""
    t_a = np.arange(len(alvo)) / fps_amostra
    t_f = np.arange(n_frames) / fps
    a = np.interp(t_f, t_a, alvo)
    # alvo do plano = amostras do próprio plano (sem misturar com o plano anterior na interpolação)
    bordas = [0] + sorted(int(q) for q in cortes_f if 0 < q < n_frames) + [n_frames]
    for b0, b1 in zip(bordas[:-1], bordas[1:]):
        dentro = [k for k in range(len(alvo)) if b0 <= t_a[k] * fps < b1]
        if dentro:
            a[b0:b1] = np.interp(t_f[b0:b1], t_a[dentro], alvo[dentro])
    reinicio = set(bordas[1:-1])
    c = np.empty(n_frames); c[0] = a[0]; v = 0.0
    for i in range(1, n_frames):
        if i in reinicio:
            c[i] = a[i]; v = 0.0
            continue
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
    ap.add_argument("--cortes", default="", help="tempos dos cortes (s, separados por vírgula): a câmera recomeça em cada um")
    ap.add_argument("--ouvintes", default="", help="intervalos a-b (s) para cortar para os mentorados na mesa")
    a = ap.parse_args()
    w, h, fps, d = info(a.entrada)
    n = int(round(d * fps))
    cache = a.saida + ".dets.json"          # detecção é a parte lenta: guarda para refazer só o enquadramento
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(a.entrada):
        dets = [[tuple(p) for p in q] for q in json.load(open(cache))]
    else:
        dets = detectar(a.entrada, w, h)
        json.dump([[list(map(float, p)) for p in q] for q in dets], open(cache, "w"))
    cortes = [float(x) for x in a.cortes.split(",") if x.strip()]
    planos = [sum(1 for c in cortes if c <= k / 3.0) for k in range(len(dets))]
    cf = [round(c * fps) for c in cortes]
    xs, ys, hs = trilha(dets, a.fixo, planos=planos)
    pedidos = [tuple(map(float, x.split("-"))) for x in a.ouvintes.split(",") if "-" in x]
    feitos = aplicar_ouvintes(dets, xs, ys, hs, pedidos, w, h)
    if pedidos:
        print("contraplanos nos mentorados:", ", ".join(f"{x:.1f}-{y:.1f}" for x, y in feitos) or "nenhum",
              f"({len(pedidos) - len(feitos)} cancelados: mentorados fora do quadro)")
    cf = sorted(set(cf + [round(t * fps) for ab in feitos for t in ab]))
    ch_max = int(h / a.zoom)
    if int(ch_max * W_OUT / H_OUT) > w:
        sys.exit("vídeo estreito demais para reenquadrar")
    # zoom adaptativo: orador ocupa ~75% da altura do recorte; no máximo 1,45x além do --zoom
    alvo_ch = np.clip(hs * h / 0.75, ch_max / 1.45, ch_max)
    cx = camera(xs, 3.0, fps, n, cortes_f=cf)
    cy = camera(ys, 3.0, fps, n, zona=0.05, vel_max=0.2, cortes_f=cf)
    chs = camera(alvo_ch / h, 3.0, fps, n, zona=0.04, vel_max=0.15, cortes_f=cf) * h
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
