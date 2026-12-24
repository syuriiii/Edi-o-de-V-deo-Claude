#!/usr/bin/env python3
"""Aplica o estilo Dra. Ingrid Villarraso num vídeo JÁ DECUPADO (9:16).

Adaptado do legendar.py da estilo-rb (mesma interface e mesma cadeia de áudio), com o visual desta cliente:
  - zoom in / zoom out alternado em cada take (usa o decupado_relatorio.json da decupagem)
  - transições Vintage Film Leader (trilha gerada por transicoes.py, aplicada em modo screen + som próprio)
  - DESTAQUES: Creato Display ExtraBold (letras surgem em ordem aleatória) + Apple Garamond Bold Italic
    (sobe de baixo, desfocada e maior), linhas coladas, sombra realista em 4 camadas; a linha de baixo
    fica por cima e projeta sombra na de cima (efeito 3D de camadas)
  - legenda de fala normal: Montserrat Bold 44 px, linha de base y=1584, 2–3 palavras, some no destaque
  - SFX: click na entrada da Creato, pop-whoosh na Garamond, extras contextuais ("clique na bio")
  - sem logo (a cliente não usa); --logo existe só se ela passar a usar
  - cor: NÃO mexe (a cor vem da conversão padrão da skill conversao-hdr)

Uso:
  python3 legendar.py final/decupado_cauda.mp4 --transcricao trabalho/final/decupado_cauda.json \
      --destaques trabalho/destaques.json --relatorio final/decupado_relatorio.json \
      --saida final/video.mp4 [--leak trabalho/leak.mp4] [--voz audio/voz_df.wav] [--musica trilha.mp3] \
      [--so-frames 1.5,6.8,11] [--fundo-preto]

destaques.json (modelo em exemplos/destaques_lipsday.json):
{
  "correcoes": {"pra": "para"},                      # só na legenda normal (o destaque é escrito à mão)
  "destaques": [
    {"de": 0.37, "ate": 2.10,                        # início da 1ª palavra / fim da última palavra falada
     "linhas": [{"f": "C", "txt": "Uma notícia triste"},
                {"f": "G", "txt": "pra te dar"}]},   # "de" da linha é opcional: acha a palavra na transcrição
    {"de": 27.4, "ate": 28.3, "linhas": [{"f": "G", "txt": "nos meus stories"}],
     "segura": 0.6, "sfx_extra": {"som": "clique_bio", "em": "stories"}}
  ]
}
f = "C" (Creato Display ExtraBold) ou "G" (Apple Garamond Bold Italic). 1 ou 2 linhas por destaque.
"""
import argparse
import json
import os
import random
import re
import subprocess
import tempfile

import numpy as np
from icones3d import montar_icones  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA_FONTES = os.path.join(AQUI, "..", "fontes")
SONS_PADRAO = os.path.join(AQUI, "..", "assets", "sons")
FONTES = {
    "C": os.path.join(PASTA_FONTES, "CreatoDisplay-ExtraBold.otf"),
    "G": os.path.join(PASTA_FONTES, "AppleGaramond-BoldItalic.ttf"),
    "M": os.path.join(PASTA_FONTES, "Montserrat-Bold.ttf"),
}
W, H, FPS = 1080, 1920, 30
# ---- medidas tiradas do vídeo de referência pixel a pixel (720x1280 x 1,5) ----
TAM = {"C": 87, "G": 117, "M": 44}          # px tipográficos
TRACK = {"C": -0.01, "G": -0.01, "M": 0.0}  # espaçamento entre letras (-1 = -1% do tamanho)
MIN_LARG = {"C": 470, "G": 450}              # palavras curtas crescem até 1,5x para ter presença
DEST_CENTRO_Y = 1240                         # centro do bloco de destaque (~64,5% da altura)
CAIXA_Y0, CAIXA_Y1 = 1000, 1440              # faixa onde os destaques são desenhados
LEG_BASE = 1584                              # linha de base da legenda normal (82,5% da altura)
LEG_MAX_PALAVRAS, LEG_MAX_CHARS = 3, 20
LOGO_LARGURA, LOGO_TOPO = 152, 1667          # só se --logo for usado
ZOOM_IN, ZOOM_OUT = (1.00, 1.07), (1.11, 1.04)
ZOOM_CENTRO = (0.5, 0.45)
# sombra realista: (ox, oy, desfoque, opacidade) — contato + média + ambiente (sem contorno/extrusão)
SOMBRA_3D = [(0, 2, 1.8, 0.38), (2, 6, 5.0, 0.34), (4, 13, 12.0, 0.32), (6, 22, 24.0, 0.26)]
SOMBRA_LEG = [(0, 3, 4.0, 0.45)]
FRACAS = {"pra", "para", "de", "do", "da", "dos", "das", "a", "o", "as", "os", "e", "que", "no", "na", "nos",
          "nas", "um", "uma", "meu", "minha", "seu", "sua", "em", "com", "por", "se", "eu", "te", "me", "ao"}
