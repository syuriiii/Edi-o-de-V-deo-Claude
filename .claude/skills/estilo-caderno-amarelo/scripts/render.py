#!/usr/bin/env python3
"""Motor do estilo caderno amarelo (Reel do círculo de Torrance, @mari.chinarelli).
uso: render.py <projeto> [--quadros 0.5,2,3.1] [--trecho 10,14] [--jobs 4]
Lê video.json + palavras.json (+ alpha.mp4 do recorte.py). Grava imagem.mp4 e eventos.json (para o mixar.py).
Medidas no JSON sempre na régua da referência: tela de 720 x 1280."""
import argparse, json, os, re, subprocess, sys, difflib
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import desenhos
cv2.setNumThreads(1)
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--quadros"); ap.add_argument("--trecho"); ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 2)); ap.add_argument("--so-plano", action="store_true")
A = ap.parse_args(); P = os.path.abspath(os.path.expanduser(A.projeto)); FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fontes")
V = json.load(open(f"{P}/video.json")); PJ = json.load(open(f"{P}/palavras.json")); PAL = PJ["palavras"]; FPS = 30; W, H, S = 1080, 1920, 1.5
hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)
CO = {"papel": "#FEBB18", "tinta": "#272527", "branco": "#FFFFFF", **V.get("cores", {})}; CO = {k: hexa(v) for k, v in CO.items()}; CO["amarelo"] = CO["papel"]
FGR, FPQ, FTM = "TeXGyreHerosCn-700.otf", "Poppins-700.ttf", "Gluten-900.ttf"
DUR = PJ["duracao"] + V.get("respiro", 0); NF = round(DUR * FPS)
norm = lambda s: re.sub(r"\W", "", s.lower())

# ---------- roteiro ----------
def ler(t):
    """'e pedisse pra você *desenhar* // *qualquer* coisa' -> linhas [(tipo, [(mostrado, falado)])]. [300K=300 mil] mostra 300K e consome '300 mil'."""
    L = [[]]; T = re.findall(r"//|\*[^*]+\*|\[[^\]]+\]|\S+", t)
    def par(x):
        m = re.fullmatch(r"\[([^=\]]*)=([^\]]*)\]", x); return (m[1], m[2].split()) if m else (x, [x])
    for k in T:
        if k == "//": L.append([]); continue
        g = k[0] == "*"; ps = [par(x) for x in (re.findall(r"\[[^\]]+\]|\S+", k[1:-1]) if g else [k])]
        if g or not L[-1] or L[-1][-1][0]: L[-1].append((g, []))
        L[-1][-1][1].extend(ps)
    return [x for x in L if x]
def montar():
    k = 0; B = []; fundo = "fala"
    for i, b in enumerate(V["blocos"]):
        b = dict(b); b["i"] = i; b["fundo"] = fundo = b.get("fundo", fundo); b["g"] = ler(b.get("t", "")); b["p0"] = k; ev = []
        for g in b["g"]:
            for ln in g:
                for j, (m, f) in enumerate(ln[1]):
                    for n, w in enumerate(f):
                        if k + n >= len(PAL): sys.exit(f"bloco {i}: sobrou texto, a fala acabou em '{w}'")
                        a, c = norm(w), norm(PAL[k + n]["p"])
                        if difflib.SequenceMatcher(None, a, c).ratio() < .6: sys.exit(f"bloco {i} ('{b['t']}') diverge da fala na palavra {k+n}: '{w}' x '{PAL[k+n]['p']}'. Se o Whisper errou, corrija o palavras.json.")
                    ln[1][j] = (m, max(0, round(PAL[k]["ini"] * FPS) - 1)); k += len(f)
        b["tem_grande"] = any(ln[0] for g in b["g"] for ln in g); b["legenda"] = b["fundo"] == "fala" and not b["tem_grande"] and not b.get("junta")
        B.append(b)
    if k != len(PAL): sys.exit(f"faltam palavras a partir de '{PAL[k]['p']}' ({k})")
    for b in B:
        if "em" in b: m = re.fullmatch(r"#(\d+)([+-][\d.]+)?", str(b["em"])); b["f0"] = round((PAL[int(m[1])]["ini"] + float(m[2] or 0) if m else float(b["em"])) * FPS)
        elif b["g"]: b["f0"] = b["g"][0][0][1][0][1]
        else: sys.exit(f"bloco {b['i']} sem fala precisa de 'em'")
    B[0]["f0"] = 0
    if B[0]["g"]: m, _ = B[0]["g"][0][0][1][0]; B[0]["g"][0][0][1][0] = (m, 0)  # nada de tela vazia no 1º quadro
    for a, c in zip(B, B[1:] + [None]):
        a["f1"] = c["f0"] if c else NF
        if a["f1"] <= a["f0"]: sys.exit(f"bloco {a['i']} ficou com 0 quadro")
    return B
