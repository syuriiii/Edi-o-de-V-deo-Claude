#!/usr/bin/env python3
"""Motor do estilo documentário LED.
uso: render.py <projeto> [--quadros 0.5,2,3.1]   (com --quadros grava só PNGs em quadros/; --cenas 4,11 refaz só essas)
Lê video.json + palavras.json (da voz.py do estilo-motion). Grava imagem.mp4 e eventos.json (para o mixar.py)."""
import argparse, json, os, re, subprocess, sys, zlib
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--quadros"); ap.add_argument("--cenas", help="refaz só estas cenas (índices a partir de 0) e junta com as já prontas"); ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 2))
A = ap.parse_args(); P = os.path.abspath(os.path.expanduser(A.projeto)); FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fontes")
V = json.load(open(f"{P}/video.json")); PJ = json.load(open(f"{P}/palavras.json")); PAL = PJ["palavras"]; FPS = 30
W, H = {"4:3": (1440, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "16:9": (1920, 1080)}[V.get("formato", "4:3")]
U = 1.0 if W != 1920 else 1.15
CLARO = np.array([243, 234, 242], np.float32)      # branco lilás medido na referência (BGR)
MARCA = np.array([13, 107, 196], np.float32) / 255  # laranja do marca-texto
VERDE = (44, 205, 40)

PAL[0]["ini"] = min(PAL[0]["ini"], .06)  # a voz.py já corta o silêncio do começo; o Whisper marca tarde quando a 1ª palavra é número
def tempo(v):  # "#12" = quando a palavra 12 é dita; "#12+0.2"; número = segundos
    if isinstance(v, (int, float)): return float(v)
    m = re.fullmatch(r"#(\d+)([+-][\d.]+)?", v); return max(0, PAL[int(m[1])]["ini"] - .05 + float(m[2] or 0))
DUR = PJ["duracao"] + V.get("respiro", .8); NF = round(DUR * FPS)
CEN = V["cenas"]
for c in CEN: c["f0"] = round(tempo(c["em"]) * FPS)
CEN[0]["f0"] = 0
for a, b in zip(CEN, CEN[1:]):
    if b["f0"] <= a["f0"]: sys.exit(f"cena fora de ordem ou com 0 quadro: {b}")
for i, c in enumerate(CEN): c["i"] = i; c["f1"] = CEN[i + 1]["f0"] if i + 1 < len(CEN) else NF; c["saida"] = CEN[i + 1].get("entrada") if i + 1 < len(CEN) else None

# ---------- legendas ----------
def ler_legendas():
    k = 0; G = []
    for g in V["legendas"].split("|"):
        g = g.strip(); m = re.match(r"([GSXOP]):\s*", g); modo = m[1] if m else "N"; ws = (g[m.end():] if m else g).split(); corta = None
        if modo == "P":  # pilha: "P: linha pequena > LINHA GRANDE" (> ~ = grande em itálica)
            corta = ws.index(">"); ws.pop(corta); ita = ws[corta].startswith("~"); ws[corta] = ws[corta].lstrip("~"); corta = (corta, ita)
        n = lambda t: re.sub(r"\W", "", t.lower())
        for j, w in enumerate(ws):
            if k + j >= len(PAL) or n(w) != n(PAL[k + j]["p"]): sys.exit(f"legenda diverge da fala na palavra {k+j}: '{w}' x '{PAL[k+j]['p'] if k+j < len(PAL) else 'fim'}'")
        G.append({"modo": modo, "corta": corta, "ws": ws, "t": [max(0, PAL[k + j]["ini"] - .04) for j in range(len(ws))], "fim": PAL[k + len(ws) - 1]["fim"]}); k += len(ws)
    if k != len(PAL): sys.exit(f"faltam palavras na legenda a partir de '{PAL[k]['p']}' ({k})")
    for a, b in zip(G, G[1:] + [None]): a["ate"] = min(b["t"][0] if b else DUR, a["fim"] + .7) if b else DUR
    return G
LEG = ler_legendas()
if V.get("escritas"): LEG[-1]["ate"] = LEG[-1]["fim"] + .5
for e in V.get("escritas", []):  # texto que NÃO é falado (pergunta final, referência): {"em","ate","texto","modo"}; mesmas letras da legenda
    m = e.get("modo", "N"); ws = e["texto"].split(); c = None
    if m == "P": i = ws.index(">"); ws.pop(i); c = (i, ws[i].startswith("~")); ws[i] = ws[i].lstrip("~")
    t0 = tempo(e["em"]); LEG.append({"modo": m, "corta": c, "ws": ws, "t": [t0 + j * e.get("passo", .12) for j in range(len(ws))], "fim": 0, "ate": tempo(e["ate"]) if "ate" in e else DUR, "y": e.get("y"), "escuro": e.get("escuro"), **({"tam": e["tam"], "ytop": H * e.get("y", .8)} if e.get("tam") else {})})
_f = {}
def fonte(n, t):
    if (n, t) not in _f: _f[n, t] = ImageFont.truetype(f"{FT}/{n}", t)
    return _f[n, t]
def larg(f, s, tr): return sum(f.getlength(c) for c in s) + tr * f.size * (len(s) - 1)
_g = {}
def glifo(nome, tam, s, tr):  # palavra → máscara alfa com folga (o tracking negativo é da referência)
    k = (nome, tam, s, tr)
    if k not in _g:
        f = fonte(nome, tam); m = tam; im = Image.new("L", (int(larg(f, s, tr)) + 2 * m, int(tam * 1.4) + 2 * m), 0); d = ImageDraw.Draw(im); x = float(m)
        for c in s:
            t = Image.new("L", im.size, 0); ImageDraw.Draw(t).text((x, m), c, font=f, fill=255); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(t))); x += f.getlength(c) + tr * tam
        a = np.asarray(im, np.float32) / 255; _g[k] = (a, cv2.GaussianBlur(a, (0, 0), tam * .10), cv2.GaussianBlur(a, (0, 0), tam * .22), m)
    return _g[k]
