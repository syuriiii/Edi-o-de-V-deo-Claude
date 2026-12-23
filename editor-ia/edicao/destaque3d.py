"""Destaque "atrás dele, vindo para fora", letra por letra (texto de cinema com profundidade).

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


def tempos(linhas, dur):
    """Quando cada letra sai de trás dele: (t0_cima, passo_cima, t0_grande, passo_grande). A revelação inteira cabe
    em ~45% do destaque (o resto é leitura)."""
    cima, baixo = (linhas + [""])[:2] if len(linhas) > 1 else ["", linhas[0]]
    nc, nb = len(cima.replace(" ", "")), len(baixo.replace(" ", ""))
    janela = max(0.8, min(1.8, dur * 0.45))
    pc, pb = 0.035, 0.055
    total = nc * pc + (0.12 if nc else 0) + nb * pb
    f = min(1.0, janela / max(total, 1e-6))
    pc, pb = pc * f, pb * f
    t0c = 0.12
    t0b = t0c + nc * pc + (0.12 * f if nc else 0)
    return t0c, pc, t0b, pb


def _equilibra(txt, maximo):
    """Quebra em 2 linhas parecidas (PELO TUDO / DE DEUS), não uma longa e uma sobra."""
    ws = txt.split()
    if len(txt) <= maximo or len(ws) < 2:
        return [txt]
    melhor = min(range(1, len(ws)), key=lambda i: max(len(" ".join(ws[:i])), len(" ".join(ws[i:]))))
    return [" ".join(ws[:melhor]), " ".join(ws[melhor:])]


class Destaque3D:
    """Letra por letra, cada uma nasce ATRÁS dele (o recorte tampa) e vem para fora: desfocada e funda → nítida,
    assentando ao lado do corpo dele (perto, sem invadir), dentro da margem de 5%. Depois de completa, um brilho
    de luz passa pela frase e o bloco segue respirando em 3D (leve giro e aproximação). Ele sempre na frente."""

    def __init__(self, linhas, W, H, fps, n):
        self.W, self.H, self.fps, self.n = W, H, fps, n
        cima, baixo = (linhas + [""])[:2] if len(linhas) > 1 else ["", linhas[0]]
        self.tc0, self.pc, self.tb0, self.pb = tempos(linhas, n / fps)
        fonte = os.path.join(ASSETS, "fontes", "Cutive-Regular.ttf")
        grandes = _equilibra(baixo.upper(), 12)
        sb = int(min(H * 0.092, W * 0.36 / (0.74 * max(len(g) for g in grandes))))
        sc = int(sb * 0.46)
        fb, fc = ImageFont.truetype(fonte, sb), ImageFont.truetype(fonte, sc)
        esp_c = sc * 0.16
        larg_c = sum(fc.getlength(c) for c in cima.upper()) + esp_c * max(0, len(cima) - 1)
        pad = int(sb * 0.5)
        larg = int(max([fb.getlength(g) for g in grandes] + [larg_c]) + 2 * pad)
        alt = int(sb * 1.0 * len(grandes) + (sc * 1.12 if cima else 0) + 2 * pad)
        self.letras = []          # (sprite RGBA, x, y, t_ini)
        y = pad
        if cima:
            x, k = (larg - larg_c) / 2, 0
            for c in cima.upper():
                if c != " ":
                    self.letras.append((self._glifo(c, fc, (236, 229, 211)), x, y, self.tc0 + k * self.pc))
                    k += 1
                x += fc.getlength(c) + esp_c
            y += int(sc * 1.12)
        k = 0
        for g in grandes:
            x = (larg - fb.getlength(g)) / 2
            for c in g:
                if c != " ":
                    self.letras.append((self._glifo(c, fb, (255, 255, 255)), x, y - sb * 0.04, self.tb0 + k * self.pb))
                    k += 1
                x += fb.getlength(c)
            y += int(sb * 1.0)
        self.fim_letras = max(l[3] for l in self.letras) + 0.45
        self.tam, self.sb = (larg, alt), sb
        self.lado, self.cx_pessoa, self.borda = None, 0.5, 0.5
        self.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4

    @staticmethod
    def _glifo(c, fonte, cor):
        bb = fonte.getbbox(c)
        w, h = int(fonte.getlength(c)) + 8, int(bb[3]) + 8
        im = Image.new("RGBA", (max(w, 4), max(h, 4)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4, 0), c, font=fonte, fill=cor + (255,))
        return im

    def _mascara(self, rgb):
        h, w = self.H, self.W
        pw, ph = (960, 540) if w >= h else (540, 960)
        x = np.asarray(Image.fromarray(rgb).resize((pw, ph), Image.BILINEAR), np.float32).transpose(2, 0, 1)[None] / 255
        _, pha, *self.r = _rvm().run(None, {"src": x, "r1i": self.r[0], "r2i": self.r[1], "r3i": self.r[2], "r4i": self.r[3],
                                            "downsample_ratio": np.array([0.5], np.float32)})
        m = Image.fromarray((pha[0, 0] * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        return np.asarray(m, np.float32)[..., None] / 255

    def _decidir_lugar(self, m):
        """Lado livre e a BORDA do corpo dele nesse lado (na faixa da cabeça ao peito): a frase assenta logo ali."""
        W, H = self.W, self.H
        col = m[..., 0].mean(0)
        self.cx_pessoa = float((col * np.arange(W)).sum() / max(col.sum(), 1e-6)) / W
        faixa = m[int(H * 0.12):int(H * 0.6), :, 0]
        livre_e, livre_d = 1 - faixa[:, : W // 2].mean(), 1 - faixa[:, W // 2:].mean()
        self.lado = 1 if livre_d >= livre_e else -1
        th = self.tam[1]                          # borda do corpo só na altura onde a frase fica (cabeça/ombro)
        band = m[max(0, int(H * 0.33 - th * 0.55)):int(H * 0.33 + th * 0.55), :, 0]   # altura toda da frase (+sombra)
        ocup = np.flatnonzero((band > 0.5).mean(0) > 0.02)   # ombro que aparece só nas linhas de baixo também conta
        if len(ocup):
            self.borda = (ocup.max() if self.lado > 0 else ocup.min()) / W
        else:
            self.borda = self.cx_pessoa

    def _bloco(self, t, brilho):
        larg, alt = self.tam
        bloco = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        for sp, x, y, ti in self.letras:
            q = (t - ti) / 0.45
            if q <= 0:
                continue
            e = _e(q)
            esc = 0.55 + 0.45 * e
            g = sp
            if esc < 0.999:
                g = sp.resize((max(1, int(sp.width * esc)), max(1, int(sp.height * esc))), Image.BICUBIC)
            if e < 0.98:
                g = g.filter(ImageFilter.GaussianBlur(self.sb * 0.09 * (1 - e)))
            al = min(1.0, q * 2.2)
            if al < 1:
                g = g.copy()
                g.putalpha(g.split()[3].point(lambda v: int(v * al)))
            dx = -self.lado * self.sb * 1.4 * (1 - e)          # vem do lado dele (de trás do corpo) para fora
            px = int(x + dx + (sp.width - g.width) / 2)
            py = int(y + self.sb * 0.18 * (1 - e) + (sp.height - g.height) / 2)
            bloco.alpha_composite(g, (min(max(px, 0), larg - 1), min(max(py, 0), alt - 1)))
        if brilho is not None:             # faixa de luz atravessando a frase
            a = np.asarray(bloco, np.float32)
            xs = np.arange(larg)[None, :] - np.arange(alt)[:, None] * 0.35
            faixa = np.exp(-((xs - brilho * (larg * 1.4) + larg * 0.2) / (larg * 0.07)) ** 2)[..., None]
            a[..., :3] = np.minimum(255, a[..., :3] + faixa * 70 * (a[..., 3:] / 255))
            bloco = Image.fromarray(a.astype(np.uint8), "RGBA")
        return bloco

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
        sai = min(1.0, max(0.0, (dur - t) / 0.35))
        tb = (t - self.fim_letras) / 0.9
        bloco = self._bloco(t, tb if 0 <= tb <= 1 else None)
        tw, th = bloco.size
        # escala para caber no lado livre (perto dele, sem invadir, margem de 5%)
        gap = W * 0.025
        livre = (W * 0.95 - (self.borda * W + gap)) if self.lado > 0 else (self.borda * W - gap - W * 0.05)
        esc = min(1.0, max(0.6, livre / (tw * 1.035))) * (1 + 0.035 * t / dur)   # cresce sem invadir
        meia = tw * esc / 2
        cx = (self.borda * W + gap + meia) if self.lado > 0 else (self.borda * W - gap - meia)
        cx = min(max(cx, W * 0.05 + meia), W * 0.95 - meia)
        cy = H * 0.33
        giro = math.radians((14 - 8 * t / dur) * -self.lado)      # placa levemente virada para ele, abrindo devagar
        f = W * 1.1
        cantos = []
        for (u, v) in ((-tw / 2, -th / 2), (tw / 2, -th / 2), (tw / 2, th / 2), (-tw / 2, th / 2)):
            xr, zr = u * esc * math.cos(giro), u * esc * math.sin(giro)
            s_ = f / (f + zr)
            cantos.append((cx + xr * s_, cy + v * esc * s_))
        cf = _coef([(0, 0), (tw, 0), (tw, th), (0, th)], cantos)
        camada = bloco.transform((W, H), Image.PERSPECTIVE, tuple(cf), Image.BICUBIC)
        a = np.asarray(camada.split()[3], np.float32)[..., None] / 255
        cor = np.asarray(camada.convert("RGB"), np.float32)
        sombra = Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(self.sb * 0.16))
        sa = np.asarray(sombra, np.float32)[..., None] / 255
        sa = np.roll(np.roll(sa, int(H * 0.012), 0), int(W * 0.005 * self.lado), 1) * 0.8
        vis = sai
        frente = 1 - m                                           # ele sempre na frente do texto
        base = rgb.astype(np.float32)
        base = base * (1 - sa * vis * frente)
        base = base * (1 - a * vis * frente) + cor * a * vis * frente
        return np.clip(base, 0, 255).astype(np.uint8)