RAQM = features.check("raqm")


def ease_out(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def ease_io(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def norm(w):
    return re.sub(r"[^\wÀ-ÿ]", "", w.lower())


# ------------------------------------------------------------------ tipografia
class Linha:
    def __init__(self, fonte, txt, minw=0, maxw=980):
        self.f, self.txt = fonte, txt
        size = TAM[fonte]
        if minw:
            w0 = Linha(fonte, txt).w
            if w0 < minw:
                size = int(min(TAM[fonte] * 1.5, TAM[fonte] * minw / w0))
        while True:
            self.font = ImageFont.truetype(FONTES[fonte], size)
            self.tr = TRACK[fonte] * size
            xs, x = [], 0.0
            for ch in txt:
                xs.append(x)
                x += self.font.getlength(ch) + self.tr
            self.w = x - self.tr
            # Garamond desenhada por palavra (mantém a ligadura "fi" de "Confiou"); largura real da string
            if fonte == "G" and RAQM:
                self.w = self.font.getlength(txt) + self.tr * (len(txt) - 1)
            if self.w <= maxw or size < 40:
                break
            size -= 2
        self.xs, self.size = xs, size

    def desenhar(self, mask, cx, base, alfas=None):
        d = ImageDraw.Draw(mask)
        x0 = cx - self.w / 2
        if alfas is None and self.f == "G" and RAQM:
            x = x0
            for p in self.txt.split(" "):
                d.text((x, base), p, font=self.font, fill=255, anchor="ls")
                x += self.font.getlength(p + " ") + self.tr * (len(p) + 1)
            return
        for i, ch in enumerate(self.txt):
            a = 255 if alfas is None else int(255 * alfas[i])
            if a > 0 and ch != " ":
                d.text((x0 + self.xs[i], base), ch, font=self.font, fill=a, anchor="ls")


def _altura(fonte, size, ch):
    return -ImageFont.truetype(FONTES[fonte], int(size)).getbbox(ch, anchor="ls")[1]


def baselines(linhas, centro=DEST_CENTRO_Y):
    """Linhas coladas: a altura-x da linha de baixo começa logo abaixo da linha de base da de cima."""
    fs = [l.f for l in linhas]
    if len(fs) == 1:
        return [centro + _altura(fs[0], linhas[0].size, "x") / 2]
    top, bot = linhas
    folga = {("C", "G"): -2, ("G", "C"): 4, ("C", "C"): 10, ("G", "G"): 6}[tuple(fs)]
    gap = _altura(bot.f, bot.size, "x") + folga
    alt_top = _altura(top.f, top.size, "H")
    b0 = centro - (alt_top + gap) / 2 + alt_top
    return [b0, b0 + gap]


class Destaque:
    def __init__(self, spec, t_linhas, t_fim, seed):
        self.linhas = [Linha(l["f"], l["txt"], minw=l.get("minw", MIN_LARG[l["f"]])) for l in spec["linhas"]]
        if len(self.linhas) > 2:
            raise SystemExit("destaque com mais de 2 linhas não faz parte do estilo")
        self.bases = baselines(self.linhas, spec.get("centro_y", DEST_CENTRO_Y))
        self.t_linhas, self.t_ini, self.t_fim = t_linhas, t_linhas[0], t_fim
        rnd = random.Random(seed)
        self.delays = [[rnd.uniform(0, 0.30) for _ in l.txt] for l in self.linhas]

    def camadas(self, t):
        """Uma máscara L por linha (ordem de desenho = de cima para baixo)."""
        if t < self.t_ini or t > self.t_fim:
            return []
        hh = CAIXA_Y1 - CAIXA_Y0
        out = []
        saida = min(1.0, (self.t_fim - t) / 0.10)
        for k, (ln, base, t0) in enumerate(zip(self.linhas, self.bases, self.t_linhas)):
            lt = t - t0
            if lt < 0:
                continue
            b = base - CAIXA_Y0
            m = Image.new("L", (W, hh), 0)
            if ln.f == "C":   # letras surgem em ordem aleatória, fade de 0,10 s cada (~0,4 s no total)
                ln.desenhar(m, W / 2, b, [min(1, max(0, (lt - dl) / 0.10)) * saida for dl in self.delays[k]])
            else:             # sobe 55 px, sai do desfoque (9 px) e encolhe de 110% para 100% em 0,42 s
                p = ease_out(lt / 0.42)
                ln.desenhar(m, W / 2, b)
                if p < 1 or saida < 1:
                    esc = 1 + 0.10 * (1 - p)
                    if esc != 1:
                        cw, ch = int(W * esc), int(hh * esc)
                        cy = b - 30
                        ox, oy = int((cw - W) / 2), int(cy * esc - cy)
                        m = m.resize((cw, ch), Image.BICUBIC).crop((ox, oy, ox + W, oy + hh))
                    if 9 * (1 - p) > 0.3:
                        m = m.filter(ImageFilter.GaussianBlur(9 * (1 - p)))
                    m = m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, -int(55 * (1 - p))))
                    m = Image.fromarray((np.asarray(m) * (min(1, lt / 0.25) * saida)).astype(np.uint8))
            out.append(m)
        return out