def cola(F, g, x, y, op=1., brilho=0., cor=(250, 244, 250), sombra=.75):
    a, b, c, m = g; x = int(round(x - m)); y = int(round(y - m)); h, w = a.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or op <= 0: return
    s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; R = F[y0:y1, x0:x1]
    if sombra: R *= (1 - op * sombra * np.clip(b[s] * 1.2, 0, 1))[..., None]
    if brilho > 0: R += (np.clip(c[s] * 1.7 + b[s] * .8, 0, 1.4) * 215 * brilho * op)[..., None]
    q = (a[s] * op)[..., None]; R *= 1 - q; R += q * np.array(cor, np.float32) * (1 + .1 * brilho)
suave = lambda p: 1 - (1 - min(1, max(0, p))) ** 3
def abre_pilha(g):  # uma pilha vira duas linhas coladas: a pequena encosta na grande, com a mesma margem esquerda ou centro
    i, ita = g["corta"]; W1 = g["ws"][:i]; W2 = g["ws"][i:]; vert = H > W; nb, trb, tb = ("InstrumentSerif-Italic.ttf", -.03, int((250 if vert else 168) * U)) if ita else ("Bricolage-700.ttf", -.04, int((225 if vert else 150) * U))
    mx = W * (.84 if vert else .74); L = larg(fonte(nb, tb), " ".join(W2), trb); tb = int(tb * min(1, mx / L)); tp = int(max(54, min(84, tb * .40)) * U); L1 = larg(fonte("Bricolage-500.ttf", tp), " ".join(W1), -.022); tp = int(tp * min(1, mx / L1))
    yc = H * (g.get("y") or V.get("altura_legenda", .5)); yb = yc - tb * .55
    base = dict(g); a = {**base, "modo": "N", "ws": W1, "t": g["t"][:i], "tam": tp, "ytop": yb + tb * (.30 if ita else .20) - tp * 1.16}
    return [a, {**base, "modo": "S" if ita else "G", "ws": W2, "t": g["t"][i:], "tam": tb, "ytop": yb, "peso": nb}]
