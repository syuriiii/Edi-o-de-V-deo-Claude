"""Destaque "atrás dele, vindo para fora" (texto de cinema com profundidade).

A frase nasce ATRÁS da pessoa (o corpo dela tampa as letras), sai para o lado livre do quadro girando em 3D
(placa em perspectiva que se abre para a câmera) e assenta ao lado dela, legível, com sombra no fundo.
A pessoa fica sempre na frente do texto: recorte por quadro com Robust Video Matting (ONNX, CPU).
Fonte da referência (máquina de escrever, Cutive): linha pequena colada em cima da grande, com respiro curto.
"""
import math
import os
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .util import ASSETS

MODELO = os.path.expanduser("~/.cache/editor-ia/rvm_mobilenetv3_fp32.onnx")
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
_sessao = None


def _rvm():
    global _sessao
    if _sessao is None:
        import onnxruntime as ort
        if not os.path.exists(MODELO):
            os.makedirs(os.path.dirname(MODELO), exist_ok=True)
            urllib.request.urlretrieve(URL, MODELO)
        _sessao = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
    return _sessao


def _e(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def _coef(src, dst):
    """Coeficientes de Image.PERSPECTIVE que levam dst (saída) → src (entrada)."""
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    return np.linalg.solve(np.array(m, float), np.array(src, float).reshape(8))


def _quebra(txt, maximo):
    linhas, atual = [], ""
    for w in txt.split():
        if atual and len(atual) + 1 + len(w) > maximo:
            linhas.append(atual)
            atual = w
        else:
            atual = (atual + " " + w).strip()
    return linhas + ([atual] if atual else [])


class Destaque3D:
    def __init__(self, linhas, W, H, fps, n):
        self.W, self.H, self.fps, self.n = W, H, fps, n
        cima, baixo = (linhas + [""])[:2] if len(linhas) > 1 else ["", linhas[0]]
        fonte = os.path.join(ASSETS, "fontes", "Cutive-Regular.ttf")
        grandes = _quebra(baixo.upper(), 11)
        sb = int(min(H * 0.095, W * 0.36 / (0.8 * max(len(g) for g in grandes))))
        sc = int(sb * 0.46)
        fb, fc = ImageFont.truetype(fonte, sb), ImageFont.truetype(fonte, sc)
        esp_c = sc * 0.16
        larg_c = sum(fc.getlength(c) for c in cima.upper()) + esp_c * max(0, len(cima) - 1)
        larg = int(max([fb.getlength(g) for g in grandes] + [larg_c]) + sb * 0.6)
        alt = int(sb * 1.12 * len(grandes) + (sc * 1.1 if cima else 0) + sb * 0.6)
        txt = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        y = int(sb * 0.3)
        if cima:   # linha pequena com espaçamento largo, cor de papel, colada em cima da grande
            x = (larg - larg_c) / 2
            for c in cima.upper():
                d.text((x, y), c, font=fc, fill=(236, 229, 211, 255))
                x += fc.getlength(c) + esp_c
            y += int(sc * 1.08)
        for g in grandes:
            d.text(((larg - fb.getlength(g)) / 2, y - sb * 0.04), g, font=fb, fill=(255, 255, 255, 255))
            y += int(sb * 1.0)
        a = np.asarray(txt.split()[3], np.float32) / 255
        sombra = Image.fromarray((a * 200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sb * 0.14))
        self.txt, self.sombra = txt, sombra
        self.lado, self.cx_pessoa, self.y_alvo = None, 0.5, 0.3
        self.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4

    def _mascara(self, rgb):
        h, w = self.H, self.W
        pw, ph = (960, 540) if w >= h else (540, 960)
        x = np.asarray(Image.fromarray(rgb).resize((pw, ph), Image.BILINEAR), np.float32).transpose(2, 0, 1)[None] / 255
        _, pha, *self.r = _rvm().run(None, {"src": x, "r1i": self.r[0], "r2i": self.r[1], "r3i": self.r[2], "r4i": self.r[3],
                                            "downsample_ratio": np.array([0.5], np.float32)})
        m = Image.fromarray((pha[0, 0] * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        return np.asarray(m, np.float32)[..., None] / 255

    def _decidir_lugar(self, m):
        """Lado com mais espaço livre na faixa da cabeça/ombro; altura = onde a pessoa ainda não está."""
        W, H = self.W, self.H
        col = m[..., 0].mean(0)
        xs = np.arange(W)
        self.cx_pessoa = float((col * xs).sum() / max(col.sum(), 1e-6)) / W
        faixa = m[int(H * 0.08):int(H * 0.55), :, 0]
        livre_e = 1 - faixa[:, : W // 2].mean()
        livre_d = 1 - faixa[:, W // 2:].mean()
        self.lado = 1 if livre_d >= livre_e else -1
        self.y_alvo = 0.34

    def aplicar(self, rgb, k):
        """rgb: quadro da câmera (H, W, 3) uint8. Devolve o quadro com o destaque composto (uint8)."""
        m = self._mascara(rgb)
        if self.lado is None:
            self._decidir_lugar(m)
        else:   # corte de câmera no meio do destaque: se ele mudou de lugar, a frase muda de lado junto
            col = m[..., 0].mean(0)
            cxp = float((col * np.arange(self.W)).sum() / max(col.sum(), 1e-6)) / self.W
            if abs(cxp - self.cx_pessoa) > 0.12:
                self._decidir_lugar(m)
        W, H, t, dur = self.W, self.H, k / self.fps, self.n / self.fps
        p = _e(t / 0.75)                                         # saída de trás dele
        sai = min(1.0, max(0.0, (dur - t) / 0.35))
        tw, th = self.txt.size
        x_fim = W * (0.5 + self.lado * 0.27)
        x_ini = W * self.cx_pessoa
        cx = x_ini + (x_fim - x_ini) * p + self.lado * W * 0.012 * (1 - sai)
        meia = tw * 0.5 * (0.74 + 0.26 * p) * 1.04            # nunca sai do quadro (margem de 4%)
        cx = min(max(cx, W * 0.04 + meia), W * 0.96 - meia)
        cy = H * self.y_alvo
        esc = (0.74 + 0.26 * p) * (1 + 0.03 * t / dur)
        giro = math.radians((52 - 36 * p - 4 * t / dur) * -self.lado)   # placa vira para a câmera ao sair
        # 4 cantos da placa girada em Y, projetados em perspectiva
        f = W * 1.1
        cantos = []
        for (u, v) in ((-tw / 2, -th / 2), (tw / 2, -th / 2), (tw / 2, th / 2), (-tw / 2, th / 2)):
            xr, zr = u * esc * math.cos(giro), u * esc * math.sin(giro)
            s = f / (f + zr)
            cantos.append((cx + xr * s, cy + v * esc * s))
        src = [(0, 0), (tw, 0), (tw, th), (0, th)]
        cf = _coef(src, cantos)
        camada = self.txt.transform((W, H), Image.PERSPECTIVE, tuple(cf), Image.BICUBIC)
        somb = self.sombra.transform((W, H), Image.PERSPECTIVE, tuple(cf), Image.BICUBIC)
        a = np.asarray(camada.split()[3], np.float32)[..., None] / 255
        cor = np.asarray(camada.convert("RGB"), np.float32)
        sa = np.asarray(somb, np.float32)[..., None] / 255
        sa = np.roll(np.roll(sa, int(H * 0.012), 0), int(W * 0.006 * self.lado), 1) * 0.75
        vis = min(1.0, t / 0.18) * sai
        frente = 1 - m                                           # ele sempre na frente do texto
        base = rgb.astype(np.float32)
        base = base * (1 - sa * vis * frente)
        base = base * (1 - a * vis * frente) + cor * a * vis * frente
        return np.clip(base, 0, 255).astype(np.uint8)
