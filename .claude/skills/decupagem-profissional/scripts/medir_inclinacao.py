#!/usr/bin/env python3
"""Mede se o take está torto (pela linha vertical mais forte do fundo: parede, porta, painel, quina).

  medir_inclinacao.py takes <video1> [video2 ...] [--t 3] [--folha inclinacao.jpg]
      → ângulo de cada take + folha com a linha achada desenhada (CONFIRA A FOLHA: a linha tem que estar
        num elemento que é vertical de verdade — parede, porta, batente —, não no braço/camisa/persiana)
  medir_inclinacao.py projeto <pasta do projeto>
      → para cada take usado no decupado: inclinação do ORIGINAL (3 quadros do trecho, linhas fortes do fundo)
        × rot aplicado → rot sugerido. Rode ANTES de renderizar o final (e sempre que a conferência acusar TORTO).
  medir_inclinacao.py curva <video> <t0> <t1> [--passo 0.4]
      → [[t, graus], ...] suavizado, para "rot" variando no tempo (câmera na mão que vai entortando)

Sinal: + = topo inclinado para a ESQUERDA. O valor vai direto em "rot" do cortes (config {"rot": {"arq": graus}}
ou no clipe). Regra: |ângulo| < 0,7° deixa como está; até ~4,5° corrige; acima disso prefira outro take
(corrigir muito exige zoom e o fundo parece distorcido).
"""
import argparse
import io
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw


def quadro(v, t):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1",
                        "-vf", "scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")


def melhor_vertical(im, centro=False, colunas=None):
    """centro=True: só os 60% do meio (nas bordas a lente grande-angular entorta as verticais).
    colunas: (x0, x1) — só procura linhas nessa faixa de colunas."""
    g = np.asarray(im.convert("L")).astype(float)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = (np.abs(gx) > 18) & (np.abs(gx) > 2.5 * np.abs(gy)); m[:, :25] = 0; m[:, -25:] = 0
    if centro:
        m[:, :int(m.shape[1] * 0.2)] = 0; m[:, int(m.shape[1] * 0.8):] = 0
    if colunas:
        m[:, :max(0, int(colunas[0]))] = 0; m[:, int(colunas[1]):] = 0
    ys, xs = np.nonzero(m)
    H, W = g.shape; best = (0, 0.0, 0)
    for th in np.arange(-7, 7.01, 0.1):
        xp = xs - (ys - H / 2) * np.tan(np.radians(th))
        h, _ = np.histogram(xp, bins=W, range=(0, W)); h = np.convolve(h, [1, 1, 1], "same")
        k = h.argmax()
        if h[k] > best[0]:
            best = (int(h[k]), float(th), int(k))
    return best   # (força, graus, x)


_FACE = None