LEG = [h for g in LEG for h in (abre_pilha(g) if g["modo"] == "P" else [g])]
def legenda(F, f, claro, dentro=None):
    t = f / FPS
    for g in LEG:
        if not (g["t"][0] <= t < g["ate"]) or g["modo"] == "O": continue
        N, tr, modo = "Bricolage-500.ttf", -.022, g["modo"]; vert = H > W; maxw = W * (.86 if vert else .74); tam = int(V.get("tamanho_legenda", 58 if vert else 52) * U)
        if dentro: maxw = dentro
        if modo == "G": tam = int(150 * U); N = "Bricolage-700.ttf" if claro else N; tr = -.035
        if modo == "S": N, tr, tam = "InstrumentSerif-Italic.ttf", -.03, int(168 * U)
        if g.get("tam"): tam = g["tam"]; N = g.get("peso") or N; maxw = W
        fr = " ".join(g["ws"]); L = larg(fonte(N, tam), fr, tr)
        if L > maxw: tam = int(tam * maxw / L)
        ft = fonte(N, tam); esp = ft.getlength(" ") + tr * tam; ls = [larg(ft, w, tr) for w in g["ws"]]; tot = sum(ls) + (esp + tr * tam) * (len(ls) - 1); x = (W - tot) / 2; y = H * V.get("altura_legenda", .5) - tam * .62; xs = []
        if g.get("y") and not g.get("tam"): y = H * g["y"] - tam * .62
        if g.get("tam"): y = g["ytop"]
        for l in ls: xs.append(x); x += l + esp + tr * tam
        if modo == "X":  # palavras abertas dos dois lados da pessoa
            m = (len(ls) + 1) // 2; e = sum(ls[:m]) + esp * (m - 1); d = sum(ls[m:]) + esp * max(0, len(ls) - m - 1); xs = []; x = W * .25 - e / 2
            for j, l in enumerate(ls):
                if j == m: x = W * .75 - d / 2
                xs.append(x); x += l + esp
        for w, tw, x, l in zip(g["ws"], g["t"], xs, ls):
            k = (t - tw) * FPS
            if k < 0: continue
            if claro:  # tarja preta que vira texto preto (chamada final)
                if k < 6: cv2.rectangle(F, (int(x - 12), int(y + tam * .12)), (int(x + l + 12), int(y + tam * 1.18)), (8, 6, 6), -1)
                if k >= 4: cola(F, glifo(N, tam, w, tr), x, y, 1, 0, (245, 240, 245) if k < 6 else (12, 9, 9), 0)
            elif modo == "G":  # letra por letra, subindo, com brilho
                cx = x
                for j, c in enumerate(w):
                    p = suave((k - j * 1.3) / 7)
                    if k >= j * 1.3: cola(F, glifo(N, tam, c, tr), cx, y + tam * .30 * (1 - p), min(1, .35 + p), max(0, 1 - k / 14))
                    cx += ft.getlength(c) + tr * tam
            elif modo == "S": cola(F, glifo(N, tam, w, tr), x, y, .95 * suave((k + 1) / 7), .35 * max(0, 1 - k / 12))
            else:
                p = suave(k / 9); esc = g.get("escuro"); cola(F, glifo(N, tam, w, tr), x, y - 13 * U * (1 - p), min(1, (k + 1) / 2), 0 if esc else .8 * (1 - p) ** 1.2, *(((20, 16, 16), 0) if esc else ()))

