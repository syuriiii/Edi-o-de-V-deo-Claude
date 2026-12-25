#!/usr/bin/env python3
"""Identidade visual SERENARI SPA sobre o vídeo já decupado (padrão aprovado pela cliente).

  • Legenda de fala: Staatliches CAIXA ALTA + caixinha verde #214122 que desliza palavra por palavra
    (recriação do modelo de legenda do CapCut). Posição fixa: centro da linha em y=1501 (78%).
  • Destaque: linha de cima Creato Display ExtraBold + linha de baixo Bebas Neue, animação "cascata 3D",
    sombra em camadas, sempre ABAIXO do rosto (zona do corpo), variando lado e tamanho.
  • SFX nos destaques (sobe / impacto / brilho / sai), níveis relativos à voz.
  • Transições do pacote "Vintage Film Leader" da cliente em modo TELA, pico de brilho no corte.
  • Áudio (cadeia da skill estilo-rb): voz tratada, trilha com ducking, master -11 LUFS (--master-lufs) / -2 dBTP.
  • Sem logo (a referência da cliente não tem logo).

Uso:
  python3 legendar.py final/decupado_cauda.mp4 --transcricao trabalho/final/decupado.json \
      --destaques trabalho/destaques.json --saida final/video_serenari.mp4 \
      [--so-frames 2.5,8,13] [--voz audio/voz_df.wav] [--musica trilha.mp3] \
      [--transicoes 3.18,7.42,17.54] [--transicoes-arq auto]
"""
import argparse
import json
import math
import os
import random
import re
import subprocess
import tempfile
import unicodedata
import wave
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
FONTES = os.path.join(SKILL, "fontes")
SONS = os.path.join(SKILL, "assets", "sons")
TRANSICOES = os.path.join(SKILL, "assets", "transicoes")
BEBAS = os.path.join(FONTES, "BebasNeue-Regular.ttf")
STAAT = os.path.join(FONTES, "Staatliches-Regular.ttf")
CREATO = os.path.join(FONTES, "CreatoDisplay-ExtraBold.otf")

W, H, FPS, SR = 1080, 1920, 30, 48000
S = W / 720.0  # medidas tiradas da referência em 720x1280
# Cor: a ida e volta YUV<->RGB (para desenhar as legendas) precisa da matriz BT.709 explícita.
# Sem isso o ffmpeg usa BT.601 num dos lados e a cor da conversão padrão desvia (brilho/verde).
DEC_709 = ["-vf", "scale=in_color_matrix=bt709:in_range=tv"]
ENC_709 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
TAG_709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]

# ------------------------------------------------------------------ ESTILO (medido na referência)
ESTILO = {
    # legenda de fala
    "leg_verde": (0x21, 0x41, 0x22),
    "leg_cap": 27 * S,            # altura da maiúscula
    "leg_track": 0.06,            # espaçamento entre letras (fração do tamanho da fonte)
    "leg_negrito": 0.008,         # engrossar (fração do tamanho)
    "leg_y": 1001 * S,            # centro vertical da linha
    "leg_pad_x": 10 * S, "leg_pad_top": 13 * S, "leg_pad_bot": 11 * S, "leg_raio": 6 * S,
    "leg_desliza": 0.10,          # s para a caixinha ir de uma palavra à outra
    "leg_max_palavras": 3, "leg_max_chars": 16,
    # destaque
    "dest_topo_razao": 0.50,      # altura da maiúscula do topo / da base
    "dest_espaco": 0.30,          # espaço entre as linhas (fração da maiúscula de cima). A cliente pediu linhas
                                  # alinhadas com um pouco de distância, NÃO uma por cima da outra (antes: -0.16)
    "dest_negrito_base": 0.006,
    "dest_palavra": 0.07, "dest_sobe": 0.34,      # topo: atraso entre palavras / duração da subida
    "dest_cascata": 0.24, "dest_letra": 0.42,     # base: espalhamento das letras / duração de cada letra
    "dest_respira": 0.03,         # cresce 3% enquanto está na tela
    "dest_segura": 0.30, "dest_sai": 0.24,
}


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", t)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("falhou: " + " ".join(cmd) + "\n" + r.stderr[-2500:])
    return r.stdout


