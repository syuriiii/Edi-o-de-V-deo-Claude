#!/usr/bin/env python3
"""Ícones 3D animados (tile de app com espessura, brilho e sombra realista) para o legendar.py.

Uso no destaques.json (tempos no vídeo decupado):
  "icones": [
    {"nome": "Claude", "glifo": "claude.png", "fundo": ["#F4EDE4", "#E9DFD2"], "cor": "#D97757",
     "t": 19.26, "sai": 21.30, "x": 270},
    {"nome": "Muse", "texto": "M", "fundo": ["#8B5CF6", "#EC4899"], "cor": "#FFFFFF", "t": 20.10, "sai": 21.40}
  ]
  glifo = PNG (silhueta; a cor vem de "cor", ou "cor": "original" para manter as cores do PNG) em assets/icones/ ou caminho; "texto" = letra no lugar do glifo.
  Entrada (0,45 s): gira de 75° no eixo Y até 0 com pop (escala com leve overshoot), sobe 60 px e aparece.
  Durante: flutua ±6 px e balança ±6° em 3D. Saída (0,28 s): encolhe, gira e some.
  O som de entrada (pop_whoosh) entra no plano de SFX do legendar.py. A legenda normal some enquanto há ícone.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA_ICONES = os.path.join(AQUI, "..", "assets", "icones")
FONTE_ROTULO = os.path.join(AQUI, "..", "fontes", "Montserrat-Bold.ttf")
FONTE_LETRA = os.path.join(AQUI, "..", "fontes", "CreatoDisplay-ExtraBold.otf")

TILE = 230                    # lado do tile em px (vídeo 1080x1920)
ESPESSURA = 12                # "lateral" do tile (profundidade)
CANVAS = 440
Y_PADRAO = 1210               # centro do tile (faixa dos destaques)
ENTRA, SAI = 0.45, 0.28
SOMBRA = [(0, 4, 3, .30), (0, 14, 12, .30), (0, 30, 28, .28)]   # (ox, oy, desfoque, opacidade)


def _cor(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _ease_out_back(p, s=1.9):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def _ease_out(p):
    return 1 - (1 - p) ** 3


def _ease_in(p):
    return p ** 2


def _arredondado(lado, raio):
    m = Image.new("L", (lado * 4, lado * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado * 4 - 1, lado * 4 - 1], raio * 4, fill=255)
    return m.resize((lado, lado), Image.LANCZOS)


def montar_tile(spec):
    """RGBA do ícone parado (tile + espessura + glifo + brilho), centrado num canvas CANVAS×CANVAS."""
    c1, c2 = _cor(spec["fundo"][0]), _cor(spec["fundo"][-1])
    raio = int(TILE * 0.23)
    forma = _arredondado(TILE, raio)
    g = np.linspace(0, 1, TILE)[:, None, None]
    grad = (np.array(c1)[None, None] * (1 - g) + np.array(c2)[None, None] * g) * np.ones((TILE, TILE, 3))
    face = Image.fromarray(grad.astype(np.uint8)).convert("RGBA")
    face.putalpha(forma)

    # glifo
    original = spec.get("cor") == "original"          # "cor": "original" mantém as cores do PNG
    cor = (255, 255, 255) if original else _cor(spec.get("cor", "#FFFFFF"))
    lado_g = int(TILE * spec.get("escala_glifo", 0.56))
    if spec.get("glifo"):
        p = spec["glifo"] if os.path.isabs(spec["glifo"]) else os.path.join(PASTA_ICONES, spec["glifo"])
        gl = Image.open(p).convert("RGBA")
        gl = gl.crop(gl.getbbox())
        f = lado_g / max(gl.size)
        gl = gl.resize((max(1, round(gl.width * f)), max(1, round(gl.height * f))), Image.LANCZOS)
        a = gl.split()[3]
        gl_rgb = gl if original else None
    else:
        gl_rgb = None
        fonte = ImageFont.truetype(FONTE_LETRA, int(lado_g * 1.15))
        tx = spec.get("texto", spec["nome"][:1])
        bb = fonte.getbbox(tx)
        a = Image.new("L", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
        ImageDraw.Draw(a).text((2 - bb[0], 2 - bb[1]), tx, font=fonte, fill=255)
    if gl_rgb is not None:
        gimg = gl_rgb
    else:
        gimg = Image.new("RGBA", a.size, cor + (0,))
        gimg.putalpha(a)
    sombra_g = Image.new("RGBA", a.size, (0, 0, 0, 0))
    sombra_g.putalpha(a.point(lambda v: int(v * .22)))
    pos = ((TILE - a.width) // 2, (TILE - a.height) // 2)
    face.alpha_composite(sombra_g.filter(ImageFilter.GaussianBlur(3)), (pos[0], pos[1] + 3))
    face.alpha_composite(gimg, pos)

    # brilho (vidro) na metade de cima + borda clara fina
    brilho = Image.new("L", (TILE, TILE), 0)
    ImageDraw.Draw(brilho).ellipse([-TILE * .35, -TILE * .95, TILE * 1.35, TILE * .42], fill=60)
    brilho = Image.composite(brilho.filter(ImageFilter.GaussianBlur(10)), Image.new("L", brilho.size, 0), forma)
    luz = Image.new("RGBA", (TILE, TILE), (255, 255, 255, 0))
    luz.putalpha(brilho)
    face.alpha_composite(luz)
    borda = Image.new("L", (TILE, TILE), 0)
    ImageDraw.Draw(borda).rounded_rectangle([1, 1, TILE - 2, TILE - 2], raio, outline=70, width=2)
    lb = Image.new("RGBA", (TILE, TILE), (255, 255, 255, 0))
    lb.putalpha(borda)
    face.alpha_composite(lb)

    # espessura: camadas escurecidas embaixo da face
    out = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x0 = y0 = (CANVAS - TILE) // 2
    lado_cor = tuple(int(v * .58) for v in c2)
    for k in range(ESPESSURA, 0, -1):
        sh = 1 - .25 * (k / ESPESSURA)
        cam = Image.new("RGBA", (TILE, TILE), tuple(int(v * sh) for v in lado_cor) + (0,))
        cam.putalpha(forma)
        out.alpha_composite(cam, (x0, y0 + k))
    out.alpha_composite(face, (x0, y0))
    return out


def _coefs(dst, src):
    """coeficientes de Image.PERSPECTIVE que levam pontos de saída (dst) para a entrada (src)."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def girar_y(im, graus, escala=1.0, dist=900.0):
    w, h = im.size
    cx, cy = w / 2, h / 2
    th = math.radians(graus)
    dst = []
    for x, y in [(0, 0), (w, 0), (w, h), (0, h)]:
        X, Y = (x - cx) * escala, (y - cy) * escala
        Xr, Z = X * math.cos(th), X * math.sin(th)
        f = dist / (dist + Z)
        dst.append((cx + Xr * f, cy + Y * f))
    return im.transform((w, h), Image.PERSPECTIVE, _coefs(dst, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)


class Icone:
    def __init__(self, spec, idx=0, total=1):
        self.spec = spec
        self.t0 = float(spec["t"])
        self.t1 = float(spec.get("sai", self.t0 + 2.0))
        passo = 280
        self.x = spec.get("x", 540 + (idx - (total - 1) / 2) * passo)
        self.y = spec.get("y", Y_PADRAO)
        self.base = montar_tile(spec)
        self.fase = idx * 1.3
        f = ImageFont.truetype(FONTE_ROTULO, 40)
        bb = f.getbbox(spec["nome"])
        r = Image.new("L", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), 0)
        ImageDraw.Draw(r).text((20 - bb[0], 20 - bb[1]), spec["nome"], font=f, fill=255)
        self.rotulo = r

    def ativo(self, t):
        return self.t0 <= t <= self.t1 + SAI

    def estado(self, t):
        p = min(1.0, max(0.0, (t - self.t0) / ENTRA))
        esc = 0.25 + 0.75 * _ease_out_back(p)
        rot = 75 * (1 - _ease_out(p))
        dy = 60 * (1 - _ease_out(p))
        al = min(1.0, (t - self.t0) / 0.12)
        u = t - self.t0 + self.fase
        dy += 6 * math.sin(2 * math.pi * u / 1.7) * _ease_out(p)
        rot += 6 * math.sin(2 * math.pi * u / 2.3) * _ease_out(p)
        if t > self.t1:
            q = min(1.0, (t - self.t1) / SAI)
            esc *= 1 - .45 * _ease_in(q)
            rot -= 35 * _ease_in(q)
            dy += 30 * _ease_in(q)
            al *= 1 - q
        return esc, rot, dy, max(0.0, al)

    def compor(self, fr, t):
        if not self.ativo(t):
            return
        esc, rot, dy, al = self.estado(t)
        if al <= 0.01:
            return
        im = girar_y(self.base, rot, esc)
        a = np.asarray(im.split()[3]).astype(np.float32) / 255 * al
        rgb = np.asarray(im)[..., :3].astype(np.float32)
        x0 = int(round(self.x - CANVAS / 2))
        y0 = int(round(self.y + dy - CANVAS / 2))
        _compor_rgba(fr, rgb, a, x0, y0, sombra=True)
        # rótulo (nome) embaixo, com sombra suave
        ra = np.asarray(self.rotulo).astype(np.float32) / 255 * al
        rx = int(round(self.x - self.rotulo.width / 2))
        ry = int(round(self.y + TILE / 2 + ESPESSURA + 18 + dy * .6))
        _compor_rgba(fr, np.full(ra.shape + (3,), 255, np.float32), ra, rx, ry, sombra=True, leve=True)