BL = montar()

# ---------- letras ----------
_f = {}
def fonte(n, t):
    if (n, t) not in _f: _f[n, t] = ImageFont.truetype(f"{FT}/{n}", t)
    return _f[n, t]
def linha(nome, tam, s, tr):
    """máscara justa da frase inteira numa fonte (com o topo e a base das MAIÚSCULAS sem acento)"""
    f = fonte(nome, tam); m = tam; im = np.zeros((int(tam * 2.2), int(sum(f.getlength(c) for c in s) + 2 * m)), np.uint8); x = float(m); fim = []
    for i, c in enumerate(s):
        q = Image.new("L", im.shape[::-1]); ImageDraw.Draw(q).text((x, tam * .6), c, font=f, fill=255); im = np.maximum(im, np.asarray(q)); av = f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2]) if i + 1 < len(s) else f.getlength(c); x += av + tr * tam; fim.append(x - tr * tam)
    return im, f, fim
_g = {}; _r = np.random.default_rng(7); _n = [cv2.GaussianBlur(_r.normal(0, 1, (1100, 1100)).astype(np.float32), (0, 0), s) for s in (2.0, 5.0)]; _n = [n / n.std() for n in _n]
def grande(txt, larg, alt, nome=None):
    """palavra grande: Helvetica condensada, engordada, esticada para larg x alt (altura da maiúscula) e com a borda gasta.
    Devolve (alfa, x da margem, y do topo da maiúscula dentro da máscara, x final de cada palavra)."""
    k = (txt, round(larg), round(alt), nome)
    if k in _g: return _g[k]
    tema = nome == "tema"; fn = FTM if tema else nome or FGR; t = 260; s = txt if tema else txt.upper(); im, f, fim = linha(fn, t, s, -.10 if tema else -.03)
    if not tema: im = cv2.dilate(im, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    c = Image.new("L", (900, 700)); ImageDraw.Draw(c).text((200, t * .6), "H", font=f, fill=255); ys = np.where(np.asarray(c).max(1) > 99)[0]; e = 0 if tema else 4; y0, y1 = ys[0] - e, ys[-1] + e
    xs = np.where(im.max(0) > 99)[0]; yy = np.where(im.max(1) > 99)[0]; ex, ey = larg / (xs[-1] - xs[0]), alt / (y1 - y0); mg = 14
    ac = y0 - yy[0]
    if ac > 12 and not tema: c = im[yy[0]:y0]; q = max(8, round(ac * .5)); c = cv2.resize(c, (c.shape[1], q), interpolation=cv2.INTER_AREA); im = np.vstack([np.zeros((yy[0] + ac - q, im.shape[1]), np.uint8), (c > 90).astype(np.uint8) * 255, im[y0:]]); yy = np.where(im.max(1) > 99)[0]  # acento achatado, como TÉDIO e VOCÊ na referência
    im = im[yy[0]:yy[-1] + 1, xs[0]:xs[-1] + 1]; h, w = max(2, round(im.shape[0] * ey)), max(2, round(im.shape[1] * ex))
    a = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if ex < 1 and ey < 1 else cv2.INTER_CUBIC); a = np.pad(a, mg).astype(np.float32) / 255
    if not tema:  # borda gasta: ruído fino sempre + mordidas espalhadas; cresce com o tamanho da letra
        fz = np.clip(alt / S / 190, .75, 1.9); n1, n2 = (np.tile(n, (2, 2))[:a.shape[0], :a.shape[1]] for n in _n); a = cv2.GaussianBlur(a, (0, 0), 2.6 * fz)
        a = np.clip((a - .47 - .055 * n1 * fz ** .3 - .26 * np.clip(n2 - 1.35, 0, 2)) * 6 * fz ** .5 + .5, 0, 1)
    else: a = np.clip((cv2.GaussianBlur(a, (0, 0), 3) - .42) * 6, 0, 1)
    _g[k] = (a, mg, mg + (y0 - yy[0]) * ey, [mg + (x - xs[0]) * ex for x in fim]); return _g[k]
