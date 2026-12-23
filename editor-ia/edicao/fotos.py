"""Motion estético das fotos do cliente (estilo testemunho documental), quadro a quadro, sem tremor.

Estilos (escolha automática pelo formato da foto, ou "estilo" no historia.json):
- moldura  : fundo = a própria foto desfocada e escurecida (deriva lenta), foto em cartão com borda fina,
             sombra suave, entra saindo do desfoque com leve giro e "assenta"; depois respira (zoom 3-4%).
- kenburns : foto em tela cheia, push-in + pan lento, vinheta. Só quando o formato da foto casa com o da tela.
- virada   : moldura que começa em preto e branco e uma faixa de luz varre revelando a COR — a "virada de chave".
Fase "antes" (o que ele passou) = preto e branco com grão; "depois" (transformação) = cor, levemente quente.
Movimento: subpixel (transformação afim bicúbica), easing cúbico. Nada de zoompan do ffmpeg (treme).
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _cover(img, w, h):
    s = max(w / img.width, h / img.height)
    return img.resize((max(w, round(img.width * s)), max(h, round(img.height * s))), Image.LANCZOS)


def _afim(img, W, H, escala, cx=0.5, cy=0.5, giro=0.0):
    """Coloca img (já grande) no quadro W×H com escala/centro/giro subpixel."""
    a = math.radians(giro)
    c, s = math.cos(a) / escala, math.sin(a) / escala
    x0, y0 = cx * img.width, cy * img.height
    # ponto de saída (u,v) → entrada: R^-1 * ((u,v) - centro_saida) / escala + centro_img
    coef = (c, s, x0 - c * W / 2 - s * H / 2, -s, c, y0 + s * W / 2 - c * H / 2)
    return img.transform((W, H), Image.AFFINE, coef, resample=Image.BICUBIC)


class Foto:
    def __init__(self, arq, W, H, fps, dur, fase="depois", estilo=None, fundo_arte=None):
        self.W, self.H, self.fps, self.dur = W, H, fps, dur
        img = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
        self.cor = self._tom(img, "depois")
        self.pb = self._tom(img, "antes")
        self.fase = fase
        casa = abs(math.log((img.width / img.height) / (W / H))) < 0.25
        self.estilo = estilo or ("kenburns" if casa and fase != "virada" else "virada" if fase == "virada" else "moldura")
        base = self.pb if fase in ("antes", "virada") else self.cor
        # fundo desfocado (pré-calculado grande, só desloca por quadro)
        fundo = _cover(base, int(W * 1.3), int(H * 1.3)).filter(ImageFilter.GaussianBlur(W / 40))
        self.fundo = Image.blend(Image.new("RGB", fundo.size, (8, 8, 10)), fundo, 0.42)
        self.fundo_cor = Image.blend(Image.new("RGB", fundo.size, (8, 8, 10)),
                                     _cover(self.cor, int(W * 1.3), int(H * 1.3)).filter(ImageFilter.GaussianBlur(W / 40)), 0.42)
        if fundo_arte:  # fundo de arte (sem desfoque atrás de pessoas): mesma identidade das cartelas
            import os
            arte = _cover(Image.open(os.path.expanduser(fundo_arte)).convert("RGB"), int(W * 1.3), int(H * 1.3))
            self.fundo = self.fundo_cor = Image.blend(Image.new("RGB", arte.size, (6, 5, 9)), arte, 0.75)
        self.cartao_pb, self.mask = self._cartao(self.pb)
        self.cartao_cor, _ = self._cartao(self.cor)
        self.full_pb = _cover(self.pb, int(W * 1.15), int(H * 1.15))
        self.full_cor = _cover(self.cor, int(W * 1.15), int(H * 1.15))
        rng = np.random.default_rng(7)
        self.graos = [rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(4)]
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        self.vinheta = np.clip(1.08 - 0.32 * d ** 2, 0.55, 1)[..., None].astype(np.float32)
        self.sentido = 1 if sum(map(ord, arq)) % 2 else -1   # alterna o lado do pan/giro entre fotos

    @staticmethod
    def _tom(img, fase):
        a = np.asarray(img).astype(np.float32)
        if fase == "antes":
            y = a @ np.array([0.299, 0.587, 0.114], np.float32)
            y = np.clip((y - 128) * 1.08 + 122, 0, 255)                 # P&B com contraste suave
            return Image.fromarray(np.repeat(y[..., None], 3, 2).astype(np.uint8))
        a = a * np.array([1.03, 1.0, 0.96], np.float32)                 # quente bem leve
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def _cartao(self, img):
        W, H = self.W, self.H
        mw, mh = (0.62 * W, 0.80 * H) if W > H else (0.84 * W, 0.56 * H)
        s = min(mw / img.width, mh / img.height)
        w, h = round(img.width * s), round(img.height * s)
        b = max(4, round(min(W, H) * 0.008))                             # borda branca fina
        pad = round(min(W, H) * 0.06)                                    # espaço para a sombra
        tela = Image.new("RGBA", (w + 2 * b + 2 * pad, h + 2 * b + 2 * pad), (0, 0, 0, 0))
        sombra = Image.new("L", tela.size, 0)
        ImageDraw.Draw(sombra).rounded_rectangle([pad, pad + b * 2, pad + w + 2 * b, pad + h + 4 * b], 10, fill=150)
        tela.putalpha(sombra.filter(ImageFilter.GaussianBlur(pad / 2.2)))
        cartao = Image.new("RGBA", (w + 2 * b, h + 2 * b), (244, 242, 238, 255))
        cartao.paste(img.resize((w, h), Image.LANCZOS), (b, b))
        m = Image.new("L", cartao.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, *cartao.size], 8, fill=255)
        tela.paste(cartao, (pad, pad), m)
        # 2x para o giro/escala subpixel não perder nitidez
        return tela.resize((tela.width * 2, tela.height * 2), Image.LANCZOS), None

    def _revelacao(self, t):
        """0 = P&B, 1 = cor. Só no estilo virada: varre entre 35% e 65% da duração."""
        if self.fase == "virada":
            return _smooth((t / self.dur - 0.35) / 0.30)
        return 0.0 if self.fase == "antes" else 1.0

    def quadro(self, k):
        """Retorna (rgb float32 H×W×3, alpha 0..1) do quadro k do segmento."""
        t = k / self.fps
        W, H = self.W, self.H
        ent, sai = _ease(t / 0.7), _smooth((self.dur - t) / 0.45)
        alpha = min(_smooth(t / 0.35), sai)
        prog = t / self.dur
        rev = self._revelacao(t)
        if self.estilo == "kenburns":
            def f(img):
                return np.asarray(_afim(img, W, H, 1.0 / 1.15 * (1.0 + 0.08 * prog + 0.04 * (1 - ent)),
                                        0.5 + self.sentido * 0.03 * (prog - 0.5), 0.5), np.float32)
            rgb = f(self.full_cor) if rev >= 1 else f(self.full_pb) if rev <= 0 else None
            if rgb is None:
                rgb = self._mistura(f(self.full_pb), f(self.full_cor), rev, prog)
            rgb = rgb * self.vinheta
        else:
            fundo = lambda img: np.asarray(_afim(img, W, H, 1 / 1.3 * (1.0 + 0.06 * prog), 0.5 - self.sentido * 0.02 * prog, 0.5), np.float32)
            esc = (0.90 + 0.10 * ent) * (1.0 + 0.035 * prog) / 2.0
            giro = self.sentido * (-2.2 * (1 - ent) + 0.8 * prog)
            def cart(c):
                im = _afim(c, W, H, esc, 0.5, 0.5, giro)
                a = np.asarray(im, np.float32)
                return a[..., :3], a[..., 3:4] / 255
            if rev <= 0 or rev >= 1:
                bg = fundo(self.fundo if rev <= 0 else self.fundo_cor)
                c, m = cart(self.cartao_pb if rev <= 0 else self.cartao_cor)
            else:
                bg = self._mistura(fundo(self.fundo), fundo(self.fundo_cor), rev, prog)
                c1, m = cart(self.cartao_pb)
                c2, _ = cart(self.cartao_cor)
                c = self._mistura(c1, c2, rev, prog)
            if t < 0.3:  # entra saindo do desfoque
                r = (1 - t / 0.3) * W / 160
                c = np.asarray(Image.fromarray(c.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)
            rgb = bg * (1 - m) + c * m
        if rev < 1:
            rgb = rgb + self.graos[k % 4] * (1 - rev)
        return np.clip(rgb, 0, 255), alpha

    def _mistura(self, pb, cor, rev, prog):
        """Faixa de luz diagonal varrendo da esquerda para a direita; atrás dela fica a cor."""
        W, H = self.W, self.H
        x = (np.arange(W, dtype=np.float32) / W)[None, :, None] + (np.arange(H, dtype=np.float32) / H)[:, None, None] * 0.25
        frente = rev * 1.5 - 0.25
        m = np.clip((frente - x) / 0.12, 0, 1)
        brilho = np.exp(-((x - frente) / 0.05) ** 2) * 60 * (1 - abs(rev - 0.5) * 2) ** 0.5
        return pb * (1 - m) + cor * m + brilho


class Mural:
    """Estilo da referência (testemunho documental): as fotos do PASSADO impressas num mural escuro,
    luz vermelha/âmbar de lado, fios vermelhos ligando as fotos, foco raso (só a foto da vez nítida) e a
    câmera passeando devagar até ela. As fotos ganham tom envelhecido (pouca cor), não P&B puro."""

    def __init__(self, arqs, W, H, fps, dur, semente=0, fundo_arte=None):
        self.W, self.H, self.fps, self.dur = W, H, fps, dur
        rng = np.random.default_rng(semente + 11)
        self.arte = fundo_arte
        CW, CH = int(W * 2.0), int(H * 2.0)
        fundo = rng.normal(0, 1, (CH // 8, CW // 8)).astype(np.float32)
        fundo = np.asarray(Image.fromarray(((fundo * 18) + 40).clip(0, 255).astype(np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32)
        tela = np.stack([fundo * 0.55, fundo * 0.32, fundo * 0.28], 2)              # quadro de cortiça escuro
        canvas = Image.fromarray(tela.clip(0, 255).astype(np.uint8))
        if fundo_arte:  # parede da identidade do vídeo (ex.: concreto rachado na luz violeta) no lugar da cortiça
            import os
            canvas = ImageOps.fit(Image.open(os.path.expanduser(fundo_arte)).convert("RGB"), (CW, CH), Image.LANCZOS)
        draw = ImageDraw.Draw(canvas)
        # posições: a foto principal perto do centro, as outras em volta
        n = len(arqs)
        pos = [(0.5, 0.5)] + [(0.5 + 0.30 * math.cos(a), 0.5 + 0.28 * math.sin(a))
                              for a in rng.uniform(0, 2 * math.pi, n - 1) + np.linspace(0, 2 * math.pi, n - 1, endpoint=False)]
        centros = []
        for i, (arq, (px, py)) in enumerate(zip(arqs, pos)):
            img = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
            a = np.asarray(img, np.float32)
            y = a @ np.array([0.299, 0.587, 0.114], np.float32)
            a = y[..., None] * 0.65 + a * 0.35                                       # pouca cor
            a = a * np.array([1.08, 0.98, 0.86], np.float32)                          # papel envelhecido
            img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
            alvo = (H * (0.62 if i == 0 else 0.42))
            s = alvo / max(img.width, img.height) * (1.25 if img.width > img.height else 1.0)
            w, h = int(img.width * s), int(img.height * s)
            b = int(min(w, h) * 0.05)
            foto = Image.new("RGB", (w + 2 * b, h + 3 * b), (232, 226, 212))           # impressa, borda de papel
            foto.paste(img.resize((w, h), Image.LANCZOS), (b, b))
            giro = float(rng.uniform(-7, 7)) if i else float(rng.uniform(-3, 3))
            foto = foto.convert("RGBA").rotate(giro, Image.BICUBIC, expand=True)
            cx, cy = int(px * CW), int(py * CH)
            x0, y0 = cx - foto.width // 2, cy - foto.height // 2
            sombra = Image.new("L", foto.size, 0)
            sombra.paste(foto.split()[3], (0, 0))
            canvas.paste((0, 0, 0), (x0 + 14, y0 + 20), sombra.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.7))
            canvas.paste(foto, (x0, y0), foto)
            draw.ellipse([cx - 9, y0 + 6, cx + 9, y0 + 24], fill=(150, 20, 20))      # tachinha
            centros.append((cx, y0 + 15))
        for i in range(1, len(centros)):                                               # fio vermelho
            draw.line([centros[0], centros[i]], fill=(165, 25, 25), width=4)
        nitido = np.asarray(canvas, np.float32)
        borrado = np.asarray(canvas.filter(ImageFilter.GaussianBlur(W / 110)), np.float32)
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        d = np.sqrt(((xx - CW / 2) / (H * 0.55)) ** 2 + ((yy - CH / 2) / (H * 0.55)) ** 2)
        foco = np.clip(1.4 - d, 0, 1)[..., None]                                     # foco raso na principal
        luz = np.clip(1.25 - 0.9 * np.sqrt(((xx - CW * 0.35) / CW) ** 2 + ((yy - CH * 0.3) / CH) ** 2), 0.25, 1.15)[..., None]
        tinta = np.array([1.0, 0.80, 0.68], np.float32) if not fundo_arte else np.array([0.97, 0.92, 1.05], np.float32)
        self.canvas = Image.fromarray((nitido * foco + borrado * (1 - foco)) .__mul__(luz * tinta).clip(0, 255).astype(np.uint8))
        self.sentido = 1 if semente % 2 == 0 else -1
        self.graos = [rng.normal(0, 5, (H, W, 1)).astype(np.float32) for _ in range(3)]

    def quadro(self, k):
        t = k / self.fps
        p = _smooth(t / self.dur)
        # câmera: começa aberta e deslocada, chega fechando na foto principal
        esc = (self.W / self.canvas.width) * (1.55 + 0.55 * p)
        cx = 0.5 + self.sentido * 0.10 * (1 - p)
        cy = 0.5 + 0.06 * (1 - p)
        rgb = np.asarray(_afim(self.canvas, self.W, self.H, esc, cx, cy, self.sentido * 1.5 * (1 - p)), np.float32)
        alpha = min(_smooth(t / 0.35), _smooth((self.dur - t) / 0.4))
        return np.clip(rgb + self.graos[k % 3], 0, 255), alpha


class Cartela:
    """O vídeo PARA e mostra a frase (documentário): o último quadro congela, escurece e ganha a luz da
    própria gravação (violeta), com push-in lento — sem desfoque. Entrada com flash curto (o impacto sonoro
    vem da trilha). Linha de cima em serifa itálica (seriedade), frase em Creato ExtraBold grande, as duas
    COLADAS; cada linha sobe por máscara, e uma barra fina violeta cresce embaixo.
    texto: "frase" ou ["linha de cima", "FRASE FORTE"]. fundo: quadro RGB (H, W, 3) ou None."""

    COR = np.array([150, 95, 255], np.float32)      # violeta da luz da gravação

    def __init__(self, texto, W, H, fps, dur, fundo=None, imagem=None):
        from PIL import ImageFont
        from .util import ASSETS
        import os
        self.W, self.H, self.fps, self.dur = W, H, fps, dur
        cima, baixo = (texto if isinstance(texto, list) else ["", texto])
        f_cima = ImageFont.truetype(os.path.join(ASSETS, "fontes", "AppleGaramond-BoldItalic.ttf"), round(H * 0.074))
        f_baixo = ImageFont.truetype(os.path.join(ASSETS, "fontes", "CreatoDisplay-ExtraBold.otf"), round(H * 0.118))
        # fundo: quadro congelado → escuro, puxado para o violeta da cena, vinheta forte (o centro respira)
        self.drift = 0.0
        if imagem:   # fundo de arte (gerado para o clima da frase): cobre a tela, mantém a cor, deriva lateral
            im = ImageOps.fit(Image.open(os.path.expanduser(imagem)).convert("RGB"), (W, H), Image.LANCZOS)
            f = np.asarray(im, np.float32) * 0.85
            self.drift = 0.025
        else:        # quadro congelado da própria gravação, puxado para o violeta da cena
            if fundo is None:
                fundo = np.zeros((H, W, 3), np.uint8)
            f = np.asarray(fundo, np.float32)
            luma = f.mean(2, keepdims=True)
            f = (0.55 * f + 0.45 * luma * self.COR / 200) * 0.42
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        f *= np.clip(1.15 - d ** 1.6, 0.12, 1)[..., None]
        self.fundo = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
        # texto: cada linha vira uma camada RGBA; linhas coladas (entrelinha curta)
        self.linhas = []
        topo = []
        for txt, fonte, cor in ((cima, f_cima, (225, 210, 255)), (baixo.upper(), f_baixo, (255, 255, 255))):
            if not txt:
                continue
            while fonte.getlength(txt) > W * 0.84 and fonte.size > 20:
                fonte = fonte.font_variant(size=int(fonte.size * 0.94))
            bb = fonte.getbbox(txt)
            im = Image.new("RGBA", (bb[2] - bb[0] + 60, bb[3] - bb[1] + 60), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            # sombra suave embaixo (dá peso sem contorno)
            sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sombra).text((30 - bb[0], 34 - bb[1]), txt, font=fonte, fill=(0, 0, 0, 170))
            im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
            dr.text((30 - bb[0], 30 - bb[1]), txt, font=fonte, fill=cor + (255,))
            topo.append(im)
        gap = -int(H * 0.034)                                   # linhas coladas
        alt = sum(i.height for i in topo) + gap * (len(topo) - 1)
        y = (H - alt) // 2 - int(H * 0.02)
        for i in topo:
            self.linhas.append((i, (W - i.width) // 2, y))
            y += i.height + gap
        self.barra_y = y - gap + int(H * 0.022)
        self.barra_w = int(max(i.width for i in topo) * 0.32)
        self.graos = [np.random.default_rng(i).normal(0, 5, (H, W, 1)).astype(np.float32) for i in range(4)]

    def quadro(self, k):
        t, W, H = k / self.fps, self.W, self.H
        # push-in lento do quadro congelado
        z = 1.0 + (0.06 + self.drift * 2) * _smooth(t / self.dur)
        bw, bh = int(W / z), int(H / z)
        x0 = int((W - bw) / 2 + (W - bw) / 2 * (self.drift / 0.05) * (2 * _smooth(t / self.dur) - 1) * 0.6)
        tela = self.fundo.crop((x0, (H - bh) // 2, x0 + bw, (H - bh) // 2 + bh)).resize((W, H), Image.BILINEAR)
        tela = tela.convert("RGBA")
        sai = _smooth((self.dur - t) / 0.45)                   # saída: texto sobe e some
        for j, (im, x, y) in enumerate(self.linhas):
            e = _ease((t - 0.18 - j * 0.16) / 0.55)
            if e <= 0:
                continue
            # máscara: a linha sobe de dentro de uma "janela" do tamanho dela
            dy = int((1 - e) * im.height * 0.9) - int((1 - sai) * H * 0.02)
            camada = Image.new("RGBA", im.size, (0, 0, 0, 0))
            camada.alpha_composite(im, (0, max(0, dy)))
            if sai < 1:
                camada.putalpha(camada.split()[3].point(lambda v, f=sai: int(v * f)))
            tela.alpha_composite(camada, (x, y))
        # barra violeta cresce do centro
        eb = _ease((t - 0.55) / 0.5) * sai
        if eb > 0:
            w = int(self.barra_w * eb)
            ImageDraw.Draw(tela).rectangle([W // 2 - w // 2, self.barra_y, W // 2 + w // 2, self.barra_y + max(2, H // 270)],
                                           fill=tuple(int(c) for c in self.COR) + (255,))
        rgb = np.asarray(tela.convert("RGB"), np.float32)
        flash = max(0.0, 1 - t / 0.16) * 0.55                   # flash de entrada (2-4 quadros)
        rgb = rgb * (1 - flash) + 255 * flash
        rgb *= 0.25 + 0.75 * min(1.0, sai + 0.35)               # escurece na saída
        return np.clip(rgb + self.graos[k % 4], 0, 255).astype(np.uint8)
