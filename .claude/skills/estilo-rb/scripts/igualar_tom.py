#!/usr/bin/env python3
"""Iguala o TOM de todos os clipes de um vídeo (mesmo gravados com câmeras/luzes/qualidades diferentes).

Como um colorista faz num talking head, ele iguala pelo que importa e ignora o "conteúdo" da cena:
  1. BRANCO   - balanço de branco pelas superfícies neutras (parede, teto, mármore)
  2. PELE     - luminosidade e saturação da pele do rosto iguais às do clipe de referência
  3. CONTRASTE - pontos de preto/branco suaves para nenhum clipe ficar lavado ou estourado
Gera um LUT 3D (.cube) por clipe e aplica com ffmpeg (lut3d). Opcional: limpeza de ruído
e nitidez leve para clipes de qualidade pior.

Uso:
  python3 igualar_tom.py sdr_bruto/*.mp4 --saida sdr/ [--referencia sdr_bruto/IMG_1766.mp4 | foto.jpg]
                         [--forca 0.8] [--calor 1.0] [--limpar-ruido]

--referencia : clipe ou imagem com o tom desejado. Sem ela, escolhe sozinho o clipe "mais típico".
--forca      : quanto aproximar da referência (0–1). 0.8 = natural.
--calor      : R/B do branco final (1.0 neutro; 1.02 um pouco mais quente).
"""
import argparse
import json
import os
import subprocess

import numpy as np

N = 33  # tamanho do LUT


# ---------------------------------------------------------------- cor
def srgb_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def rgb_lab(rgb):  # rgb 0..1 (N,3)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = srgb_lin(rgb) @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def lab_rgb(lab):
    fy = (lab[:, 0] + 16) / 116
    fx, fz = fy + lab[:, 1] / 500, fy - lab[:, 2] / 200
    f = np.stack([fx, fy, fz], 1)
    xyz = np.where(f > 0.2069, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    return lin_srgb(xyz @ Mi.T)


# ---------------------------------------------------------------- amostragem
def quadros(path, n=5):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".jpg", ".jpeg", ".png", ".webp"):
        tempos = [0]
    else:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  path], capture_output=True, text=True).stdout.strip() or 1)
        tempos = [d * (k + 0.5) / n for k in range(n)]
    px = []
    for t in tempos:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf",
                            "scale=540:960", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(r) == 540 * 960 * 3:
            px.append(np.frombuffer(r, np.uint8).reshape(960, 540, 3))
    return px


_CASCADE = None


def rostos(fr):
    """caixas de rosto (OpenCV Haar). Pega só o miolo do rosto (bochechas/testa), sem cabelo/óculos."""
    global _CASCADE
    import cv2
    if _CASCADE is None:
        _CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)
    fs = _CASCADE.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
    out = []
    for x, y, w, h in fs:
        out.append(fr[y + int(h * 0.45):y + int(h * 0.85), x + int(w * 0.2):x + int(w * 0.8)].reshape(-1, 3))
    return out


def medir(frames, ganhos=None):
    p = np.concatenate([f.reshape(-1, 3) for f in frames]).astype(float) / 255
    mx, mn = p.max(1), p.min(1)
    L = p @ [0.2126, 0.7152, 0.0722]
    neutro = (L > 0.62) & (L < 0.98) & ((mx - mn) / (mx + 1e-6) < 0.25)
    branco = p[neutro].mean(0) if neutro.sum() > 300 else None
    if ganhos is None and branco is not None:   # pele é medida já com o branco neutralizado
        ganhos = branco.mean() / branco
    g = ganhos if ganhos is not None else np.ones(3)
    face = [r for f in frames for r in rostos(f)]
    pele_L = pele_C = None
    if face:
        q = np.clip(np.concatenate(face).astype(float) / 255 * g, 0, 1)
        lab = rgb_lab(q)
        C = np.hypot(lab[:, 1], lab[:, 2])
        ok = (lab[:, 0] > 25) & (lab[:, 0] < 92) & (C > 8) & (lab[:, 1] > 0)   # pele: tons quentes, sem brilho/sombra
        if ok.sum() > 150:
            pele_L, pele_C = float(np.median(lab[ok, 0])), float(np.median(C[ok]))
    return {"branco": branco, "pele_L": pele_L, "pele_C": pele_C, "rostos": len(face),
            "p_preto": float(np.percentile(L, 1.5)), "p_branco": float(np.percentile(L, 99))}


