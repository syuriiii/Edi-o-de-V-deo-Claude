"""Gera as texturas de fundo (papel amassado, preto riscado, laranja, caderno, noite, trama). Uso: texturas.py pasta"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 1400, 2400; R = np.random.default_rng(5); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def nuvem(esc, s=0):
    a = R.random((H // esc + 2, W // esc + 2)) * 255
    return np.asarray(Image.fromarray(a.astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5
def grao(f): return R.normal(0, f, (H, W)).astype(np.float32)
def amassado(n):  # dobras de papel: degraus locais de luz
    s = np.zeros((H, W), np.float32)
    for _ in range(n):
        a = R.uniform(0, np.pi); cx, cy = R.uniform(0, W), R.uniform(0, H); L = R.uniform(150, 600)
        d = (xx - cx) * np.sin(a) - (yy - cy) * np.cos(a); u = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)
        d = d + 25 * np.sin(u / 130 + a * 7)
        m = np.exp(-(u / L) ** 2)
        s += R.choice([-1, 1]) * m * np.tanh(d / 5) * np.exp(-np.abs(d) / R.uniform(12, 60))
    return s
def grade(p, g): return ((xx % p < g) | (yy % p < g)).astype(np.float32)
def luz(px=.5, py=.45, f=1.): return np.exp(-(((xx / W - px) / .62) ** 2 + ((yy / H - py) / .6) ** 2) * f)
def salva(n, c): Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f"{out}/{n}.png", compress_level=1)
def cor(v, rgb): return v[..., None] * np.array(rgb, np.float32)
am = amassado(70)
salva("papel", cor((150 + 80 * luz()) + am * 7 + nuvem(90) * 16 + grao(5) - grade(70, 3) * 62, (1, 1, .985)))
salva("caderno", cor((140 + 85 * luz()) + am * 5 + nuvem(120) * 18 + grao(5) - grade(74, 3) * 20, (.93, 1, 1.02)))
k = np.clip(xx / W * .75 + (1 - yy / H) * .4 + nuvem(400) * .3, 0, 1)[..., None]
lar = np.array([118, 44, 6]) * (1 - k) + np.array([232, 156, 34]) * k
salva("laranja", lar + (nuvem(60) * 10 + grao(6) + grade(56, 2) * 20)[..., None])
g = np.clip(luz(.5, .47, 1.5) * 1.12, 0, 1)[..., None]
salva("amarelo", np.array([92, 48, 0]) * (1 - g) + np.array([240, 176, 16]) * g + (am * 2 + nuvem(60) * 9 + grao(5))[..., None])
def riscos(n, forca):
    s = np.zeros((H, W), np.float32)
    for _ in range(n):
        a = R.uniform(0, np.pi); cx, cy = R.uniform(0, W), R.uniform(0, H); L = R.uniform(20, 240)
        d = (xx - cx) * np.sin(a) - (yy - cy) * np.cos(a); u = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)
        s += forca * R.uniform(.2, 1) * (np.abs(d) < 1.2) * np.exp(-(u / L) ** 2)
    return s
man = np.clip(nuvem(300) + nuvem(90) * .5 + nuvem(12) * .25 - .22, 0, 1)
rk = riscos(45, 60)
salva("preto", cor(27 + 8 * luz() + man * 95 + rk * .6 + grao(4), (1, 1, 1)))
salva("noite", cor(9 + 9 * luz() + man * 42 + rk * .3 + grao(2.5), (.55, .9, 1.15)))
salva("risco", cor(rk * 1.1 + np.clip(grao(9), 0, 40) + np.clip(nuvem(200), 0, 1) * 26, (1, 1, 1)))
# trama fina de impressão por cima de tudo (alfa)
w, h = 1080, 1920; y, x = np.mgrid[0:h, 0:w]
t = (np.cos(x * 2 * np.pi / 6) * np.cos(y * 2 * np.pi / 6)); a = np.clip(-t, 0, 1) * 34
Image.fromarray(np.dstack([np.zeros((h, w, 3)), a]).astype(np.uint8), "RGBA").save(f"{out}/trama.png")