def _recorte(fr, x0, y0, h, w):
    H, W = fr.shape[:2]
    a0, b0 = max(0, y0), max(0, x0)
    a1, b1 = min(H, y0 + h), min(W, x0 + w)
    return a0, a1, b0, b1, a0 - y0, b0 - x0


def _compor_rgba(fr, rgb, a, x0, y0, sombra=True, leve=False):
    h, w = a.shape
    if sombra:
        am = Image.fromarray((a * 255).astype(np.uint8))
        camadas = [(0, 3, 4, .45)] if leve else SOMBRA
        for ox, oy, bl, op in camadas:
            s = np.asarray(am.filter(ImageFilter.GaussianBlur(bl))).astype(np.float32) / 255 * op
            A0, A1, B0, B1, sy, sx = _recorte(fr, x0 + ox, y0 + oy, h, w)
            if A1 <= A0 or B1 <= B0:
                continue
            reg = fr[A0:A1, B0:B1].astype(np.float32)
            fr[A0:A1, B0:B1] = (reg * (1 - s[sy:sy + A1 - A0, sx:sx + B1 - B0, None])).astype(np.uint8)
    A0, A1, B0, B1, sy, sx = _recorte(fr, x0, y0, h, w)
    if A1 <= A0 or B1 <= B0:
        return
    aa = a[sy:sy + A1 - A0, sx:sx + B1 - B0, None]
    reg = fr[A0:A1, B0:B1].astype(np.float32)
    fr[A0:A1, B0:B1] = (reg * (1 - aa) + rgb[sy:sy + A1 - A0, sx:sx + B1 - B0] * aa).astype(np.uint8)


def montar_icones(D):
    specs = D.get("icones", [])
    return [Icone(s, i, len(specs)) for i, s in enumerate(specs)]
