#!/usr/bin/env python3
"""Look "cor original do Drive/celular": deixa os takes com as MESMAS cores que a cliente vê no Drive
(o vídeo original do iPhone exibido no celular), em vez do tom amarelado/saturado de um tonemap genérico.

Dois modos:
 1) APRENDER com um print: a cliente manda um print do vídeo aberto no Drive. O script acha o quadro
    correspondente, alinha os dois (OpenCV ORB + homografia), ajusta uma transformação de cor suave
    (modelo restrito em Lab: curva de brilho + saturação + balanço por faixa de luz;
    não inventa matiz, então cores que não aparecem no print, como o vermelho do Papai Noel, continuam certas) e grava um LUT .cube.
      python3 look_drive.py --aprender print.jpg --clipes sdr_hable/*.mp4 --cube assets/look_drive.cube
 2) APLICAR o LUT (o mesmo para todos os takes, porque a transformação do Drive é fixa):
      python3 look_drive.py --aplicar assets/look_drive.cube sdr_hable/*.mp4 --saida sdr/ [--forca 1.0]

Os clipes de entrada devem ser os SDR feitos com tonemap hable a 100 nits (MANUAL §6 passo 2):
  zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv
"""
import argparse
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from igualar_tom import rgb_lab  # noqa: E402

N = 33


def dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                                capture_output=True, text=True).stdout.strip() or 0)


def quadro(v, t, w=1080, h=1920):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(h, w, 3) if len(r) == w * h * 3 else None


def recorte_video(img):
    """tira as barras pretas/da interface do print (linhas quase pretas em cima e embaixo)"""
    lin = img.mean((1, 2))
    ok = np.flatnonzero(lin > 40)
    return img[ok[0] + 4:ok[-1] - 4] if len(ok) else img


CL = np.array([5, 15, 25, 35, 45, 55, 65, 75, 85, 95.0])   # centros das faixas de luz (L*)


def ajustar_lab(lx, ly):
    """modelo restrito em Lab (não inventa matiz): por faixa de L ->
       curva de brilho L'(L), saturação s(L) (a,b multiplicados) e balanço oa(L), ob(L) (a,b somados)."""
    Lp, sat, oa, ob, w = [], [], [], [], []
    for c in CL:
        m = np.abs(lx[:, 0] - c) < 7
        n = m.sum()
        w.append(n)
        if n < 300:
            Lp.append(np.nan); sat.append(np.nan); oa.append(np.nan); ob.append(np.nan)
            continue
        Lp.append(np.median(ly[m, 0]))
        A = np.concatenate([lx[m, 1], lx[m, 2]])
        X = np.stack([A, np.r_[np.ones(n), np.zeros(n)], np.r_[np.zeros(n), np.ones(n)]], 1)
        k = np.linalg.lstsq(X, np.concatenate([ly[m, 1], ly[m, 2]]), rcond=None)[0]
        sat.append(np.clip(k[0], 0.7, 1.0)); oa.append(np.clip(k[1], -8, 8)); ob.append(np.clip(k[2], -10, 10))
    def preencher(v, borda):
        v = np.array(v, float)
        ok = ~np.isnan(v)
        return np.interp(CL, CL[ok], v[ok]) if ok.any() else np.full(len(CL), borda)
    Lp = preencher(Lp, 0)
    Lp = np.maximum.accumulate(np.clip(Lp, 0, 100))            # brilho sempre crescente
    return {"L": Lp, "sat": preencher(sat, 1.0), "oa": preencher(oa, 0), "ob": preencher(ob, 0)}


def transf(rgb, mo):
    from igualar_tom import lab_rgb
    lab = rgb_lab(np.clip(rgb, 0, 1))
    L = lab[:, 0]
    xs, ys = np.r_[0, CL, 100], np.r_[0, mo["L"], max(mo["L"][-1], 100 * 0.97)]
    s = np.interp(L, CL, mo["sat"])
    preto = np.clip(L / 10, 0, 1)                               # preto e branco puros não ganham cor
    branco = np.clip((100 - L) / 4, 0, 1)
    out = np.stack([np.interp(L, xs, ys),
                    lab[:, 1] * s + np.interp(L, CL, mo["oa"]) * preto * branco,
                    lab[:, 2] * s + np.interp(L, CL, mo["ob"]) * preto * branco], 1)
    return np.clip(lab_rgb(out), 0, 1)