def compor(frame, m, y0, sombras):
    a = np.asarray(m, dtype=np.float32) / 255
    if a.max() <= 0:
        return
    reg = frame[y0:y0 + a.shape[0]].astype(np.float32)
    for ox, oy, bl, op in sombras:
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(bl)), dtype=np.float32) / 255
        reg *= (1 - np.roll(np.roll(sh, oy, 0), ox, 1) * op)[..., None]
    reg = reg * (1 - a)[..., None] + 255 * a[..., None]
    frame[y0:y0 + a.shape[0]] = reg.astype(np.uint8)


# ------------------------------------------------------------------ montagem dos destaques e legendas
def montar_destaques(D, palavras, dur):
    specs = sorted(D.get("destaques", []), key=lambda d: d["de"])
    prov = []
    for sp in specs:
        tl = []
        for j, l in enumerate(sp["linhas"]):
            if "de" in l:
                tl.append(float(l["de"]))
            elif j == 0:
                tl.append(float(sp["de"]) - 0.06)
            else:   # a 2ª linha entra quando a 1ª palavra dela é falada
                alvo = norm(l["txt"].split()[0])
                cand = [p for p in palavras if sp["de"] - 0.05 <= p["ini"] <= sp["ate"] + 0.3
                        and norm(p["w"]) == alvo and p["ini"] >= tl[-1]]
                tl.append(cand[0]["ini"] - 0.06 if cand else tl[-1] + 0.35)
        prov.append((sp, tl, float(sp["ate"]) + sp.get("segura", 0.45)))
    out = []
    for j, (sp, tl, tf) in enumerate(prov):
        tf = float(sp["sai"]) if "sai" in sp else max(tf, tl[-1] + 0.9)   # "sai": saída manual
        if j + 1 < len(prov):
            tf = min(tf, prov[j + 1][1][0] - 0.04)
        out.append(Destaque(sp, tl, min(tf, dur - 0.05), seed=j))
    return out