def ease_out(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = min(1, max(0, x))
    return x ** 2


def ease_out_back(x, k=1.9):
    x = min(1, max(0, x)) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


_fcache = {}


def fonte(path, size):
    k = (path, int(size))
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(path, int(size))
    return _fcache[k]


def cap_ratio(path):
    f = fonte(path, 200)
    b = f.getbbox("H")
    return (b[3] - b[1]) / 200.0


def linha_glifos(texto, path, size, track, negrito):
    """Renderiza cada letra separada (para animar letra a letra). Retorna lista de
    (img_L, x, y_top_rel_baseline) e largura/altura da maiúscula."""
    f = fonte(path, size)
    sw = max(0, int(round(size * negrito)))
    asc = f.getmetrics()[0]
    glifos, x = [], 0.0
    for ch in texto:
        adv = f.getlength(ch)
        if ch != " ":
            pad = sw + 4
            box = f.getbbox(ch)
            im = Image.new("L", (int(box[2] - box[0] + 2 * pad + 2), int(box[3] - box[1] + 2 * pad + 2)), 0)
            ImageDraw.Draw(im).text((pad - box[0], pad - box[1]), ch, font=f, fill=255,
                                    stroke_width=sw, stroke_fill=255)
            glifos.append({"im": im, "x": x + box[0] - pad, "y": box[1] - pad - asc, "ch": ch})
        x += adv + size * track
    largura = x - size * track
    return glifos, largura


def sombra(alpha, raio, opac, off=(0, 0), dilata=0):
    a = alpha
    if dilata:
        a = a.filter(ImageFilter.MaxFilter(dilata * 2 + 1))
    a = a.filter(ImageFilter.GaussianBlur(raio))
    a = a.point(lambda v: int(v * opac))
    return a, off


class Legendas:
    def __init__(self, palavras, bloqueios, correcoes, cobertas=None):
        E = ESTILO
        self.size = E["leg_cap"] / cap_ratio(STAAT)
        ws = []
        for i_w, w in enumerate(palavras):
            if cobertas is not None and i_w in cobertas:
                continue  # palavra mostrada no destaque
            t = correcoes.get(w["w"].strip(".,!?;:").lower(), w["w"])
            t = t.strip().strip(",.;:!?…").upper()
            if t:
                ws.append(dict(w, txt=t, pont=w["w"][-1:] in ".,!?;:…", k=i_w))
        # palavras que estão dentro de um destaque não aparecem na legenda de fala
        # (com `cobertas`, só as palavras do próprio destaque saem; nenhuma outra fica sem legenda)
        if cobertas is None:
            ws = [w for w in ws if not any(a - 0.02 <= (w["ini"] + w["fim"]) / 2 <= b for a, b in bloqueios)]
        grupos, g = [], []
        for w in ws:
            if g:
                txt = " ".join(x["txt"] for x in g + [w])
                if (len(g) >= E["leg_max_palavras"] or len(txt) > E["leg_max_chars"] or g[-1]["pont"]
                        or w["ini"] - g[-1]["fim"] > 0.40 or w["k"] != g[-1]["k"] + 1):  # não atravessa destaque
                    grupos.append(g); g = []
            g.append(w)
        if g:
            grupos.append(g)
        # legenda não termina em conectivo solto ("ESCALDA PÉS E" → "ESCALDA PÉS" / "E O NOSSO"),
        # mas só junta com a próxima se forem palavras seguidas (nunca atravessa um destaque)
        CONECT = {"E", "O", "A", "OS", "AS", "DE", "DO", "DA", "UM", "UMA", "COM", "QUE", "EM", "NO", "NA", "POR", "PARA"}
        for i in range(len(grupos) - 1):
            g, h = grupos[i], grupos[i + 1]
            # só move se a próxima fala vem logo em seguida (sem pausa nem destaque no meio):
            # senão o conectivo aparece antes da hora, colado em palavras ditas segundos depois
            while len(g) > 1 and g[-1]["txt"] in CONECT and not g[-1]["pont"] and \
                    h[0]["k"] == g[-1]["k"] + 1 and \
                    len(h) < E["leg_max_palavras"] and \
                    len(" ".join(x["txt"] for x in [g[-1]] + h)) <= E["leg_max_chars"] + 2:
                h.insert(0, g.pop())
        # ---- tempo de cada legenda: nunca junto com destaque, e nenhuma palavra perdida
        # Janelas livres = tempo fora dos destaques (entrada → fim da saída). Cada legenda vai para a janela em que a
        # 1ª palavra é falada; se ela foi falada durante um destaque (fala colada nele), vai para a janela seguinte e
        # entra assim que o destaque some, começando por essa palavra. Dentro da janela as legendas vêm em sequência,
        # dividindo o tempo quando a janela é curta, e nenhuma passa do início do próximo destaque.
        blq = sorted((max(0.0, b0), b1) for b0, b1 in bloqueios)
        livres, t0 = [], 0.0
        for b0, b1 in blq:
            if b0 > t0:
                livres.append((t0, b0))
            t0 = max(t0, b1)
        livres.append((t0, 1e9))
        por_janela = {}
        for g in grupos:
            ini = g[0]["ini"]
            j = next((k for k, (f0, f1) in enumerate(livres) if ini < f1), len(livres) - 1)
            por_janela.setdefault(j, []).append(g)
        self.grupos = []
        for j, gs in sorted(por_janela.items()):
            f0, f1 = livres[j]
            nat = [max(g[0]["ini"], f0) for g in gs]
            minimo = min(0.40, (f1 - nat[0]) / len(gs)) if f1 < 1e8 else 0.40
            ini = []
            for k, n in enumerate(nat):
                ini.append(n if k == 0 else max(n, ini[-1] + minimo))
            # se passou do fim da janela, comprime de trás para frente
            for k in range(len(ini) - 1, -1, -1):
                lim = (f1 if k == len(ini) - 1 else ini[k + 1]) - minimo
                ini[k] = max(f0, min(ini[k], lim))
            for k, g in enumerate(gs):
                fim = g[-1]["fim"] + 0.45
                fim = max(fim, ini[k] + minimo)
                if k + 1 < len(gs):
                    fim = min(fim, ini[k + 1])
                fim = min(fim, f1)
                self.grupos.append({"ws": g, "ini": ini[k], "fim": fim, "img": None})

    def _render(self, gr):
        E = ESTILO
        size = self.size
        partes, x = [], 0.0
        space = fonte(STAAT, size).getlength(" ") + size * E["leg_track"]
        for w in gr["ws"]:
            gl, lw = linha_glifos(w["txt"], STAAT, size, E["leg_track"], E["leg_negrito"])
            partes.append((gl, x, lw))
            x += lw + space
        total = x - space
        cap = E["leg_cap"]
        pad = int(40 * S)
        Wd, Hd = int(total + 2 * pad), int(cap + 2 * pad)
        alpha = Image.new("L", (Wd, Hd), 0)
        caixas = []
        for gl, x0, lw in partes:
            for g in gl:
                # y: topo da maiúscula = pad
                alpha.paste(255, (int(round(pad + x0 + g["x"])), int(round(pad + cap + g["y"]))), g["im"])
            caixas.append((pad + x0, lw))
        sh, _ = sombra(alpha, 0.9 * S, 1.0, dilata=int(round(1.6 * S)))   # contorno escuro nítido
        sh2, _ = sombra(alpha, 4 * S, 0.60, dilata=int(round(1 * S)))     # sombra suave
        branco = Image.new("RGBA", (Wd, Hd), (255, 255, 255, 0)); branco.putalpha(alpha)
        sombra_img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
        sombra_img.putalpha(sh)
        s2 = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); s2.putalpha(sh2)
        gr["img_texto"] = (branco, sombra_img, s2)
        gr["caixas"] = caixas
        gr["ox"] = W / 2 - pad - total / 2
        gr["oy"] = E["leg_y"] - cap / 2 - pad
        gr["pad"] = pad

    def desenhar(self, layer, t):
        E = ESTILO
        for gr in self.grupos:
            if not (gr["ini"] <= t < gr["fim"]):
                continue
            if gr["img"] is None:
                self._render(gr); gr["img"] = True
            ws = gr["ws"]
            k = max([i for i, w in enumerate(ws) if w["ini"] <= t] or [0])
            x_alvo, w_alvo = gr["caixas"][k]
            if k > 0:
                prog = ease_out((t - ws[k]["ini"]) / E["leg_desliza"])
                xa, wa = gr["caixas"][k - 1]
                x_alvo, w_alvo = xa + (x_alvo - xa) * prog, wa + (w_alvo - wa) * prog
            ox, oy, pad = gr["ox"], gr["oy"], gr["pad"]
            cap = E["leg_cap"]
            d = ImageDraw.Draw(layer)
            x0 = ox + x_alvo - E["leg_pad_x"]; x1 = ox + x_alvo + w_alvo + E["leg_pad_x"]
            y0 = oy + pad - E["leg_pad_top"]; y1 = oy + pad + cap + E["leg_pad_bot"]
            branco, sh, s2 = gr["img_texto"]
            layer.alpha_composite(s2, (int(ox + 2 * S), int(oy + 2.5 * S)))
            d.rounded_rectangle([x0, y0, x1, y1], radius=E["leg_raio"], fill=E["leg_verde"] + (255,))
            layer.alpha_composite(sh, (int(ox + 0.4 * S), int(oy + 0.8 * S)))
            layer.alpha_composite(branco, (int(ox), int(oy)))