def cola(F, a, x, y, cor):
    x, y = int(round(x)), int(round(y)); h, w = a.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    q = a[y0 - y:y1 - y, x0 - x:x1 - x, None]; R = F[y0:y1, x0:x1]; F[y0:y1, x0:x1] = R * (1 - q) + cor * q
def pequeno(F, ws, f, cx, base, cor, tam, alinha="c"):
    """linha pequena: a frase já está no lugar final; as palavras só vão aparecendo (corte seco)."""
    ft = fonte(FPQ, round(tam * S)); esp = ft.getlength(" ") * .92; ls = [ft.getlength(m) for m, _ in ws]; tot = sum(ls) + esp * (len(ls) - 1); x = cx - tot / 2
    for (m, fq), l in zip(ws, ls):
        if f >= fq and m:
            q = Image.new("L", (int(l) + 20, int(tam * S * 1.7))); ImageDraw.Draw(q).text((10, tam * S * 1.2), m, font=ft, fill=255, anchor="ls"); cola(F, np.asarray(q, np.float32) / 255, x - 10, base - tam * S * 1.2, cor)
        x += l + esp
def tam_pq(ws, larg): 
    l = max(1, fonte(FPQ, 72).getlength(" ".join(m for m, _ in ws))) / S; return min(48, 48 * larg / l)
MOLA = [0, .02, .08, .20, .50, .80, .94, .985, 1]  # curva medida quadro a quadro em "DESENHARIA?"
def estica(b, f, f0):
    e = b.get("alt", 150); 
    if not isinstance(e, list): return e
    k = f - f0 - b.get("espera", 0); return e[0] + (e[1] - e[0]) * MOLA[int(np.clip(k, 0, 8))]
def larg_auto(txt): return float(np.clip(110 + 46 * len(txt), 200, 500))
def texto(F, b, f):
    pap = b["fundo"] == "papel"; cp = CO[b.get("cor_pequena") or ("tinta" if pap else "branco" if b["fundo"] == "fala" else "amarelo")]; cg = CO[b.get("cor") or ("tinta" if pap else "amarelo")]
    cx = b.get("x", 360) * S; cy = b.get("y", 615 if pap else 615) * S; ez = b.get("_z", 1)
    if b["legenda"]:  # fala corrida: uma palavra por vez
        ws = [w for g in b["g"] for ln in g for w in ln[1] if w[1] <= f and w[0]]
        if ws: m, q = ws[-1]; pequeno(F, [(m, q)], f, cx, b.get("y", 650) * S, cp, 48)
        return
    Ls = []  # mede o bloco inteiro antes: a posição final é fixa desde a 1ª palavra
    for gi, g in enumerate(b["g"]):
        if gi: Ls.append(("vao", b.get("vao", 490) * S))
        gws = [ln for ln in g if ln[0]]
        for ln in g:
            tx = " ".join(m for m, _ in ln[1] if m)
            if not tx: continue  # palavra falada que não aparece: [=palavra]
            if ln[0]: lg = b.get("larg") or larg_auto(tx); Ls.append(("G", ln[1], tx, lg * S, estica(b, f, ln[1][0][1] if f >= ln[1][0][1] else 10**9) * S))
            else: mx = max([b.get("larg") or larg_auto(" ".join(m for m, _ in x[1])) for x in gws] + ([0] if gws else [560])); Ls.append(("p", ln[1], tam_pq(ln[1], max(mx, 340) if gws else 560)))
    ALT = lambda L: L[1] if L[0] == "vao" else L[4] + (12 + (9 if re.search("[ÁÀÂÃÉÊÍÓÔÕÚ]", L[2].upper()) and Ls[0] is not L else 0)) * S if L[0] == "G" else L[2] * (.94 + (.36 if i_q(L) else 0)) * S
    def i_q(L): k = next(i for i, x in enumerate(Ls) if x is L); return k and Ls[k - 1][0] == "G" and re.search("[QÇ,]", Ls[k - 1][2].upper())  # desce para não bater na perna do Q
    tot = sum(map(ALT, Ls)); y = cy - tot / 2
    if b.get("recorte"): y = b.get("topo_texto", 455) * S - (tot - sum(ALT(L) for L in Ls if L[0] == "p") - 150 * S) * .35
    for L in Ls:
        if L[0] == "p": pequeno(F, L[1], f, cx, y + ALT(L) - L[2] * .20 * S, cp, L[2])
        if L[0] == "G" and f >= L[1][0][1]:
            a, mx, my, fim = grande(L[2], L[3], L[4], b.get("fonte")); n = sum(1 for _, q in L[1] if f >= q)
            if n < len(L[1]): c = len(" ".join(m for m, _ in L[1][:n])); a = a[:, :int(fim[c - 1] + 6)]
            cola(F, a, cx - L[3] / 2 - mx, y + ALT(L) - 4 * S - L[4] - my, cg)
        y += ALT(L)