def rosto(im):
    """(x, y, w, h) do maior rosto, ou None (OpenCV 4; sem OpenCV → None)."""
    global _FACE
    try:
        import cv2
        if _FACE is None:
            _FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        W = im.size[0]
        fs = _FACE.detectMultiScale(np.asarray(im.convert("L")), 1.1, 6, minSize=(W // 14, W // 14))
        return tuple(int(v) for v in max(fs, key=lambda r: r[2] * r[3])) if len(fs) else None
    except Exception:
        return None


def inclinacao_fundo(im, pessoa=None):
    """Ângulo do FUNDO (+ = topo para a esquerda; vai direto em "rot").
    Mede só bordas fortes e longas (parede, porta, vidro, armário, ripas), e — se acha o rosto — só da altura do
    queixo para cima, sem a cabeça: abaixo disso as bordas do braço/camisa/sofá enganam.
    Responde só se 2+ linhas distintas concordam (±1°). Devolve (graus, nº de linhas) ou (None, n)."""
    im = im.resize((540, 960)); g = np.asarray(im.convert("L")).astype(float); H, W = g.shape
    r = rosto(im)
    if r:
        x, y, w, h = r
        g = g[:min(H, int(y + 1.1 * h))]
    Hs = g.shape[0]
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = (np.abs(gx) > 30) & (np.abs(gx) > 3 * np.abs(gy)); m[:, :20] = 0; m[:, -20:] = 0
    if r:
        m[:, max(0, int(x - 0.35 * w)):int(x + 1.35 * w)] = 0
    ys, xs = np.nonzero(m)
    if len(xs) < 50 or Hs < 200:
        return None, 0
    angs = np.arange(-7, 7.01, 0.1)
    R = np.array([np.convolve(np.histogram(xs - (ys - Hs / 2) * np.tan(np.radians(t)), bins=W, range=(0, W))[0],
                              [1, 1, 1], "same") for t in angs])
    linhas = []
    for _ in range(8):
        i, j = np.unravel_index(R.argmax(), R.shape)
        if R[i, j] < 0.5 * Hs:
            break
        linhas.append(float(angs[i])); R[:, max(0, j - 12):j + 12] = 0
    if len(linhas) < 2:
        return None, len(linhas)
    melhor = max(([v for v in linhas if abs(v - c) <= 1.0] for c in linhas), key=len)
    return (float(np.median(melhor)), len(melhor)) if len(melhor) >= 2 else (None, len(linhas))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="modo", required=True)
    p = sp.add_parser("takes"); p.add_argument("videos", nargs="+"); p.add_argument("--t", type=float, default=3)
    p.add_argument("--folha", default="inclinacao.jpg")
    p = sp.add_parser("projeto"); p.add_argument("pasta")
    p = sp.add_parser("curva"); p.add_argument("video"); p.add_argument("t0", type=float); p.add_argument("t1", type=float)
    p.add_argument("--passo", type=float, default=0.4)
    a = ap.parse_args()
    if a.modo == "projeto":
        P = os.path.abspath(os.path.expanduser(a.pasta))
        rel = json.load(open(os.path.join(P, "final", "decupado_relatorio.json")))["segmentos_detalhe"]
        cfg = json.load(open(os.path.join(P, "trabalho", "cortes.json"))).get("config", {})
        F = {f["arq"]: f["arquivo"] for f in json.load(open(os.path.join(P, "trabalho", "frases.json")))["frases"]}
        print("trecho\ttake\tini-fim\taplicado\toriginal\tsugerido")
        for i, s in enumerate(rel):   # trecho a trecho: a câmera na mão muda de inclinação dentro do mesmo take
            k = s["arq"]
            angs = [g for g, n in (inclinacao_fundo(quadro(s.get("arquivo") or F[k], s["ini"] + (s["fim"] - s["ini"]) * fr))
                                   for fr in (0.2, 0.5, 0.8)) if g is not None]
            ap_ = s.get("rot", cfg.get("rot", {}).get(str(k), 0))
            ap_ = "curva" if isinstance(ap_, list) else float(ap_ or 0)
            ref = f"{i + 1}\t{k}\t{s['ini']:.2f}-{s['fim']:.2f}\t{ap_}"
            if not angs:
                print(f"{ref}\t?\t(sem linha forte: decida olhando)")
                continue
            med = float(np.median(angs)); sug = 0.0 if abs(med) < 0.7 else round(med, 1)
            av = "" if ap_ == "curva" or abs(ap_ - sug) < 1.0 else "  <-- AJUSTAR (rot no clipe)"
            if max(angs) - min(angs) > 1.5:
                av += "  (inclinação muda dentro do trecho: use curva)"
            if abs(sug) > 4.5:
                av += "  (muito torto: prefira outro take)"
            print(f"{ref}\t{med:+.1f}\t{sug:+.1f}{av}")
        return
    if a.modo == "curva":
        ts = list(np.arange(a.t0, a.t1 + 1e-6, a.passo)); th = []
        for t in ts:
            n, g, _ = melhor_vertical(quadro(a.video, t)); th.append(g if n > 40 else np.nan)
        th = np.array(th)
        m = np.array([np.nanmedian(th[max(0, i - 2):i + 3]) for i in range(len(th))])
        m = np.clip(np.where(np.isnan(m), np.nanmedian(th), m), -6, 6)
        print(json.dumps([[round(float(t), 2), round(float(g), 2)] for t, g in zip(ts, m)]))
        print("(curva ruidosa = linha trocando de objeto; confira quadros e, se oscilar, use um valor fixo)")
        return
    tiles = []
    for v in a.videos:
        im = quadro(v, a.t); n, g, x = melhor_vertical(im)
        d = ImageDraw.Draw(im); t = np.tan(np.radians(g))
        d.line([(x - 480 * t, 0), (x + 480 * t, 960)], fill=(0, 255, 0), width=3)
        nome = os.path.basename(v)
        d.rectangle([0, 0, 540, 34], fill=(0, 0, 0)); d.text((6, 8), f"{nome}  {g:+.1f} graus  (forca {n})", fill=(255, 255, 0))
        tiles.append(im.resize((270, 480)))
        ac = "ok" if abs(g) < 0.7 else ("corrigir" if abs(g) <= 4.5 else "TROCAR TAKE (muito torto)")
        if n < 40:
            ac = "linha fraca: decida olhando a folha"
        print(f"{nome}\t{g:+.1f}\t{ac}")
    cols = min(6, len(tiles)); rows = (len(tiles) + cols - 1) // cols
    folha = Image.new("RGB", (270 * cols, 480 * rows))
    for i, t in enumerate(tiles):
        folha.paste(t, (270 * (i % cols), 480 * (i // cols)))
    folha.save(a.folha, quality=88)
    print(f"folha: {a.folha}  (olhe: a linha verde tem que estar numa vertical de verdade)")


if __name__ == "__main__":
    main()