def achar_palavras(palavras, frase, a_partir=0):
    alvo = [norm(x) for x in frase.split() if norm(x)]
    nw = [norm(w["w"]) for w in palavras]
    alvo_s = "".join(alvo)
    for i in range(a_partir, len(palavras)):
        acc, j = "", i
        while j < len(palavras) and len(acc) < len(alvo_s):
            acc += nw[j]; j += 1
        if acc == alvo_s or (len(alvo_s) > 5 and acc.startswith(alvo_s[:max(4, len(alvo_s) - 2)])
                             and abs(len(acc) - len(alvo_s)) <= 2):
            return i, j - 1
    return None


class Destaque:
    def __init__(self, spec, palavras, a_partir):
        self.spec = spec
        fala_topo = spec.get("fala_topo", spec["topo"])
        fala_base = spec.get("fala_base", spec["base"])
        r1 = achar_palavras(palavras, fala_topo, a_partir) or achar_palavras(palavras, spec["topo"], a_partir)
        if not r1:
            raise SystemExit(f"destaque: não achei a fala '{fala_topo}' na transcrição")
        r2 = achar_palavras(palavras, fala_base, r1[1] + 1) or achar_palavras(palavras, spec["base"], r1[1] + 1)
        if not r2:
            raise SystemExit(f"destaque: não achei a fala '{fala_base}' depois de '{fala_topo}'")
        self.t_topo = palavras[r1[0]]["ini"] - 0.04
        self.t_base = palavras[r2[0]]["ini"] - 0.03
        self.t_fim = palavras[r2[1]]["fim"] + spec.get("segura", ESTILO["dest_segura"])
        if r2[1] + 1 < len(palavras):  # sai antes da próxima palavra falada (ela vira legenda normal)
            prox = palavras[r2[1] + 1]["ini"] - ESTILO["dest_sai"] - 0.03
            self.t_fim = max(palavras[r2[1]]["fim"] + 0.05, min(self.t_fim, prox))
        self.ultima = r2[1]
        self.primeira = r1[0]
        self.rng = random.Random(spec.get("semente", zlib.crc32(spec["base"].encode())))

    def preparar(self, rostos, anterior):
        E = ESTILO
        sp = self.spec
        larg = sp.get("largura", 0.70)  # fração da largura do vídeo ocupada pela linha de baixo
        base_txt = sp["base"].upper()
        bc = cap_ratio(BEBAS)
        size_b = 200
        _, lw = linha_glifos(base_txt, BEBAS, size_b, -0.005, E["dest_negrito_base"])
        size_b = size_b * (larg * W) / lw
        size_b = min(size_b, 0.15 * H / bc)
        self.cap_b = size_b * bc
        self.gl_b, self.lw_b = linha_glifos(base_txt, BEBAS, size_b, -0.005, E["dest_negrito_base"])
        cc = cap_ratio(CREATO)
        size_t = self.cap_b * E["dest_topo_razao"] / cc
        _, lw_t = linha_glifos(sp["topo"], CREATO, size_t, 0.0, 0.0)
        lim = max(self.lw_b * 1.08, 0.5 * W) if sp.get("topo_max") is None else sp["topo_max"] * W
        if lw_t > lim:
            size_t *= lim / lw_t
        self.cap_t = size_t * cc
        self.gl_t, self.lw_t = linha_glifos(sp["topo"], CREATO, size_t, 0.0, 0.0)
        # palavra de cada glifo da linha de cima (para animar palavra a palavra)
        k = 0
        palavra = 0
        for ch in sp["topo"]:
            if ch == " ":
                palavra += 1
            else:
                self.gl_t[k]["palavra"] = palavra; k += 1
        self.gap = self.cap_t * E["dest_espaco"]       # positivo: linhas separadas, alinhadas
        if any(c in "ÁÉÍÓÚÂÊÔÃÕÀ" for c in base_txt):
            # acento da linha de baixo não pode sumir embaixo da de cima: só encosta de leve nele
            self.gap = max(self.gap, 0.27 * self.cap_b + 0.06 * self.cap_t)
        bw = max(self.lw_b, self.lw_t)
        bh = self.cap_t + self.gap + self.cap_b
        self.bw, self.bh = bw, bh
        # ---------- posição: sempre ABAIXO da pessoa (zona do corpo), variando lado/altura/tamanho
        pos = sp.get("pos", "auto")
        cands = {
            "baixo-centro": ("c", 0.50, 0.615), "baixo-esq": ("e", 0.08, 0.625), "baixo-dir": ("d", 0.92, 0.625),
            "corpo-centro": ("c", 0.50, 0.555), "corpo-esq": ("e", 0.08, 0.565), "corpo-dir": ("d", 0.92, 0.565),
            "pe-centro": ("c", 0.50, 0.665),
            # zonas altas só se pedidas explicitamente
            "topo-centro": ("c", 0.50, 0.22), "meio-centro": ("c", 0.50, 0.42),
        }
        if pos == "auto":
            melhor = None
            for nome, (al, ax, ay) in cands.items():
                if nome.startswith(("topo", "meio")):
                    continue
                if al != "c" and bw > 0.78 * W:
                    continue
                x0, y0 = self._xy(al, ax, ay)
                caixa = (x0, y0, x0 + bw, y0 + bh)
                pen = 0.0
                for (fx0, fy0, fx1, fy1) in rostos:
                    ix = max(0, min(caixa[2], fx1) - max(caixa[0], fx0))
                    iy = max(0, min(caixa[3], fy1) - max(caixa[1], fy0))
                    pen += ix * iy / max(1, (fx1 - fx0) * (fy1 - fy0)) * 100
                for k2, ant in enumerate(reversed(anterior or [])):  # não repetir os últimos lugares
                    peso = 1.0 if k2 == 0 else 0.5
                    if ant == nome:
                        pen += 30 * peso
                    elif ant.split("-")[1] == nome.split("-")[1]:
                        pen += 8 * peso
                    elif ant.split("-")[0] == nome.split("-")[0]:
                        pen += 3 * peso
                pen += {"centro": 0, "esq": 2, "dir": 2}[nome.split("-")[1]]
                pen += self.rng.random() * 5
                if melhor is None or pen < melhor[0]:
                    melhor = (pen, nome)
            pos = melhor[1]
        if pos not in cands and ":" in str(pos):
            # posição livre "al:x:y" (al = c|e|d; x, y em fração da tela), p/ compor no espaço vazio do take
            al_, ax_, ay_ = str(pos).split(":")
            cands[pos] = (al_, float(ax_), float(ay_))
        self.pos = pos
        al, ax, ay = cands[pos]
        self.al = al
        self.x0, self.y0 = self._xy(al, ax, ay)
        # ordem das letras de baixo: do centro para fora (+ um pouco de acaso)
        n = len(self.gl_b)
        for i2, g in enumerate(self.gl_b):
            g["u"] = abs(i2 - (n - 1) / 2) / max(1, n / 2) + self.rng.random() * 0.25
        mx = max(g["u"] for g in self.gl_b) or 1
        for g in self.gl_b:
            g["u"] /= mx
        self._estatico = None

    def _xy(self, al, ax, ay):
        x0 = {"c": ax * W - self.bw / 2, "e": ax * W, "d": ax * W - self.bw}[al]
        y0 = ay * H - self.bh / 2
        y0 = min(max(y0, 0.11 * H), 0.735 * H - self.bh)  # nunca encosta na legenda de fala
        return x0, y0

    def caixa(self):
        return (self.x0, self.y0, self.x0 + self.bw, self.y0 + self.bh)

    # -------------------------------------------------- animação "cascata 3D"
    def _estado(self, t):
        """devolve (canvas RGBA, origem) do bloco no instante t."""
        E = ESTILO
        m = int(80 + 0.6 * self.cap_b)
        cw, ch = int(self.bw + 2 * m), int(self.bh + 2 * m)
        A_b = np.zeros((ch, cw), np.float32)   # alfa da linha de baixo
        G_b = np.zeros((ch, cw), np.float32)   # brilho de impacto
        A_t = np.zeros((ch, cw), np.float32)   # alfa da linha de cima
        ox, oy = self.x0 - m, self.y0 - m
        sai = E["dest_sai"]

        def colar(dst, im, cx, cy, a):
            arr = np.asarray(im, np.float32) / 255 * a
            h, w = arr.shape
            x0, y0 = int(round(cx - w / 2 - ox)), int(round(cy - h / 2 - oy))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(cw, x0 + w), min(ch, y0 + h)
            if xb <= xa or yb <= ya:
                return
            np.maximum(dst[ya:yb, xa:xb], arr[ya - y0:yb - y0, xa - x0:xb - x0], out=dst[ya:yb, xa:xb])

        # ---- linha de baixo: letras caem grandes/desfocadas e assentam com quique
        yb_top = self.y0 + self.cap_t + self.gap
        xl = {"c": self.x0 + (self.bw - self.lw_b) / 2, "e": self.x0, "d": self.x0 + self.bw - self.lw_b}[self.al]
        cap = self.cap_b
        nb = len(self.gl_b)
        for i, g in enumerate(self.gl_b):
            w0, h0 = g["im"].size
            cx = xl + g["x"] + w0 / 2
            cy = yb_top + cap + g["y"] + h0 / 2
            p = (t - self.t_base - g["u"] * E["dest_cascata"]) / E["dest_letra"]
            if p <= 0:
                continue
            p = min(1.0, p)
            esc = 1 + 0.55 * (1 - ease_out_back(p))
            dy = 0.30 * cap * (1 - ease_out(p))
            blur = 0.10 * cap * (1 - ease_out(min(1, p * 1.4)))
            a = min(1, p / 0.35)
            # saída: sobe, desfoca e some, da esquerda pra direita
            if t > self.t_fim:
                q = min(1, max(0, (t - self.t_fim - (i / max(1, nb)) * sai * 0.5) / (sai * 0.5)))
                dy -= 0.28 * cap * ease_in(q); blur += 0.08 * cap * q; a *= 1 - q; esc *= 1 + 0.08 * q
            if a <= 0.003:
                continue
            im = g["im"]
            if abs(esc - 1) > 0.004:
                im = im.resize((max(1, int(w0 * esc)), max(1, int(h0 * esc))), Image.BILINEAR)
            if blur > 0.6:
                im = im.filter(ImageFilter.GaussianBlur(float(blur)))
            colar(A_b, im, cx, cy + dy, a)
            # brilho de impacto quando a letra assenta
            if 0.45 < p < 1 and t <= self.t_fim:
                gl = g.get("_glow")
                if gl is None:
                    gl = g["_glow"] = g["im"].filter(ImageFilter.GaussianBlur(float(0.22 * cap)))
                colar(G_b, gl, cx, cy, 0.85 * math.sin(math.pi * (p - 0.45) / 0.55))

        # ---- linha de cima: palavra a palavra sobe de trás de uma máscara
        xl_t = {"c": self.x0 + (self.bw - self.lw_t) / 2, "e": self.x0, "d": self.x0 + self.bw - self.lw_t}[self.al]
        cap_t = self.cap_t
        base_t = self.y0 + cap_t                     # linha de base do topo (a "máscara")
        corte = base_t + 0.30 * cap_t - oy            # nada aparece abaixo disso enquanto sobe
        npal = max(g.get("palavra", 0) for g in self.gl_t) + 1
        for g in self.gl_t:
            k = g.get("palavra", 0)
            p = (t - self.t_topo - k * E["dest_palavra"]) / E["dest_sobe"]
            if p <= 0:
                continue
            p = min(1.0, p)
            dy = 1.05 * cap_t * (1 - ease_out(p))
            a = min(1, p / 0.5)
            if t > self.t_fim:
                q = min(1, max(0, (t - self.t_fim - k / npal * sai * 0.3) / (sai * 0.6)))
                dy -= 0.5 * cap_t * ease_in(q); a *= 1 - q
            if a <= 0.003:
                continue
            w0, h0 = g["im"].size
            tmp = np.zeros_like(A_t)
            colar(tmp, g["im"], xl_t + g["x"] + w0 / 2, base_t + g["y"] + h0 / 2 + dy, a)
            if p < 1:
                tmp[int(max(0, corte)):, :] = 0
            np.maximum(A_t, tmp, out=A_t)

        # ---- composição em camadas (efeito 3D)
        img = np.zeros((ch, cw, 4), np.float32)

        def camada(alpha, cor, off=(0, 0), raio=0, opac=1.0):
            if alpha.max() <= 0:
                return
            al = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8))
            if raio > 0.5:
                al = al.filter(ImageFilter.GaussianBlur(float(raio)))
            al = np.asarray(al, np.float32) / 255 * opac
            al = np.roll(al, (int(off[1]), int(off[0])), axis=(0, 1))
            a = al[..., None]
            img[..., :3] = img[..., :3] * (1 - a) + np.array(cor, np.float32) * a
            img[..., 3:] = img[..., 3:] * (1 - a) + a

        camada(A_b, (0, 0, 0), (0.02 * cap, 0.05 * cap), 0.07 * cap, 0.45)     # sombra da base no vídeo
        camada(G_b, (255, 250, 235), raio=0, opac=0.55)                          # brilho de impacto
        camada(A_b, (255, 255, 255))                                            # base
        camada(A_t, (0, 0, 0), (0.03 * cap_t, 0.10 * cap_t), 0.12 * cap_t, 0.70)  # sombra do topo SOBRE a base
        camada(A_t, (255, 255, 255))                                            # topo
        # img está pré-multiplicada → converte para alfa reto
        al = img[..., 3:]
        rgb = np.where(al > 1e-4, img[..., :3] / np.maximum(al, 1e-4), 0)
        rgba = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        return rgba, (int(ox), int(oy))

    def desenhar(self, layer, t):
        E = ESTILO
        if t < self.t_topo or t > self.t_fim + E["dest_sai"]:
            return
        t_pronto = max(self.t_base + E["dest_cascata"] + E["dest_letra"], self.t_topo + 3 * E["dest_palavra"] + E["dest_sobe"])
        if t_pronto <= t <= self.t_fim:
            if self._estatico is None:
                self._estatico = self._estado(t_pronto + 0.01)
            im, (ox, oy) = self._estatico
            # "respira": cresce bem devagar enquanto está na tela
            z = 1 + E["dest_respira"] * (t - t_pronto) / max(0.3, self.t_fim - t_pronto)
            if z > 1.001:
                w, h = im.size
                im = im.resize((int(w * z), int(h * z)), Image.BILINEAR)
                ox -= (im.size[0] - w) // 2; oy -= (im.size[1] - h) // 2
            layer.alpha_composite(im, (ox, oy))
            return
        im, (ox, oy) = self._estado(t)
        if t > self.t_fim:   # mantém o tamanho final do "respira" durante a saída
            z = 1 + E["dest_respira"]
            w, h = im.size
            im = im.resize((int(w * z), int(h * z)), Image.BILINEAR)
            ox -= (im.size[0] - w) // 2; oy -= (im.size[1] - h) // 2
        layer.alpha_composite(im, (ox, oy))