# ---------- fundos ----------
def papel():
    F = np.empty((H, W, 3), np.float32); F[:] = CO["papel"]; g = np.zeros((H, W), np.float32)
    p = lambda n, o: np.exp(-(((np.arange(n) - o * S + 21) % 42 - 21) / 1.45) ** 2)
    g = np.maximum(p(W, 9)[None, :], p(H, 21)[:, None]); return F * (1 - g[..., None] * np.array([.0, .10, .055], np.float32)) - g[..., None] * np.array([4, 0, 0], np.float32)
PAPEL = papel()
class Clipe:
    def __init__(s, arq, de, n, w=W, h=H, foco=(.5, .5), cinza=False):
        arq = arq if os.path.isabs(arq) else f"{P}/{arq}"; s.im = s.p = None; s.arq = arq; s.w, s.h, s.c = w, h, 1 if cinza else 3
        if not os.path.exists(arq): sys.exit(f"não achei {arq}")
        if arq.lower().rsplit(".", 1)[-1] in ("png", "jpg", "jpeg", "webp"):
            m = cv2.imread(arq); e = max(w / m.shape[1], h / m.shape[0]); m = cv2.resize(m, (round(m.shape[1] * e + .49), round(m.shape[0] * e + .49)), interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); y, x = int((m.shape[0] - h) * foco[1]), int((m.shape[1] - w) * foco[0]); s.im = m[y:y + h, x:x + w]; return
        m = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space", "-of", "csv=p=0", arq], capture_output=True, text=True).stdout.strip(); m = ":in_color_matrix=bt709" if not m or "unk" in m else ""  # clipe sem etiqueta de cor: trata como HD
        vf = f"fps={FPS},scale={w}:{h}{m}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)*{foco[0]}:(ih-oh)*{foco[1]}"
        s.p = subprocess.Popen(["ffmpeg", "-v", "fatal", "-ss", f"{max(0, de):.4f}", "-i", arq, "-an", "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "gray" if cinza else "bgr24", "-"], stdout=subprocess.PIPE)
    def prox(s):
        if s.p:
            t = s.w * s.h * s.c; d = s.p.stdout.read(t)
            if len(d) == t: s.im = np.frombuffer(d, np.uint8).reshape((s.h, s.w) if s.c == 1 else (s.h, s.w, 3))
            elif s.im is None: sys.exit(f"clipe curto demais: {s.arq}")
        return s.im
    def fim(s):
        if s.p: s.p.stdout.close(); s.p.kill(); s.p.wait()
def cinema(F):
    """clima da referência: quente, preto levantado, brilho suave (só com "cor_fala": "cinema")"""
    F = 255 * (.03 + .95 * (F / 255) ** 1.08) * np.array([.86, .95, 1.05], np.float32); b = cv2.resize(cv2.GaussianBlur(cv2.resize(F, (W // 6, H // 6)), (0, 0), 6), (W, H)); return np.clip(F + np.clip(b - 120, 0, 135) * .16, 0, 255)
def zoom(b, f):
    z = b.get("zoom", 1); 
    if not isinstance(z, list): return z
    g = next((ln[1][0][1] for x in b["g"] for ln in x if ln[0]), b["f0"]); return z[0] + (z[1] - z[0]) * MOLA[int(np.clip(f - g - 2, 0, 8))]
def camera(F, z, foco, ch=3):
    if z == 1: return F
    fx, fy = foco[0] * W, foco[1] * H; return cv2.warpAffine(F, np.float32([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
RAMPA = np.clip((np.linspace(1, 0, round(H * .36)) - .0) / .55, 0, 1)[:, None, None] ** 1.2
_t = {}
def desenho(F, nome, cx, cy, raio, esp, cor): m = desenhos.mascara(nome, raio * S, esp * S); cola(F, m, cx * S - m.shape[1] / 2, cy * S - m.shape[0] / 2, cor)
def recorte(b):
    """meio rosto de papel: corta a pessoa na altura da testa, com borda branca rasgada. Aceita PNG com fundo transparente."""
    if "rec" not in _t.setdefault(b["i"], {}):
        r = b["recorte"]; m = cv2.imread(f"{P}/{r['img']}", cv2.IMREAD_UNCHANGED)
        if m.shape[2] != 4: sys.exit("recorte: precisa ser PNG com fundo transparente (use recorte.py --foto)")
        a = m[..., 3].astype(np.float32) / 255; ys, xs = np.where(a > .5); y0 = int(ys.min() + (ys.max() - ys.min()) * r.get("corte", .25)); y1 = int(ys.min() + (ys.max() - ys.min()) * r.get("ate", 1.0)); xs = np.where(a[y0:y0 + int((y1 - y0) * (.4 if r.get("oval", 1) else 1))].max(0) > .5)[0]
        m = m[y0:y1, xs.min():xs.max() + 1].astype(np.float32); e = r.get("larg", 480) * S / m.shape[1]; m = cv2.resize(m, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); g = 40; m = np.pad(m, ((0, g), (g, g), (0, 0)))
        a = np.clip(m[..., 3] / 255, 0, 1); h, w = a.shape; n = np.tile(_n[1], (3, 3))[:h, :w] * .5 + np.tile(_n[0], (3, 3))[:h, :w] * .35
        d = cv2.distanceTransform((a < .5).astype(np.uint8), cv2.DIST_L2, 5); pap = np.clip(13 + 7 * n - d, 0, 1) * (np.arange(h)[:, None] >= 2)
        if r.get("oval", 1): yy_, xx_ = np.mgrid[0:h, 0:w]; o = np.hypot((xx_ - w / 2) / (w / 2 - g), np.clip(yy_ - (h - g) * .38, 0, None) / ((h - g) * .62)) + n * .03; a = np.where(o < 1, a, 0)  # só o rosto: tira ombro e pescoço
        d = cv2.distanceTransform((a < .5).astype(np.uint8), cv2.DIST_L2, 5); pap = np.clip(13 + 7 * n - d, 0, 1) * (np.arange(h)[:, None] >= 2)
        rgb = m[..., :3]; 
        if r.get("contraste", 1): rgb = np.clip((rgb - 128) * 1.15 + 130, 0, 255)
        _t[b["i"]]["rec"] = (rgb * a[..., None] + 250 * (1 - a[..., None]), np.maximum(a, pap))
    return _t[b["i"]]["rec"]
def cola_recorte(F, b, f):
    c, a = recorte(b); r = b["recorte"]; k = f - b["_rec0"]; z = [2.3, 1.45, 1.14, 1.03, 1][min(4, k)]; bl = [16, 9, 4, 0, 0][min(4, k)]
    if z != 1: c = cv2.resize(c, None, fx=z, fy=z); a = cv2.resize(a, None, fx=z, fy=z)
    if bl: c = cv2.blur(c, (bl, bl * 2 + 1)); a = cv2.blur(a, (bl, bl * 2 + 1))
    x = round(360 * S - a.shape[1] / 2); y = round(r.get("y", 590) * S - (z - 1) * 130 * S); h, w = a.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h); s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]
    q = a[s][..., None]; F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - q) + c[s] * q
def preparar():
    EV = []; ev = lambda f, tipo, d="": EV.append({"t": round(f / FPS, 3), "tipo": tipo, "desc": d}); ant = None
    for b in BL:
        gs = [ln[1][0][1] for g in b["g"] for ln in g if ln[0]]; b["_g0"] = gs[0] if gs else None
        if ant and (ant != b["fundo"] or b.get("midia")): ev(b["f0"], "troca", b["fundo"])
        ant = b["fundo"]
        for q in gs: ev(q, "atras" if b.get("atras") else "estica" if isinstance(b.get("alt"), list) else "grande", b.get("t", ""))
        if b.get("recorte"): b["_rec0"] = max(b["f0"], (b["_g0"] or b["f0"] + 5) - 4); ev(b["_rec0"], "recorte")
        if b.get("desenhos"):
            n0 = (b["_g0"] or b["f0"]) + b.get("desenhos_espera", 6); passo = b.get("desenhos_passo", 4); lim = b["f1"] - n0
            if lim < len(b["desenhos"]) * passo: b["desenhos"] = b["desenhos"][:max(0, lim // passo)]; print(f"AVISO bloco {b['i']}: só cabem {len(b['desenhos'])} desenhos")
            b["_des"] = [(n0 + j * passo, d) for j, d in enumerate(b["desenhos"])]; [ev(q, "desenho", d) for q, d in b["_des"]]; b["_desf"] = n0 + len(b["desenhos"]) * passo
        if b.get("icone"):
            ic = b["icone"] = b["icone"] if isinstance(b["icone"], dict) else {"nome": b["icone"]}; j = ic.get("palavra"); ic["_f"] = b["f0"] if j is None else max(b["f0"], round(PAL[b["p0"] + j]["ini"] * FPS) - 1); ev(ic["_f"], "icone", ic["nome"])
        if b.get("topo"): ev(b["f0"], "topo")
        if isinstance(b.get("zoom"), list): ev((b["_g0"] or b["f0"]) + 2, "zoom")
    vi = V.get("virada"); 
    if vi is not None: m = re.fullmatch(r"#(\d+)", str(vi)); vi = round(PAL[int(m[1])]["ini"] * FPS - 1) / FPS if m else float(vi)
    json.dump({"duracao": DUR, "virada": vi, "eventos": sorted(EV, key=lambda e: e["t"])}, open(f"{P}/eventos.json", "w"), ensure_ascii=False, indent=1)
preparar()

def quadro(b, f, bruto, alfa, topos):
    pap = b["fundo"] == "papel"; F = PAPEL.copy() if pap else bruto.astype(np.float32); foco = b.get("foco", V.get("foco", [.5, .42]))
    if b["fundo"] == "fala" and V.get("cor_fala") == "cinema": F = cinema(F)
    z = zoom(b, f) if not pap else 1; F = camera(F, z, foco); pes = None
    if b["fundo"] == "fala" and alfa is not None and (b.get("atras") or b.get("icone") or topos or b.get("_topoF")): pes = F.copy(); al = camera(alfa, z, foco).astype(np.float32)[..., None] / 255
    if b["fundo"] == "midia" and b.get("luz"): F *= b["luz"]
    for im, op in topos: h = RAMPA.shape[0]; q = RAMPA * op; F[:h] = F[:h] * (1 - q) + im[:h] * q
    if b.get("icone") and f >= b["icone"]["_f"]: ic = b["icone"]; desenho(F, ic["nome"], ic.get("x", 360), ic.get("y", 360), ic.get("raio", 240), 13, CO["tinta" if pap else "branco"])
    if b.get("circulo") is not None or b.get("desenhos"):
        c = b.get("circulo") if isinstance(b.get("circulo"), dict) else {}; f0 = b["f0"] if c.get("palavra") is None else round(PAL[b["p0"] + c["palavra"]]["ini"] * FPS) - 1; nome = "vazio"
        for q, d in b.get("_des", []):
            if q <= f < b["_desf"]: nome = d
        if f >= f0: desenho(F, nome, 360, c.get("y", 640), c.get("raio", 222), 10, CO["tinta" if pap else "branco"])
    if b.get("atras"): texto(F, {**b, "g": [[ln for ln in g if ln[0]] for g in b["g"]]} if b.get("_sep") else b, f)
    if pes is not None: F = F * (1 - al) + pes * al
    if not b.get("atras"): texto(F, b, f)
    if b.get("recorte") and f >= b["_rec0"]: cola_recorte(F, b, f)
    return np.clip(F, 0, 255).astype(np.uint8)
for b in BL: b["_topoF"] = bool(b.get("topo"))
TOPOS = [(b["f0"], next((c["f0"] for c in BL if c["i"] > b["i"] and not c.get("topo") and not c.get("segue_topo")), NF), b["topo"]) for b in BL if b.get("topo")]
def topos_em(f, cache):
    o = []
    for a, z, arq in TOPOS:
        op = min(1, max(0, (f - a + 1) / 13)) if f < z else max(0, 1 - (f - z + 1) / 8)
        if op > 0 and f >= a:
            if arq not in cache: cache[arq] = Clipe(arq, 0, 1, W, RAMPA.shape[0], (.5, .5)).prox().astype(np.float32)
            o.append((cache[arq], op))
    return o
def trecho(j):
    try: return _trecho(j)
    except SystemExit as e: raise RuntimeError(str(e))  # sys.exit dentro do processo paralelo travava o Pool
def _trecho(j):
    n, a, z, so, saida = j; cache = {}; enc = None
    if saida: enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", saida], stdin=subprocess.PIPE)
    for b in BL:
        x, y = max(a, b["f0"]), min(z, b["f1"])
        if x >= y: continue
        if so is not None:
            q = [f for f in so if x <= f < y]
            if not q: continue
        fs = range(x, y) if so is None else range(min(q), max(q) + 1); src = al = None; n0 = len(fs)
        if b["fundo"] == "fala": src = Clipe(V.get("fala", "fala.mp4"), fs[0] / FPS - .002 + 0.0, n0)
        if b["fundo"] == "midia": src = Clipe(b["midia"], b.get("de", 0) + (fs[0] - b["f0"]) / FPS, n0, foco=b.get("foco_midia", (.5, .5)))
        prec = b.get("atras") or b.get("icone") or any(topos_em(f, cache) for f in (fs[0], fs[-1]))
        if b["fundo"] == "fala" and prec and os.path.exists(f"{P}/alpha.mp4"): al = Clipe("alpha.mp4", fs[0] / FPS - .002, n0, cinza=True)
        for f in fs:
            br = src.prox() if src else None; af = al.prox() if al else None
            if so is not None and f not in so: continue
            q = quadro(b, f, br, af, topos_em(f, cache) if b["fundo"] == "fala" else [])
            if enc: enc.stdin.write(q.tobytes())
            else: cv2.imwrite(f"{P}/quadros/{f/FPS:06.2f}.jpg", q, [1, 92])
        for c in (src, al):
            if c: c.fim()
    if enc: enc.stdin.close(); enc.wait()
    return n
if __name__ == "__main__":
    if A.so_plano: print(f"{len(BL)} blocos, {DUR:.2f}s"); sys.exit()
    if any((b.get("atras") or b.get("icone") or b.get("topo")) and b["fundo"] == "fala" for b in BL) and not os.path.exists(f"{P}/alpha.mp4"): sys.exit("tem elemento atrás da pessoa: rode antes o recorte.py")
    falta = {x for b in BL for x in [b.get("midia"), b.get("topo"), (b.get("recorte") or {}).get("img"), V.get("fala", "fala.mp4") if b["fundo"] == "fala" else None] if x and not os.path.exists(x if os.path.isabs(x) else f"{P}/{x}")}
    if falta: sys.exit("não achei: " + ", ".join(sorted(falta)))
    for b in BL:
        for d in b.get("desenhos", []) + ([b["icone"]["nome"]] if b.get("icone") else []): desenhos.mascara(d, 10, 1)
    if A.quadros:
        import shutil; shutil.rmtree(f"{P}/quadros", ignore_errors=True); os.makedirs(f"{P}/quadros"); so = sorted({min(NF - 1, round(float(x) * FPS)) for x in A.quadros.split(",")}); js = [(i, 0, NF, so[i::A.jobs], None) for i in range(A.jobs)]
        js = [j for j in js if j[3]]; Pool(A.jobs).map(trecho, js, 1); print("quadros/", len(so)); sys.exit()
    a, z = (round(float(x) * FPS) for x in A.trecho.split(",")) if A.trecho else (0, NF); os.makedirs(f"{P}/partes", exist_ok=True); n = A.jobs * 3; c = np.linspace(a, z, n + 1).round().astype(int)
    js = [(i, int(c[i]), int(c[i + 1]), None, f"{P}/partes/{i:02d}.mp4") for i in range(n) if c[i + 1] > c[i]]
    for i in Pool(A.jobs).imap_unordered(trecho, js, 1): print(f"parte {i+1}/{n}", flush=True)
    open(f"{P}/partes/l.txt", "w").write("".join(f"file '{j[4]}'\n" for j in js)); sd = f"{P}/{'trecho' if A.trecho else 'imagem'}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{P}/partes/l.txt", "-c", "copy", "-movflags", "+faststart", sd], check=True); print("pronto", sd)