def legendas(palavras, destaques, corr, dur):
    um = {k.lower(): v for k, v in corr.items() if " " not in k.strip()}
    varias = {k: v for k, v in corr.items() if " " in k.strip()}
    ws = []
    for p in palavras:
        m = re.match(r"^(\W*)(.*?)(\W*)$", p["w"].strip())
        pre, nucleo, pos = m.groups()
        if nucleo.lower() in um:
            rep = um[nucleo.lower()]
            p = dict(p, w=pre + (rep[:1].upper() + rep[1:] if nucleo[:1].isupper() else rep) + pos)
        ws.append(dict(p, w=p["w"].strip()))
    blocos, atual = [], []
    for p in ws:
        if atual and (len(atual) >= LEG_MAX_PALAVRAS or len(" ".join(x["w"] for x in atual + [p])) > LEG_MAX_CHARS
                      or p["ini"] - atual[-1]["fim"] > 0.25 or atual[-1]["w"][-1:] in ".,!?"):
            blocos.append(atual)
            atual = []
        atual.append(p)
    if atual:
        blocos.append(atual)
    for i in range(len(blocos) - 1):        # nunca termina bloco em palavra fraca (pra, de, que...)
        b, nb = blocos[i], blocos[i + 1]
        if len(b) > 1 and norm(b[-1]["w"]) in FRACAS and nb[0]["ini"] - b[-1]["fim"] < 0.25:
            nb.insert(0, b.pop())
    for i in range(1, len(blocos)):         # palavra órfã no fim da frase puxa a anterior ("Lips Day")
        b, pb = blocos[i], blocos[i - 1]
        if len(b) == 1 and len(pb) > 1 and pb[-1]["w"][-1:] not in ".,!?" and b[0]["ini"] - pb[-1]["fim"] < 0.25:
            b.insert(0, pb.pop())
    out = []
    for i, b in enumerate(blocos):
        ini = b[0]["ini"]
        fim = min(b[-1]["fim"] + 0.35, blocos[i + 1][0]["ini"] if i + 1 < len(blocos) else dur)
        txt = " ".join(x["w"] for x in b).rstrip(".,!?;:")
        for a_, b_ in varias.items():
            txt = re.sub(rf"\b{re.escape(a_)}\b", b_, txt, flags=re.I)
        out.append((ini, fim, txt))
    return out


# ------------------------------------------------------------------ zoom por take
def cortes_do_relatorio(caminho):
    if not caminho or not os.path.exists(caminho):
        return []
    R = json.load(open(caminho))
    t, cs = 0.0, []
    for s in R.get("segmentos_detalhe", []):
        t += s["fim"] - s["ini"]
        cs.append(round(t, 3))
    return cs[:-1]


def zoom_em(t, cortes, dur):
    bordas = [0.0] + cortes + [dur]
    i = max(k for k in range(len(bordas) - 1) if bordas[k] <= t + 1e-6) if t >= 0 else 0
    i = min(i, len(bordas) - 2)
    a, b = ZOOM_IN if i % 2 == 0 else ZOOM_OUT
    return a + (b - a) * ease_io((t - bordas[i]) / max(0.05, bordas[i + 1] - bordas[i]))


def aplicar_zoom(fr, z):
    if abs(z - 1) < 1e-4:
        return fr
    cx, cy = ZOOM_CENTRO[0] * W, ZOOM_CENTRO[1] * H
    im = Image.fromarray(fr).transform((W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z),
                                       resample=Image.BILINEAR)
    return np.asarray(im).copy()


# ------------------------------------------------------------------ efeitos sonoros
def _pico(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                       capture_output=True).stdout
    x = np.abs(np.frombuffer(r, np.int16).astype(float))
    if not len(x):
        return 0.0
    n = len(x) // 80
    return float(x[:n * 80].reshape(n, 80).mean(1).argmax() * 80 / 8000)


def plano_sfx(destaques, specs, palavras, pasta, base_db):
    if not pasta or not os.path.isdir(pasta):
        return []
    achar = lambda nome: next((os.path.join(pasta, f) for f in sorted(os.listdir(pasta))  # noqa: E731
                               if os.path.splitext(f)[0] == nome), None)
    picos, plano = {}, []

    def por(nome, t, db, no_pico=False):
        f = achar(nome)
        if not f:
            return
        if f not in picos:
            picos[f] = _pico(f)
        plano.append((f, t - (picos[f] if no_pico else 0), base_db + db))

    for dz, sp in zip(destaques, sorted(specs, key=lambda d: d["de"])):
        for ln, t0 in zip(dz.linhas, dz.t_linhas):
            if ln.f == "C":
                por("click", t0, 0)              # click junto da 1ª letra
            else:
                por("pop_whoosh", t0, -1)        # whoosh leve enquanto a Garamond sobe
        ex = sp.get("sfx_extra")
        if ex:
            ex = {"som": ex} if isinstance(ex, str) else ex
            t = dz.t_ini + 0.3
            if ex.get("em"):
                c = [p for p in palavras if norm(p["w"]) == norm(ex["em"]) and p["ini"] >= dz.t_ini - 0.5]
                t = c[0]["ini"] if c else t
            por(ex["som"], t, ex.get("db", 0), no_pico=True)
    return plano


