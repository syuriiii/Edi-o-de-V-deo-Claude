#!/usr/bin/env python3
"""Recorta a pessoa (RobustVideoMatting) só nos trechos em que algo passa atrás dela.
recorte.py <projeto>              -> alpha.mp4 (resto do vídeo fica preto, economiza minutos)
recorte.py <projeto> --foto a.jpg -> a.png com fundo transparente, para o meio rosto de papel
Modelo: bash estilo-uchoa/scripts/instalar.sh"""
import sys, os, json, subprocess, argparse, numpy as np, onnxruntime as ort, cv2
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--foto"); a = ap.parse_args(); P = os.path.abspath(os.path.expanduser(a.projeto))
M = os.path.expanduser("~/.cache/estilo-uchoa/rvm_resnet50_fp32.onnx")
if not os.path.exists(M): sys.exit("falta o modelo: rode estilo-uchoa/scripts/instalar.sh")
so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 4; ss = ort.InferenceSession(M, so, providers=["CPUExecutionProvider"])
def passo(im, rec, dr): x = (im[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]; _, p, *r = ss.run(None, {"src": x, **{f"r{i+1}i": rec[i] for i in range(4)}, "downsample_ratio": np.array([dr], np.float32)}); return p[0, 0], r
zero = lambda: [np.zeros([1, 1, 1, 1], np.float32)] * 4
if a.foto:
    im = cv2.imread(os.path.join(P, a.foto)); e = min(1, 1600 / max(im.shape[:2])); im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA); r = zero()
    for _ in range(4): m, r = passo(im, r, min(1, 512 / max(im.shape[:2])))
    o = os.path.join(P, os.path.splitext(a.foto)[0] + ".png"); cv2.imwrite(o, np.dstack([im, (m * 255).astype(np.uint8)])); print(o); sys.exit()
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.py"), P, "--so-plano"], check=True)
sys.argv = ["x", P, "--so-plano"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import render as R
W, H = 720, 1280; usa = np.zeros(R.NF, bool)
for b in R.BL:
    if b["fundo"] == "fala" and (b.get("atras") or b.get("icone")): usa[b["f0"]:b["f1"]] = 1
for x, z, _ in R.TOPOS: usa[x:z + 9] = 1
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv420p", f"{P}/alpha.mp4"], stdin=subprocess.PIPE)
f = 0; print(f"{usa.sum()} de {R.NF} quadros precisam de recorte")
while f < R.NF:
    g = f
    while g < R.NF and usa[g] == usa[f]: g += 1
    if not usa[f]: enc.stdin.write(bytes(W * H) * (g - f))
    else:
        c = R.Clipe(R.V.get("fala", "fala.mp4"), f / 30 - .002, g - f, W, H); r = zero(); im = c.prox()
        for _ in range(3): _, r = passo(im, r, .4)  # aquece a memória no 1º quadro
        for k in range(g - f): m, r = passo(im, r, .4); enc.stdin.write((m * 255).clip(0, 255).astype(np.uint8).tobytes()); im = c.prox()
        c.fim()
    f = g
enc.stdin.close(); enc.wait(); print("pronto alpha.mp4")