# ---------------------------------------------------------------- transformação
def transformar(rgb, m, ref, forca, calor):
    """rgb (N,3) 0..1 -> rgb corrigido. Mesma função gera o LUT e a medição de conferência."""
    out = rgb.copy()
    # 1. branco
    if m["branco"] is not None:
        alvo = np.array([calor, 1 + (calor - 1) / 3, 1.0])
        alvo = alvo / alvo.mean() * m["branco"].mean()
        g = 1 + (alvo / m["branco"] - 1) * min(1, forca + 0.1)
        out = out * g
    lab = rgb_lab(np.clip(out, 0, 1))
    # 2. pele: exposição (curva gama no L, ancorada em preto e branco) e saturação
    if m["pele_L"] is not None and ref["pele_L"] is not None:
        dl = np.clip((ref["pele_L"] - m["pele_L"]) * forca, -9, 9)
        x = np.clip(m["pele_L"] / 100, 0.05, 0.95)
        gam = np.log(np.clip((m["pele_L"] + dl) / 100, 0.05, 0.95)) / np.log(x)
        lab[:, 0] = 100 * np.clip(lab[:, 0] / 100, 0, 1) ** gam
    if m["pele_C"] and ref["pele_C"]:
        k = 1 + (np.clip(ref["pele_C"] / m["pele_C"], 0.8, 1.2) - 1) * forca
        lab[:, 1:] *= k
    out = lab_rgb(lab)
    # 3. pontos de preto/branco suaves (evita lavado/estourado), metade do caminho até a referência
    pb, pw = m["p_preto"], m["p_branco"]
    rb, rw = ref["p_preto"], ref["p_branco"]
    nb = pb + (np.clip(rb, 0, 0.12) - pb) * 0.5 * forca
    nw = pw + (np.clip(rw, 0.9, 1.0) - pw) * 0.5 * forca
    out = (out - pb) / max(1e-3, pw - pb) * (nw - nb) + nb
    return np.clip(out, 0, 1)


def escrever_cube(path, m, ref, forca, calor):
    g = np.linspace(0, 1, N)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")   # .cube: R varia mais rápido
    rgb = np.stack([r.ravel(), gg.ravel(), b.ravel()], 1)
    out = transformar(rgb, m, ref, forca, calor)
    with open(path, "w") as f:
        f.write(f"TITLE \"igualar_tom\"\nLUT_3D_SIZE {N}\n")
        f.writelines(f"{x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--referencia")
    ap.add_argument("--forca", type=float, default=0.8)
    ap.add_argument("--calor", type=float, default=1.0)
    ap.add_argument("--limpar-ruido", action="store_true", help="hqdn3d leve + nitidez leve (clipes fracos)")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    med = {v: medir(quadros(v)) for v in a.videos}
    if a.referencia:
        ref = medir(quadros(a.referencia))
        nome_ref = a.referencia
    else:  # clipe mais "típico": pele mais próxima da mediana do grupo
        ok = [v for v in a.videos if med[v]["pele_L"] is not None]
        mL = np.median([med[v]["pele_L"] for v in ok])
        mC = np.median([med[v]["pele_C"] for v in ok])
        nome_ref = min(ok, key=lambda v: abs(med[v]["pele_L"] - mL) / 10 + abs(med[v]["pele_C"] - mC) / 5)
        ref = med[nome_ref]
    # a referência também tem o branco neutralizado (o "tom" alvo é: branco neutro + pele da referência)
    print("referência:", os.path.basename(nome_ref),
          f"pele L={ref['pele_L']:.1f} C={ref['pele_C']:.1f}" if ref["pele_L"] else "")
    rel = {"referencia": os.path.basename(nome_ref), "clipes": {}}
    for v in a.videos:
        m = med[v]
        cube = os.path.join(a.saida, os.path.splitext(os.path.basename(v))[0] + ".cube")
        escrever_cube(cube, m, ref, a.forca, a.calor)
        vf = f"lut3d=file='{cube}':interp=tetrahedral"
        if a.limpar_ruido:
            vf = "hqdn3d=1.5:1.5:4:4," + vf + ",unsharp=5:5:0.4"
        dest = os.path.join(a.saida, os.path.basename(v))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", vf, "-c:v", "libx264", "-preset", "fast",
                        "-crf", "16", "-c:a", "copy", dest], check=True)
        depois = medir(quadros(dest))
        rel["clipes"][os.path.basename(v)] = {
            "pele_L": [round(m["pele_L"] or 0, 1), round(depois["pele_L"] or 0, 1)],
            "pele_C": [round(m["pele_C"] or 0, 1), round(depois["pele_C"] or 0, 1)],
            "branco_RB": [round(m["branco"][0] / m["branco"][2], 3) if m["branco"] is not None else None,
                          round(depois["branco"][0] / depois["branco"][2], 3) if depois["branco"] is not None
                          else None]}
        print(os.path.basename(v), "antes→depois", rel["clipes"][os.path.basename(v)], flush=True)
    json.dump(rel, open(os.path.join(a.saida, "tom_relatorio.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