# ------------------------------------------------------------------ render
def ler_quadros(path, desde=0.0, n=None):
    lim = ["-frames:v", str(n)] if n else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{desde:.3f}", "-i", path, *lim, "-vf",
                          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    p.terminate()


def quadro(fr, t, a, ctx):
    if a.fundo_preto:
        fr = np.zeros((H, W, 3), np.uint8)
    else:
        fr = aplicar_zoom(fr, zoom_em(t, ctx["cortes"], ctx["dur"]))
    fr = np.ascontiguousarray(fr)
    if ctx.get("leak") is not None:
        o = ctx["leak"].astype(np.float32) / 255
        fr = (255 * (1 - (1 - fr.astype(np.float32) / 255) * (1 - o))).astype(np.uint8)
    for dz in ctx["destaques"]:
        for m in dz.camadas(t):           # cada linha projeta sombra sobre a anterior
            compor(fr, m, CAIXA_Y0, SOMBRA_3D)
    for ic in ctx.get("icones", []):     # ícones 3D (icones3d.py)
        ic.compor(fr, t)
    if not any(d.t_ini - 0.02 <= t <= d.t_fim + 0.02 for d in ctx["destaques"]) and \
            not any(ic.ativo(t) for ic in ctx.get("icones", [])):
        for ini, fim, txt in ctx["legendas"]:
            if ini <= t < fim:
                m = ctx["leg_cache"].get(txt)
                if m is None:
                    m = Image.new("L", (W, 120), 0)
                    Linha("M", txt).desenhar(m, W / 2, 80)
                    ctx["leg_cache"][txt] = m
                al = min(1, (t - ini) / 0.06)
                compor(fr, m if al >= 1 else m.point(lambda v: int(v * al)), LEG_BASE - 80, SOMBRA_LEG)
                break
    if ctx.get("logo") is not None:
        lg = ctx["logo"]
        x0 = (W - lg.width) // 2
        reg = Image.fromarray(fr[LOGO_TOPO:LOGO_TOPO + lg.height, x0:x0 + lg.width])
        reg.paste(lg, (0, 0), lg)
        fr[LOGO_TOPO:LOGO_TOPO + lg.height, x0:x0 + lg.width] = np.asarray(reg)
    return fr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--transcricao", required=True)
    ap.add_argument("--destaques", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--relatorio", help="decupado_relatorio.json (cortes -> zoom in/out por take)")
    ap.add_argument("--logo", help="a cliente NÃO usa logo; só passe se ela pedir")
    ap.add_argument("--leak", help="trilha de transições gerada por transicoes.py (screen + som)")
    ap.add_argument("--leak-db", type=float, default=-10, help="volume do som das transições")
    ap.add_argument("--sem-som-leak", action="store_true")
    ap.add_argument("--musica", help="trilha instrumental (opcional)")
    ap.add_argument("--musica-db", type=float, default=-15)
    ap.add_argument("--musica-ini", type=float, default=0.0)
    ap.add_argument("--duck", type=float, default=3)
    ap.add_argument("--voz", help="voz limpa (limpar_voz.py); substitui o áudio do vídeo")
    ap.add_argument("--sons", default=SONS_PADRAO)
    ap.add_argument("--sfx-db", type=float, default=-6)
    ap.add_argument("--fade-final", type=float, default=0.35, help="fade do áudio no respiro final (s)")
    ap.add_argument("--so-frames", help="tempos separados por vírgula: só gera PNGs de conferência")
    ap.add_argument("--crf", type=int, default=17, help="qualidade do vídeo final (menor = melhor)")
    ap.add_argument("--audio-kbps", type=int, default=192)
    ap.add_argument("--fundo-preto", action="store_true", help="teste: só textos/transições sobre preto + áudio")
    a = ap.parse_args()

    trans = json.load(open(a.transcricao))
    palavras = [p for p in trans["palavras"] if p["w"].strip()]
    D = json.load(open(a.destaques))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                a.video], capture_output=True, text=True).stdout.strip())
    destaques = montar_destaques(D, palavras, dur)
    ctx = {"destaques": destaques, "legendas": legendas(palavras, destaques, D.get("correcoes", {}), dur),
           "cortes": cortes_do_relatorio(a.relatorio), "dur": dur, "leg_cache": {},
           "icones": montar_icones(D)}
    if a.logo:
        im = Image.open(a.logo).convert("RGBA")
        ctx["logo"] = im.resize((LOGO_LARGURA, round(LOGO_LARGURA * im.height / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)) or ".", exist_ok=True)
    base = os.path.splitext(a.saida)[0]

    if a.so_frames:
        for ts in a.so_frames.split(","):
            t = float(ts)
            fr = next(ler_quadros(a.video, t, n=1))
            ctx["leak"] = next(ler_quadros(a.leak, t, n=1), None) if a.leak else None
            Image.fromarray(quadro(fr, t, a, ctx)).save(f"{base}_t{ts}.png")
            print(f"{base}_t{ts}.png")
        return

    tmp = tempfile.mkdtemp(prefix="iv_")
    vid = os.path.join(tmp, "video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow" if a.crf < 17 else "medium", "-crf", str(a.crf),
                            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-colorspace", "bt709", vid], stdin=subprocess.PIPE)
    leak = ler_quadros(a.leak) if a.leak else None
    n = int(round(dur * FPS))
    for i, fr in enumerate(ler_quadros(a.video)):
        if i >= n:
            break
        ctx["leak"] = next(leak, None) if leak else None
        enc.stdin.write(quadro(fr, i / FPS, a, ctx).tobytes())
        if i % 150 == 0:
            print(f"  quadro {i}/{n}", flush=True)
    enc.stdin.close()
    enc.wait()

    # ---------------- áudio (cadeia da estilo-rb): voz tratada + trilha com ducking + SFX + som das transições
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", a.voz or a.video]
    prox = 2
    af = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
          f"equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
          f"acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,asplit=2[voz][sc];")
    mix = ["[voz]"]
    if a.musica:
        vd = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.musica, "-af", "volumedetect", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        mv = re.search(r"mean_volume: (-?[\d.]+) dB", vd)
        ajuste = (-19.0 - float(mv.group(1))) if mv else 0.0
        cmd += ["-stream_loop", "-1", "-ss", f"{a.musica_ini:.3f}", "-i", a.musica]
        af += (f"[{prox}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.musica_db + ajuste:.2f}dB,"
               f"afade=t=in:d=0.05,afade=t=out:st={max(0, dur - 1.0):.2f}:d=1.0[m];"
               f"[m][sc]sidechaincompress=threshold=0.03:ratio={a.duck:g}:attack=20:release=350[md];")
        mix.append("[md]")
        prox += 1
    else:
        af += "[sc]anullsink;"
    sfx = plano_sfx(destaques, D.get("destaques", []), palavras, a.sons, a.sfx_db)
    for ic in ctx["icones"]:            # todo motion com som: pop-whoosh na entrada de cada ícone
        f = os.path.join(a.sons, ic.spec.get("som", "pop_whoosh") + ".mp3")
        if os.path.exists(f):
            sfx.append((f, ic.t0, a.sfx_db + ic.spec.get("db", -1)))
    for k, (arq, t0, db) in enumerate(sfx):
        cmd += ["-i", arq]
        ms = max(0, int(t0 * 1000))
        af += f"[{prox}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume={db}dB[s{k}];"
        mix.append(f"[s{k}]")
        prox += 1
    if a.leak and not a.sem_som_leak and "audio" in subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", a.leak],
            capture_output=True, text=True).stdout:
        cmd += ["-i", a.leak]
        af += f"[{prox}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.leak_db}dB[lk];"
        mix.append("[lk]")
        prox += 1
    af += (f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,"
           f"apad=pad_dur=1,loudnorm=I=-14:TP=-2:LRA=11,asetpts=N/SR/TB,afade=t=out:st={max(0, dur - a.fade_final):.3f}:d={a.fade_final},"
           f"alimiter=limit=0.82:level=false[a]")
    cmd += ["-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", f"{a.audio_kbps}k",
            "-t", f"{dur:.3f}", "-movflags", "+faststart", a.saida]
    subprocess.run(cmd, check=True)
    rel = {"destaques": [{"linhas": [(l.f, l.txt) for l in d.linhas], "ini": round(d.t_ini, 2),
                          "fim": round(d.t_fim, 2)} for d in destaques],
           "legendas": [(round(x, 2), round(y, 2), z) for x, y, z in ctx["legendas"]], "cortes": ctx["cortes"]}
    json.dump(rel, open(base + "_relatorio_texto.json", "w"), ensure_ascii=False, indent=1)
    print("PRONTO:", a.saida)


if __name__ == "__main__":
    main()