def ler_audio(arq, sr=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def rostos_por_tempo(base, dur):
    import cv2
    fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-vf", "fps=5,scale=540:960", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    res, k = [], 0
    while True:
        b = p.stdout.read(540 * 960)
        if len(b) < 540 * 960:
            break
        g = np.frombuffer(b, np.uint8).reshape(960, 540)
        fs = fc.detectMultiScale(g, 1.1, 5, minSize=(50, 50))
        for x, y, w, h in fs:
            # caixa do rosto + cabelo, em 1080x1920
            res.append((k / 5, (x - 0.25 * w) * 2, (y - 0.45 * h) * 2, (x + 1.25 * w) * 2, (y + 1.3 * h) * 2))
        k += 1
    p.wait()
    return res


class TransicaoPacote:
    """Transição do pacote do cliente (Vintage Film Leader): overlay em modo TELA (screen),
    com o pico de brilho exatamente no corte, + o efeito sonoro original do arquivo."""

    def __init__(self, tc, item):
        self.tc, self.item = tc, item
        self.tipo = "pacote:" + item["nome"]
        arq = os.path.join(TRANSICOES, item["nome"] + ".mp4")
        if not os.path.exists(arq):
            raise SystemExit(f"falta {arq}: rode scripts/preparar_transicoes.py (baixa o pacote do Drive)")
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", arq] + DEC_709 + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True, check=True)
        fr = np.frombuffer(r.stdout, np.uint8)
        self.frames = fr[: len(fr) // (W * H * 3) * W * H * 3].reshape(-1, H, W, 3)
        self.ini = tc - item["pico_s"]
        self.fim = self.ini + len(self.frames) / FPS
        self.audio = ler_audio(arq)

    def ativa(self, t):
        return self.ini <= t < self.fim

    def zoom(self, t):
        if not self.ativa(t):
            return 1.0
        return 1 + 0.035 * math.exp(-((t - self.tc) / 0.12) ** 2)   # empurrãozinho no corte

    def aplicar(self, frame, t):
        if not self.ativa(t):
            return frame
        j = min(len(self.frames) - 1, int((t - self.ini) * FPS))
        ov = self.frames[j].astype(np.uint16)
        f = frame.astype(np.uint16)
        return (255 - ((255 - f) * (255 - ov)) // 255).astype(np.uint8)   # modo Tela


def zoom_frame(fr, z):
    if z <= 1.001:
        return fr
    im = Image.fromarray(fr)
    cw, ch = W / z, H / z
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)))