# ---------- fontes de imagem ----------
def eh_foto(a): return a.lower().rsplit(".", 1)[-1] in ("png", "jpg", "jpeg", "webp")
class Fonte:
    """Vídeo ou foto cobrindo w×h, com foco e zoom lento. Lê só o pedaço usado."""
    def __init__(s, arq, de, n, w, h, foco=(.5, .5), vel=1., z=(1.03, 1.10)):
        arq = arq if os.path.isabs(arq) else f"{P}/{arq}"; s.w, s.h, s.n, s.foco, s.z = w, h, max(1, n), foco, z; s.im = s.p = None; s.k = -1
        if not os.path.exists(arq): sys.exit(f"mídia não existe: {arq}")
        if eh_foto(arq): s.im = cv2.imread(arq); s.iw, s.ih = s.im.shape[1], s.im.shape[0]; return
        r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation", "-of", "json", arq], capture_output=True, text=True).stdout)["streams"][0]
        iw, ih = r["width"], r["height"]; rot = abs(int((r.get("side_data_list") or [{}])[0].get("rotation", 0)))
        if rot in (90, 270): iw, ih = ih, iw
        e = max(w * z[1] / iw, h * z[1] / ih); e = min(1, e); s.iw, s.ih = max(2, round(iw * e / 2) * 2), max(2, round(ih * e / 2) * 2)
        s.p = subprocess.Popen(["ffmpeg", "-v", "fatal", "-ss", str(de), "-i", arq, "-an", "-vf", f"setpts=(PTS-STARTPTS)/{vel},fps={FPS},scale={s.iw}:{s.ih}:flags=lanczos", "-frames:v", str(n + 1), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); s.arq = arq
    def q(s, k):
        while s.p and s.k < k:
            b = s.p.stdout.read(s.iw * s.ih * 3)
            if len(b) < s.iw * s.ih * 3:
                if s.im is None: sys.exit(f"clipe curto demais ou sem imagem: {s.arq}")
                if s.k < s.n - 3 and not getattr(s, "av", 0): s.av = 1; print(f"AVISO: {s.arq} acabou antes da cena (faltam {s.n - s.k} quadros)")
                break
            s.im = np.frombuffer(b, np.uint8).reshape(s.ih, s.iw, 3); s.k += 1
        z = s.z[0] + (s.z[1] - s.z[0]) * suave(k / s.n) if s.n > 1 else s.z[0]; e = max(s.w / s.iw, s.h / s.ih) * z; vw, vh = s.w / e, s.h / e
        x = (s.iw - vw) * s.foco[0]; y = (s.ih - vh) * s.foco[1]
        return cv2.warpAffine(s.im, np.float32([[e, 0, -x * e], [0, e, -y * e]]), (s.w, s.h), flags=cv2.INTER_LINEAR if e > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    def fim(s):
        if s.p: s.p.stdout.close(); s.p.kill(); s.p.wait()

def cor(F, c):
    m = c.get("cor", "normal")
    if m != "crua":
        g = F.mean(2, keepdims=True)
        F = g + (F - g) * (0 if m == "pb" else 1.14)
        F = 255 * np.clip((F / 255 - .5) * 1.16 + .485, 0, 1)
        if m == "termico": F = cv2.applyColorMap(cv2.GaussianBlur(F, (0, 0), 1.2).mean(2).astype(np.uint8), cv2.COLORMAP_HOT).astype(np.float32)
        if m == "azul": F = F * np.array([1.25, .95, .6], np.float32)
        if m == "verde": F = F * np.array([.82, 1.06, .86], np.float32)
        if m == "negativo": F = 255 - F
    return np.clip(F * c.get("luz", 1.), 0, 255)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); R = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.414
BORDA = np.clip((R - .42) / .42, 0, 1)[..., None] ** 1.3; VIN = (1 - .20 * np.clip(R - .45, 0, 1) ** 1.5 * 1.8)[..., None]
SOMB = (1 - V.get("fundo_texto", 0) * np.exp(-((yy / H - V.get("altura_legenda", .5)) / .105) ** 2))[..., None].astype(np.float32)
_l = lambda n, d: np.clip(np.cos(2 * np.pi * (np.arange(n) + d) / 4.6), 0, 1) ** 1.6
TX = float(V.get("textura", 1))  # força da tela de LED: 1 = referência; 0 = imagem limpa (depoimento, oração, emoção)
LED = np.stack([1 - (1 - _l(H, d)[:, None]) * (1 - _l(W, d)[None, :]) for d in (-.25, 0, .25)], 2).astype(np.float32)
def tela(F, f, borra=1., vin=1):
    """tudo que faz parecer filmado de uma tela: borda desfocada, cor separada, trama de LED."""
    borra = max(.02, borra * (TX if borra <= 1 else 1))
    F = np.clip(F, 0, 255); p = cv2.resize(F, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    B = cv2.resize(cv2.GaussianBlur(p, (0, 0), 1.9 * borra), (W, H)); m = np.clip(BORDA * min(1.6, borra), 0, 1); F = F * (1 - m) + B * m
    halo = cv2.resize(cv2.GaussianBlur(np.clip(p - 175, 0, 80), (0, 0), 7), (W, H)); F = F + halo * (.35 if TX else .15)
    for c, s in ((0, -1), (2, 1)):  # azul para um lado, vermelho para o outro, mais forte na borda
        
        if not TX: break
        e = 1 + s * .0016 * TX; F[..., c] = cv2.warpAffine(F[..., c], np.float32([[e, 0, W / 2 * (1 - e) + s * .9 * TX], [0, e, H / 2 * (1 - e)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    F = np.clip(F, 0, 255) * (VIN if vin else 1) * (CLARO / 243); L = F.mean(2, keepdims=True) / 255
    F = F * (1 + TX * (.07 - (.46 - .27 * L) * LED)); n = np.random.default_rng(f).normal(0, 2.2, (H // 2, W // 2)).astype(np.float32)
    return np.clip(F + cv2.resize(n, (W, H))[..., None], 0, 255).astype(np.uint8)

# ---------- cenas ----------
COL = [0, .318, .693, 1]; LIN = [0, .308, .684, 1]
def cena(c, so=None):
    n = c["f1"] - c["f0"]; tipo = c.get("tipo", "cheia"); foco = c.get("foco", [.5, .5]); z = c.get("zoom") or ([1.03, 1.10] if c["i"] % 2 else [1.10, 1.03]); fs = {}
    abre = lambda a, de=0, w=W, h=H, fo=foco, zz=z, vel=1.: Fonte(a, de, n, w, h, fo, vel, zz)
    if tipo == "cheia": fs["a"] = abre(c["midia"], c.get("de", 0), vel=c.get("vel", 1.))
    if tipo == "faixas":  # 2 ou 3 takes deitados empilhados, um de cada vez (`passo` segundos entre eles)
        it = c["itens"]; nf = len(it); fh = [round(H * j / nf) for j in range(nf + 1)]
        for j, m in enumerate(it): fs[j] = abre(m["midia"], m.get("de", 0), W, fh[j + 1] - fh[j], m.get("foco", [.5, .5]), m.get("zoom", (1.02, 1.08)))
    mix = round(c.get("mix", .4) * FPS) if c.get("entrada") == "fusao" and c["i"] and CEN[c["i"] - 1].get("tipo", "cheia") == "cheia" else 0
    if mix:  # fusão natural: a cena anterior continua andando por baixo
        an = CEN[c["i"] - 1]; na = an["f1"] - an["f0"]; zf = (an.get("zoom") or ([1.03, 1.10] if an["i"] % 2 else [1.10, 1.03]))[1]
        fs["ant"] = Fonte(an["midia"], an.get("de", 0) + na / FPS * an.get("vel", 1.), mix, W, H, an.get("foco", [.5, .5]), an.get("vel", 1.), (zf, zf))
    if tipo == "mosaico":
        fs["a"] = abre(c["midia"], c.get("de", 0)); cs = [(l, k) for l in range(3) for k in range(3) if (l, k) != (1, 1)]
        for (l, k), m in zip(cs, c["itens"]):
            m = m if isinstance(m, dict) else {"midia": m}
            fs[l, k] = abre(m["midia"], m.get("de", 0), round(W * (COL[k + 1] - COL[k])), round(H * (LIN[l + 1] - LIN[l])), m.get("foco", [.5, .5]), (1.05, 1.2))
        ordem = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]; troca = {q: 4 + round(j * 1.7) for j, q in enumerate(ordem)}
        vira = {}
        if c.get("vira"): v0 = round(tempo(c["vira"]["em"]) * FPS) - c["f0"]; fs["v"] = abre(c["vira"]["midia"], c["vira"].get("de", 0), fo=c["vira"].get("foco", [.5, .5])); vira = {q: v0 + (j * 1 if q != (1, 1) else 10) for j, q in enumerate(ordem)}
    if tipo == "pagina":
        pg = cv2.imread(f"{P}/{c['midia']}").astype(np.float32); LR = json.load(open(f"{P}/{c['midia'].rsplit('.', 1)[0]}.json"))["linhas"]; ph, pw = pg.shape[:2]; tl = sum(l[2] for l in LR)
        cx = np.mean([l[0] + l[2] / 2 for l in LR]); cy = np.mean([l[1] + l[3] / 2 for l in LR]); lw = max(l[2] for l in LR); e0 = W / pw * .86; e1 = min(max(W * .84 / lw, e0 * 1.12), 1.9)
    for k in range(n):
        f = c["f0"] + k
        if so is not None and f not in so: continue
        borra = 1.; claro = tipo == "claro"
        if tipo == "cheia": F = cor(fs["a"].q(k), c)
        elif tipo == "faixas":
            F = np.zeros((H, W, 3), np.float32)
            for j in range(nf):
                kj = k - round(j * c.get("passo", .35) * FPS)
                if kj < 0: continue
                T = cor(fs[j].q(k), {**c, **it[j]}); p = suave((kj + 1) / 9); dx = round((1 - p) * W * .12) * (-1 if j % 2 else 1); F[fh[j]:fh[j + 1]] = np.roll(T, dx, 1) * p
            for v in fh[1:-1]: F[v - 3:v + 3] = 0
        elif tipo == "claro": F = np.full((H, W, 3), CLARO, np.float32) * 1.02
        elif tipo == "preto": F = np.zeros((H, W, 3), np.float32)
        elif tipo == "mosaico":
            base = cor(fs["a"].q(k), c); F = np.zeros((H, W, 3), np.float32); vq = cor(fs["v"].q(max(0, k - v0)), c["vira"]) if vira and k >= v0 else None
            for l in range(3):
                for j in range(3):
                    q = (l, j); x0, x1, y0, y1 = round(W * COL[j]), round(W * COL[j + 1]), round(H * LIN[l]), round(H * LIN[l + 1]); s = np.s_[y0:y1, x0:x1]
                    if vq is not None and k >= vira[q]: T = vq[s]; d = k - vira[q]
                    elif k >= troca[q]: T = np.zeros((y1 - y0, x1 - x0, 3), np.float32) if q == (1, 1) else cor(fs[q].q(k)[:y1 - y0, :x1 - x0], {}); d = k - troca[q]
                    else: T = base[s]; d = 99
                    b = max(0, 1 - d / 8) ** 1.3; F[s] = T * (1 - b) + CLARO * b
            for v in COL[1:3]: F[:, round(W * v) - 1:round(W * v) + 2] *= .12
            for v in LIN[1:3]: F[round(H * v) - 1:round(H * v) + 2] *= .12
            e = 1.045 - .045 * suave(k / n); F = cv2.warpAffine(F, np.float32([[e, 0, W / 2 * (1 - e)], [0, e, H / 2 * (1 - e)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); borra = 1 + 3.5 * max(0, 1 - k / 5) if c["i"] == 0 else 1
        elif tipo == "pagina":
            corte = round(n * .30); e = e0 * (1.12 - .12 * suave(k / max(1, corte))) if k < corte else e1 * (1.0 + .05 * (1 - suave((k - corte) / 24)))
            falta = tl * np.clip((k - 2) / max(1, n * .80), 0, 1); pint = pg.copy()
            for x, y, w, h in LR:
                q = min(w, falta); falta -= q
                if q > 0: a = np.s_[int(max(0, y)):int(y + h), int(max(0, x)):int(max(0, x) + q)]; T = pint[a]; pint[a] = T * MARCA + (12 if T.mean() < 90 else 0) + (MARCA * 90 if T.mean() < 90 else 0)
            ox = np.clip(cx, W / 2 / e, max(W / 2 / e, pw - W / 2 / e)) if pw * e > W else pw / 2
            F = cv2.warpAffine(pint if e >= .7 else cv2.GaussianBlur(pint, (0, 0), .45 / e), np.float32([[e, 0, W / 2 - ox * e], [0, e, H * (.34 if c.get("legenda") else .5) - cy * e]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.median(pg[int(LR[0][1]):int(LR[0][1] + LR[0][3]), :6], (0, 1)).tolist())
            borra = 1.5 + 4 * max(0, 1 - abs(k - corte) / 4); 
            if c.get("legenda"): F = F * (1 - .86 * np.clip((yy / H - .46) / .14, 0, 1))[..., None]  # "legenda": 1 = página em cima e fala legendada embaixo
            if borra > 2: F = cv2.GaussianBlur(F, (0, 0), (borra - 1.5) * .9)
        if c.get("grade"):
            for v in range(1, 18): cv2.line(F, (round(W * v / 18), 0), (round(W * v / 18), H), (18, 22, 26), 2, cv2.LINE_AA)
            for v in range(1, round(18 * H / W) + 1): cv2.line(F, (0, round(W * v / 18)), (W, round(W * v / 18)), (18, 22, 26), 2, cv2.LINE_AA)
        for j, (x, y) in enumerate(c.get("pontos", [])):
            p = suave((k - 2 - j * 3) / 5)
            if p > 0: cv2.circle(F, (round(x * W), round(y * H)), round(38 * U * p), VERDE, -1, cv2.LINE_AA)
        ent = c.get("entrada", "suave")
        if k < mix:
            p = (k + 1) / (mix + 1); p = p * p * (3 - 2 * p); G = cor(fs["ant"].q(k), an); F = F * p + G * (1 - p)
            if c.get("brilho"): F = F + np.array([40, 95, 150], np.float32) * c["brilho"] * 4 * p * (1 - p) * np.clip(1.2 - R, 0, 1)[..., None]  # luz quente passando na troca
        if ent == "clarao": F = F * (1 + 1.9 * max(0, 1 - k / 7) ** 1.6) + 55 * max(0, 1 - k / 5)
        elif ent == "suave" and tipo != "claro": F = F * (1 + .45 * max(0, 1 - k / 6))
        elif ent == "inverte" and k < 2: F[H // 2:] = 255 - F[H // 2:]; F[:H // 2] *= 1.7
        if c["saida"] == "inverte" and k >= n - 2: F[H // 2:] = 255 - F[H // 2:]
        if V.get("fundo_texto") and tipo in ("cheia", "faixas"): F = F * SOMB  # sombra larga e suave na altura da legenda: letra branca lê em roupa clara
        F = np.ascontiguousarray(np.clip(F, 0, 255), dtype=np.float32); legenda(F, f, claro, W * .335 if tipo == "mosaico" and not (vira and k >= vira[1, 1]) else None); yield f, tela(F, f, borra, 0 if tipo in ("claro", "pagina") else 1)
    for s in fs.values(): s.fim()

def enc(arq): return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", arq], stdin=subprocess.PIPE)
def faz(i):
    p = enc(f"{P}/partes/{i:03d}.mp4"); n = 0
    for f, q in cena(CEN[i]): p.stdin.write(q.tobytes()); n += 1
    p.stdin.close(); p.wait(); return i, n
def faz_q(a):
    i, so = a
    for f, q in cena(CEN[i], so): cv2.imwrite(f"{P}/quadros/{f / FPS:06.2f}.png", q)

if __name__ == "__main__":
    if A.quadros:
        os.makedirs(f"{P}/quadros", exist_ok=True); fs = {min(NF - 1, round(float(x) * FPS)) for x in A.quadros.split(",")}
        with Pool(A.jobs) as p: p.map(faz_q, [(c["i"], s) for c in CEN if (s := {f for f in fs if c["f0"] <= f < c["f1"]})], chunksize=1)
        sys.exit()
    os.makedirs(f"{P}/partes", exist_ok=True)
    ALVO = [int(x) for x in A.cenas.split(",")] if A.cenas else list(range(len(CEN)))
    if A.cenas:
        for c in CEN:  # as outras partes precisam existir com o tamanho certo
            if c["i"] in ALVO: continue
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f"{P}/partes/{c['i']:03d}.mp4"], capture_output=True, text=True).stdout.strip()
            if r != str(c["f1"] - c["f0"]): sys.exit(f"cena {c['i']} mudou de tamanho: renderize tudo")
    with Pool(A.jobs) as p: tot = sum(c["f1"] - c["f0"] for c in CEN if c["i"] not in ALVO) + sum(n for _, n in p.imap_unordered(faz, sorted(ALVO, key=lambda i: CEN[i]["f0"] - CEN[i]["f1"]), chunksize=1))
    open(f"{P}/partes/l.txt", "w").write("".join(f"file '{i:03d}.mp4'\n" for i in range(len(CEN))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{P}/partes/l.txt", "-c", "copy", f"{P}/imagem.mp4"], check=True)
    S = []
    for c in CEN:
        t = c["f0"] / FPS; e = c.get("entrada", "suave"); tp = c.get("tipo", "cheia")
        if tp == "mosaico": S += [{"t": t, "nome": "baque", "vol": 1}] + [{"t": t + (4 + j * 1.7) / FPS, "nome": "tique", "vol": .7} for j in range(9)]
        if tp == "mosaico" and c.get("vira"): S.append({"t": max(0, tempo(c["vira"]["em"]) - .1), "nome": "whoosh_ui", "vol": 1})
        if e == "clarao": S.append({"t": max(0, t - .12), "nome": "whoosh_ui", "vol": .9})
        if e == "inverte": S.append({"t": t, "nome": "tecla", "vol": 1.4})
        if tp == "pagina": S += [{"t": t, "nome": "swoosh_quick", "vol": .9}, {"t": t + (c["f1"] - c["f0"]) * .3 / FPS, "nome": "click", "vol": .8}]
        S += [{"t": t + (2 + j * 3) / FPS, "nome": "pop", "vol": .6} for j in range(len(c.get("pontos", [])))]
    S += [{"t": g["t"][0], "nome": "baque", "vol": .9} for g in LEG if g["modo"] == "G"]
    for c in CEN:
        if c.get("tipo") == "claro": S += [{"t": t, "nome": "click", "vol": .6} for g in LEG for t in g["t"] if c["f0"] / FPS <= t < c["f1"] / FPS]
    json.dump({"duracao": NF / FPS, "sons": sorted(S + V.get("sons", []), key=lambda s: s["t"])}, open(f"{P}/eventos.json", "w"), indent=1)
    d = [(c["f1"] - c["f0"]) / FPS for c in CEN]; print(f"imagem.mp4: {tot}/{NF} quadros, {len(CEN)} cenas, média {np.mean(d):.2f}s, maior {max(d):.2f}s" + ("" if tot == NF else "  ERRO: faltam quadros"))