def aprender(a):
    import cv2
    ref = recorte_video(cv2.imread(a.aprender))
    orb, bf = cv2.ORB_create(6000), cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    kr, dr = orb.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)

    def casar(f):
        kf, df = orb.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None)
        if df is None:
            return 0, None
        m = bf.match(dr, df)
        if len(m) < 12:
            return 0, None
        H, mk = cv2.findHomography(np.float32([kr[x.queryIdx].pt for x in m]),
                                   np.float32([kf[x.trainIdx].pt for x in m]), cv2.RANSAC, 3)
        return (int(mk.sum()) if mk is not None else 0), H
    # 1. busca grossa (todos os clipes, a cada 0,4 s) e fina (±0,4 s a cada quadro)
    melhor = (0, None, None)
    for v in a.clipes:
        for t in np.arange(0.1, max(0.2, dur(v) - 0.05), 0.4):
            f = quadro(v, t)
            if f is not None and (s := casar(f)[0]) > melhor[0]:
                melhor = (s, v, t)
    _, v, t0 = melhor
    best = (0, None, None)
    for t in np.arange(max(0, t0 - 0.4), t0 + 0.4, 1 / 30):
        f = quadro(v, t)
        if f is not None:
            s, H = casar(f)
            if s > best[0]:
                best = (s, f, H)
    s, f, H = best
    print(f"quadro achado: {os.path.basename(v)} ~{t0:.2f}s ({s} pontos casados)")
    w = cv2.warpPerspective(ref, H, (f.shape[1], f.shape[0]))
    k = cv2.erode(cv2.warpPerspective(np.ones(ref.shape[:2], np.uint8), H, (f.shape[1], f.shape[0])),
                  np.ones((25, 25))) > 0
    x = cv2.GaussianBlur(f, (0, 0), 2)[k][:, ::-1].astype(float) / 255
    y = cv2.GaussianBlur(w, (0, 0), 2)[k][:, ::-1].astype(float) / 255
    i = np.random.default_rng(0).choice(len(x), min(300000, len(x)), replace=False)
    x, y = x[i], y[i]
    lx, ly = rgb_lab(x), rgb_lab(y)
    ok = np.ones(len(lx), bool)
    for _ in range(3):   # ajusta, descarta os 10% piores (bordas em movimento, reflexos) e reajusta
        modelo = ajustar_lab(lx[ok], ly[ok])
        e = np.linalg.norm(rgb_lab(transf(x, modelo)) - ly, axis=1)
        ok = e < np.percentile(e, 90)
    dE = lambda p, q: np.median(np.linalg.norm(rgb_lab(p) - rgb_lab(q), axis=1))  # noqa: E731
    print(f"diferença para o print (ΔE mediano): antes {dE(x, y):.1f} → depois {dE(transf(x, modelo), y):.1f}")
    print("modelo:", {k: [round(float(v), 2) for v in vv] for k, vv in modelo.items()})
    g = np.linspace(0, 1, N)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
    grade = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], 1)
    out = transf(grade, modelo)
    os.makedirs(os.path.dirname(os.path.abspath(a.cube)), exist_ok=True)
    with open(a.cube, "w") as fh:
        fh.write(f'TITLE "look_drive"\nLUT_3D_SIZE {N}\n')
        fh.writelines(f"{p:.6f} {q:.6f} {r:.6f}\n" for p, q, r in out)
    print("LUT:", a.cube)


def aplicar(a):
    os.makedirs(a.saida, exist_ok=True)
    cube = a.aplicar
    if a.forca < 1:   # mistura com a identidade
        lin = [l for l in open(cube) if l[:1].isdigit() or l[:1] == "-" or l[:1] == "."]
        v = np.loadtxt(lin)
        g = np.linspace(0, 1, N)
        b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
        ident = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], 1)
        v = ident + (v - ident) * a.forca
        cube = os.path.join(a.saida, "look_drive_mix.cube")
        with open(cube, "w") as fh:
            fh.write(f'TITLE "look_drive {a.forca}"\nLUT_3D_SIZE {N}\n')
            fh.writelines(f"{p:.6f} {q:.6f} {r:.6f}\n" for p, q, r in v)
    for v in a.videos:
        dest = os.path.join(a.saida, os.path.basename(v))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"lut3d=file='{cube}':interp=tetrahedral",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "copy", dest], check=True)
        print("ok", dest, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aprender", help="print do vídeo no Drive/celular")
    ap.add_argument("--clipes", nargs="+", help="(aprender) clipes SDR hable onde procurar o quadro")
    ap.add_argument("--cube", default="look_drive.cube")
    ap.add_argument("--aplicar", help="(aplicar) LUT .cube")
    ap.add_argument("videos", nargs="*")
    ap.add_argument("--saida")
    ap.add_argument("--forca", type=float, default=1.0)
    a = ap.parse_args()
    if a.aprender:
        aprender(a)
    if a.aplicar:
        aplicar(a)


if __name__ == "__main__":
    main()