def escolher_transicoes(pedidos):
    """'auto' alterna luz/queimado sem repetir arquivo; aceita categoria (luz/queimado/numeros) ou nome (luz_20)."""
    cat = json.load(open(os.path.join(TRANSICOES, "catalogo.json")))["transicoes"]
    boas = [c for c in cat if c.get("aprovada")]
    rng = random.Random(7)
    pools = {k: rng.sample([c for c in boas if c["categoria"] == k], len([c for c in boas if c["categoria"] == k]))
             for k in ("luz", "queimado", "numeros")}
    usados, out = set(), []
    for n, pedido in enumerate(pedidos):
        if pedido == "auto":
            pedido = ["luz", "queimado"][n % 2]
        if pedido in pools:
            item = next((c for c in pools[pedido] if c["n"] not in usados), pools[pedido][0])
        else:
            item = next(c for c in boas if c["nome"] == pedido or str(c["n"]) == pedido)
        usados.add(item["n"])
        out.append(item)
    return out


def ler_transcricao(path):
    T = json.load(open(path))
    ws = T["palavras"] if isinstance(T, dict) else T
    return [{"w": w["w"], "ini": float(w["ini"]), "fim": float(w["fim"])} for w in ws if w["w"].strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--transcricao", required=True, help="JSON do transcrever.py (decupagem-profissional) do vídeo decupado")
    ap.add_argument("--destaques", required=True, help="{'correcoes': {...}, 'destaques': [...]} (ver exemplos/)")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--so-frames", help="lista de tempos: gera só PNGs de conferência (rápido)")
    ap.add_argument("--voz", help="voz já limpa (limpar_voz.py); substitui o áudio do vídeo")
    ap.add_argument("--musica", help="trilha instrumental (mp3/wav); entra com ducking sob a voz")
    ap.add_argument("--musica-db", type=float, default=-1,
                    help="volume base da trilha antes do ducking (-1 = ~12 dB abaixo da fala; a cliente achou -15 e -9 baixas)")
    ap.add_argument("--master-lufs", type=float, default=-11,
                    help="volume final (a cliente pediu mais alto que -14: padrão -11 LUFS, pico <= -2 dBTP)")
    ap.add_argument("--musica-ini", type=float, default=None, help="ponto da trilha (s); padrão: 1ª batida forte")
    ap.add_argument("--duck", type=float, default=3)
    ap.add_argument("--musica-fade-in", type=float, default=0.05)
    ap.add_argument("--sons", default=SONS, help="pasta dos efeitos dos destaques (sobe/impacto/brilho/sai)")
    ap.add_argument("--sem-sfx", action="store_true", help="desliga os efeitos sonoros dos destaques")
    ap.add_argument("--sfx-db", type=float, default=0, help="+ deixa os efeitos mais baixos, - mais altos")
    ap.add_argument("--transicoes", default="", help="tempos dos cortes (s) que recebem transição do pacote")
    ap.add_argument("--transicoes-arq", default="auto", help="auto | lista: luz,queimado,numeros ou nomes (luz_20)")
    ap.add_argument("--transicao-db", type=float, default=9, help="som da transição, dB abaixo da voz")
    ap.add_argument("--transicao-sem-som", action="store_true")
    a = ap.parse_args()

    palavras = ler_transcricao(a.transcricao)
    D = json.load(open(a.destaques))
    tmp = tempfile.mkdtemp(prefix="serenari_")
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)) or ".", exist_ok=True)
    base_nome = os.path.splitext(a.saida)[0]

    # ---- vídeo base em 1080x1920@30 (cover, enquadramento como gravado: SEM zoom)
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p",
         "-c:v", "libx264", "-preset", "fast", "-crf", "14"] + TAG_709 + ["-an", base])
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base]))

    # ---- destaques e legenda
    rostos = rostos_por_tempo(base, dur)
    destaques, idx, anterior = [], 0, None
    for sp in D.get("destaques", []):
        d = Destaque(sp, palavras, idx)
        rr = [r[1:] for r in rostos if d.t_topo - 0.3 <= r[0] <= d.t_fim + 0.3]
        d.preparar(rr, anterior)
        anterior = (anterior or []) + [d.pos]
        idx = d.ultima + 1
        destaques.append(d)
        print(f"destaque '{sp['topo']} / {sp['base']}' {d.t_topo:.2f}-{d.t_fim:.2f}s pos={d.pos}", flush=True)
    for x, y in zip(destaques, destaques[1:]):
        x.t_fim = min(x.t_fim, y.t_topo - ESTILO["dest_sai"] - 0.03)
    bloqueios = [(d.t_topo, d.t_fim + ESTILO["dest_sai"]) for d in destaques]
    cobertas = {i for d in destaques for i in range(d.primeira, d.ultima + 1)}
    leg = Legendas(palavras, bloqueios, {k.lower(): v for k, v in D.get("correcoes", {}).items()}, cobertas)
    # conferência: toda palavra falada aparece no destaque ou na legenda de baixo
    na_leg = {x["k"] for gr in leg.grupos if gr["fim"] - gr["ini"] >= 0.15 for x in gr["ws"]}
    faltam = [f'{w["w"]}@{w["ini"]:.2f}' for i, w in enumerate(palavras)
              if i not in cobertas and i not in na_leg and any(ch.isalnum() for ch in w["w"])]
    curtas = [f'{" ".join(x["txt"] for x in gr["ws"])}@{gr["ini"]:.2f}' for gr in leg.grupos if gr["fim"] - gr["ini"] < 0.25]
    if curtas:
        print("aviso legenda: legendas rápidas (<0,25 s), tire ou troque um destaque: " + ", ".join(curtas), flush=True)
    print("ATENÇÃO legenda: palavras faladas sem legenda: " + ", ".join(faltam) if faltam else
          f"legenda: todas as {len(palavras)} palavras aparecem ✅", flush=True)

    # ---- transições do pacote
    tempos = [float(x) for x in a.transicoes.split(",") if x.strip()]
    pedidos = [x.strip() for x in a.transicoes_arq.split(",")] if a.transicoes_arq != "auto" else ["auto"] * len(tempos)
    pedidos = (pedidos * len(tempos))[:len(tempos)] if pedidos else []
    trans = [TransicaoPacote(t, it) for t, it in zip(tempos, escolher_transicoes(pedidos))] if tempos else []
    for tr in trans:
        print(f"transição {tr.tipo} no corte {tr.tc:.2f}s", flush=True)

    def compor(fr, t):
        z = max([tr.zoom(t) for tr in trans] or [1.0])
        fr = zoom_frame(np.ascontiguousarray(fr), z)
        for tr in trans:
            fr = tr.aplicar(fr, t)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        leg.desenhar(layer, t)
        for d in destaques:
            d.desenhar(layer, t)
        bb = layer.getbbox()
        if bb:
            fr = np.array(fr)
            Lr = np.asarray(layer.crop(bb), np.float32)
            al = Lr[..., 3:4] / 255
            reg = fr[bb[1]:bb[3], bb[0]:bb[2]].astype(np.float32)
            fr[bb[1]:bb[3], bb[0]:bb[2]] = (reg * (1 - al) + Lr[..., :3] * al).astype(np.uint8)
        return fr

    if a.so_frames:
        for ts in a.so_frames.split(","):
            t = float(ts)
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", base, "-frames:v", "1"] + DEC_709 +
                               ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
            fr = np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3)
            out = f"{base_nome}_t{ts}.png"
            Image.fromarray(compor(fr, t)).save(out)
            print(out)
        return

    # ---- quadro a quadro (vídeo sem áudio)
    print("renderizando...", flush=True)
    vid = os.path.join(tmp, "video.mp4")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base] + DEC_709 + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-"] + ENC_709 + ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            vid], stdin=subprocess.PIPE)
    for k in range(int(round(dur * FPS))):
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        enc.stdin.write(np.ascontiguousarray(compor(np.frombuffer(b, np.uint8).reshape(H, W, 3), k / FPS)).tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()

    # ---- trilha de efeitos (SFX dos destaques + som das transições), níveis relativos à voz
    voz_arq = a.voz or a.video
    aud_voz = ler_audio(voz_arq)
    jan = aud_voz[: len(aud_voz) // 480 * 480].reshape(-1, 480)
    rms_j = np.sqrt((jan ** 2).mean(1) + 1e-12)
    fala = float(np.sqrt((rms_j[rms_j > np.percentile(rms_j, 60)] ** 2).mean()))
    fx = np.zeros(int(dur * SR) + SR, np.float32)

    def mixar(sinal, t0, db):
        if sinal is None or not len(sinal):
            return
        r = float(np.sqrt((sinal[np.abs(sinal) > 1e-4] ** 2).mean() + 1e-12))
        g = fala / r * 10 ** (-db / 20)
        i0 = int(round(t0 * SR)); a0 = max(0, i0); s0 = a0 - i0
        n = min(len(fx) - a0, len(sinal) - s0)
        if n > 0:
            fx[a0:a0 + n] += sinal[s0:s0 + n] * g

    def som(nome):
        for ext in (".mp3", ".wav"):
            p = os.path.join(a.sons, nome + ext)
            if os.path.exists(p):
                return ler_audio(p)
        return None

    if not a.sem_sfx:
        for k, d in enumerate(destaques):
            v = k % 3 + 1
            mixar(som(f"sobe_{v}"), d.t_topo - 0.06, 15 + a.sfx_db)
            pouso = d.t_base + 0.55 * ESTILO["dest_letra"] - 0.02
            mixar(som(f"impacto_{v}"), pouso, 11 + a.sfx_db)
            mixar(som(f"brilho_{v}"), pouso + 0.02, 21 + a.sfx_db)
            mixar(som(f"sai_{k % 2 + 1}"), d.t_fim - 0.02, 20 + a.sfx_db)
    if not a.transicao_sem_som:
        for tr in trans:
            mixar(tr.audio, tr.ini, a.transicao_db)
    fx_wav = os.path.join(tmp, "fx.wav")
    with wave.open(fx_wav, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(fx, -1, 1) * 32767).astype(np.int16).tobytes())

    # ---- mix final (cadeia de voz e trilha da skill estilo-rb)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", voz_arq, "-i", fx_wav]
    af = ("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
          "equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
          "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,asplit=2[voz][sc];"
          "[2:a]aformat=sample_rates=48000:channel_layouts=stereo[fx];")
    mix = ["[voz]", "[fx]"]
    if a.musica:
        vd = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.musica, "-af", "volumedetect", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        mv = re.search(r"mean_volume: (-?[\d.]+) dB", vd)
        ajuste = (-19.0 - float(mv.group(1))) if mv else 0.0
        if a.musica_ini is None:
            b = subprocess.run(["ffmpeg", "-v", "error", "-t", "2.5", "-i", a.musica, "-ac", "1", "-ar", "11025",
                                "-f", "s16le", "-"], capture_output=True).stdout
            x = np.frombuffer(b, np.int16).astype(float)
            e = np.array([np.sqrt((x[i:i + 256] ** 2).mean()) for i in range(0, max(1, len(x) - 256), 128)])
            on = np.maximum(np.diff(e), 0)[:int(2 * 11025 / 128)]
            a.musica_ini = max(0.0, float(on.argmax()) * 128 / 11025 - 0.02) if len(on) else 0.0
        cmd += ["-stream_loop", "-1", "-ss", f"{a.musica_ini:.3f}", "-i", a.musica]
        af += (f"[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.musica_db + ajuste:.2f}dB,"
               f"afade=t=in:d={a.musica_fade_in},afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2[m];"
               f"[m][sc]sidechaincompress=threshold=0.03:ratio={a.duck:g}:attack=20:release=350[md];")
        mix.append("[md]")
    else:
        af += "[sc]anullsink;"
    af += (f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,"
           f"apad=pad_dur=1,loudnorm=I={a.master_lufs:g}:TP=-2:LRA=9,aresample=192000,"
           "alimiter=limit=0.72:attack=0.1:release=60:level=false,alimiter=limit=0.72:attack=0.1:release=60:level=false,"
           "volume=2dB,alimiter=limit=0.74:attack=0.1:release=60:level=false,"
           "alimiter=limit=0.74:attack=0.1:release=60:level=false,"
           f"aresample=48000,asetpts=N/SR/TB,atrim=end={dur:.3f}[a]")
    cmd += ["-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
            "-movflags", "+faststart", "-shortest", a.saida]
    subprocess.run(cmd, check=True)

    def st(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    open(base_nome + ".srt", "w").write("\n".join(
        f"{n}\n{st(g['ini'])} --> {st(g['fim'])}\n{' '.join(w['txt'] for w in g['ws'])}\n"
        for n, g in enumerate(leg.grupos, 1)))
    print("PRONTO:", a.saida, "| legenda:", base_nome + ".srt")


if __name__ == "__main__":
    main()
