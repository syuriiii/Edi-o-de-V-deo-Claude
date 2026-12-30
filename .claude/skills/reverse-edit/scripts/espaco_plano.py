#!/usr/bin/env python3
"""A inteligência do estilo palavra-no-espaco: lê a FALA (o que cada frase faz, qual palavra manda), acha o ROSTO em cada momento e
monta o roteiro com o texto no espaço livre e a câmera já enquadrada. Depois confere tudo por conta, não por olho.

  espaco_plano.py planejar video.mp4 words.json -o roteiro.json [--src cortado.mp4] [--recorte pessoa.webm] [--mesa x,y,largura]
                  [--material material.json] [--calmo] [--anterior outro.json ...]
      -> roteiro.json + roteiro.leitura.md (frase, função, palavra-chave, escolha, motivo, pendências). É RASCUNHO: leia e melhore.
  espaco_plano.py conferir roteiro.json [--palavras words.json] [--public public]
      -> texto no rosto, texto fora da tela, bloco em cima de bloco, palavra falada sem texto, texto fora do tempo. Sai 1 se houver ✗.

words.json: {"words":[{"w","s","e"}]} (scripts/transcribe.py). material.json (tudo opcional, caminhos dentro de public/):
  {"fotos":[{"src"|"img":..,"diz":["praia","mar"]}], "perfil":{"nome":..,"nomeReal":..,"bio":[..]}, "lugares":{"japão":{"img":..}}}
"""
import sys, json, re, os, argparse, unicodedata, random, functools
import numpy as np
W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__)); FONTES = os.path.join(AQUI, "../remotion/public/fonts")
F = dict(sans="InterTight-700.ttf", mini="InterTight-600.ttf", mona="MonaSansExp-900i.ttf", script="MeieScript-400.ttf", mao="ReenieBeanie-400.ttf", anton="Anton-400.ttf", pf="PlayfairDisplay-900.ttf")

@functools.lru_cache(None)
def fonte(k):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTES, F[k]), 200)
@functools.lru_cache(None)
def larg(s, tam, k="sans"): return fonte(k).getlength(s) / 200 * tam - (0.02 * tam * len(s) if k == "sans" else 0)
def nrm(s): return re.sub(r"[^a-z0-9%]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
def limpa(s): return s.strip().strip('.,;:…"“”').strip()

# ---------------------------------------------------------------- rosto
def rostos(video, ini=0.0, dur=None, passo=0.3):
    """[(t, x0, y0, x1, y1)] no quadro 1080x1920 (o vídeo preenche o quadro, como objectFit cover)."""
    import cv2
    c = cv2.VideoCapture(video); fps = c.get(5) or 30; n = c.get(7) / fps; vw, vh = c.get(3), c.get(4); fim = min(n, ini + dur) if dur else n
    det = [cv2.CascadeClassifier(cv2.data.haarcascades + f"haarcascade_{x}.xml") for x in ("frontalface_alt2", "profileface")]
    esc = max(W / vw, H / vh); ox, oy = (W - vw * esc) / 2, (H - vh * esc) / 2; out = []; t = ini; passo = max(passo, (fim - ini) / 150)
    if ini > .5: c.set(0, ini * 1000)
    q = int(round(c.get(1))) if ini > .5 else 0                           # lê em sequência: buscar quadro a quadro é 10x mais lento
    while t < fim - 0.02:
        while q < int(t * fps): c.grab(); q += 1
        ok, im = c.read(); q += 1
        if not ok: break
        k = 480 / im.shape[1]; g = cv2.equalizeHist(cv2.cvtColor(cv2.resize(im, None, fx=k, fy=k), cv2.COLOR_BGR2GRAY)); m = int(g.shape[1] * .1)
        d = [tuple(b) for b in det[0].detectMultiScale(g, 1.1, 4, minSize=(m, m))]
        if not d: d = [tuple(b) for b in det[1].detectMultiScale(g, 1.1, 5, minSize=(m, m))] + [(g.shape[1] - x - w, y, w, h) for x, y, w, h in det[1].detectMultiScale(cv2.flip(g, 1), 1.1, 5, minSize=(m, m))]
        if d:
            x, y, w, h = max(d, key=lambda b: b[2] * b[3]); e = esc / k
            out.append((t, x * e + ox, (y - .18 * h) * e + oy, (x + w) * e + ox, (y + 1.08 * h) * e + oy))    # sobe para pegar o cabelo
        t += passo
    if len(out) >= 4:   # joga fora detecção que pula para outro canto
        a = np.array(out); med = np.median(a[:, 1:], 0); lado = max(120, med[2] - med[0])
        out = [tuple(r) for r in a if abs((r[1] + r[3]) / 2 - (med[0] + med[2]) / 2) < 1.6 * lado and abs(r[2] - med[1]) < 1.4 * lado] or out
    return out
def rosto_em(fs, a, b=None):
    """união dos rostos entre a e b; sem detecção, usa a mais próxima no tempo; None se nunca achou"""
    if not fs: return None
    v = [f for f in fs if a - .3 <= f[0] <= (b or a) + .3] or [min(fs, key=lambda f: abs(f[0] - a))]; v = np.array(v)
    return [float(v[:, 1].min()), float(v[:, 2].min()), float(v[:, 3].max()), float(v[:, 4].max())]

# ---------------------------------------------------------------- câmera (igual ao base.tsx)
def cam_em(ks, t):
    c = {k: ks[0].get(k, 0) for k in "xyzr"}
    for k in ks[1:]:
        p = min(1, max(0, (t - k["t"]) / (k.get("dur") or .3))); p = 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
        for j in "xyzr": c[j] += (k.get(j, 0) - c[j]) * p
    c["z"] *= 1 + .022 * max(0, t - ks[0]["t"]); z = c["z"] = max(1, c["z"])
    c["x"] = min(W - W / 2 / z, max(W / 2 / z, c["x"])); c["y"] = min(H - H / 2 / z, max(H / 2 / z, c["y"])); return c
def na_tela(b, c): return [(b[0] - c["x"]) * c["z"] + W / 2, (b[1] - c["y"]) * c["z"] + H / 2, (b[2] - c["x"]) * c["z"] + W / 2, (b[3] - c["y"]) * c["z"] + H / 2]
def cruza(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

# ---------------------------------------------------------------- tamanho de cada tipo de texto (caixa no quadro sem zoom)
def linhas(ps, uma=False):
    L = []
    for p in ps:
        if L and (uma or p.get("cola")): L[-1].append(p)
        else: L.append([p])
    return L
def caixa(b, t=None):
    tp, x, y, tam = b["tipo"], b.get("x", 0), b.get("y", 0), b.get("tam")
    if tp in ("pilha", "linha"):
        tam = tam or 96; w = h = 0
        for l in linhas(b["palavras"], tp == "linha"):
            alto = max(p.get("tam", tam) for p in l); w = max(w, l[0].get("dx", 0) * tam + sum(larg(p["p"], p.get("tam", tam)) for p in l) + .2 * alto * (len(l) - 1)); h += alto * .73
        h += .25 * tam; r = np.radians(b.get("rot", 0)); c, s = np.cos(r), np.sin(r); P = [(u * c - v * s, u * s + v * c) for u in (0, w) for v in (0, h)]
        return [x + min(p[0] for p in P), y + min(p[1] for p in P), x + max(p[0] for p in P), y + max(p[1] for p in P)]
    if tp in ("palavra", "mini"):
        tam = tam or (104 if tp == "palavra" else 40); ps = b["palavras"]
        if tp == "palavra": w = max(larg(p["p"], p.get("tam", tam)) for p in ps)
        else:
            g, w = 0, 0
            for p in ps: g = 0 if p.get("novo") else g; g += larg(p["p"], tam, "mini") + .26 * tam; w = max(w, g)
        return [x - w / 2, y - tam * .55, x + w / 2, y + tam * .55]
    if tp == "pula": tam = tam or 210; w = larg(b["texto"], tam) + .16 * tam * len(b["texto"]); return [x - w / 2, y - tam * .7, x + w / 2, y + tam * .7]
    if tp == "trilha":
        tam, ps = tam or 118, b["palavras"]; i = max([k for k, p in enumerate(ps) if t is None or t >= p["t"]] or [0]); w = larg(ps[i]["p"], tam); cx = x + ps[i].get("dx", (-1 if i % 2 else 1) * b.get("zig", 60)); cy = y - i * b.get("passo", 200)
        return [cx - w / 2, cy - tam * .6, cx + w / 2, cy + tam * .6]
    if tp == "rabisco":
        tam = tam or 80; ws = [sum(larg(c, 1, "mona") + .02 for c in l["p"].upper()) * l.get("tam", tam * (1.16 if i else .84)) for i, l in enumerate(b["linhas"])]; w = min(860, max(ws)) + tam
        return [x - w / 2, y - tam * .3, x + w / 2, y + tam * 1.5 * len(ws)]
    if tp in ("mao", "script"): tam = tam or 130; w = larg(b["texto"], tam, tp); return [x + 40, y + tam * .2, x + 40 + w, y + tam * 1.1]
    if tp == "chao": return [x - b["larg"] / 2, y - .12 * b["larg"], x + b["larg"] / 2, y + b["alt"]]
    if tp == "caixa" or tp == "selecao": tam = tam or 80; return [x, y, x + larg(b["texto"], tam) + tam * .9, y + tam * 1.7]
    return None                                                      # parede, emojis, arco, placa...: olhe no quadro

# ---------------------------------------------------------------- leitura da fala
VAZIAS = set("""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela para pra pro com sem que quem se e ou mas eu tu voce voces ele ela eles elas nos a gente me te lhe meu minha seu sua
seus suas meus minhas este esta esse essa isso isto aquele aquela aquilo ja so tambem muito mais menos como quando onde porque ai la aqui ali foi era ser estar esta estou estava tem tinha ter vai vou ao aos
nao sim ate entre sobre cada toda todo tudo nada bem agora entao ne num numa dele dela deles isso sao e porque""".split())
LUG = "japao tokyo toquio dubai vietna filipinas paris franca italia roma londres inglaterra portugal lisboa espanha madri egito israel jerusalem africa angola mocambique estados eua miami orlando york mexico argentina chile peru china india grecia turquia rio bahia salvador recife fortaleza brasilia manaus curitiba floripa minas gramado".split()
FUNC = [   # função, gatilho na frase normalizada com espaços, o que ela pede (na ordem de preferência)
 ("chama para agir", r" (comenta|comente|segue|siga|salva|salve|compartilha|clica|clique|link|inscreva|manda) ", ["palavra"]),
 ("se apresenta", r" (meu nome e|eu sou (o|a) |me chamo|aqui e (o|a)) ", ["pilha_nome", "pilha"]),
 ("dá nome ao que criou", r" (por isso (eu )?(criei|comecei|fiz|montei|abri)|essa serie|esta serie|nova serie|parte (um|dois|tres|\d)|o nome (disso|e)) ", ["rabisco", "pilha"]),
 ("fala da rede", r" (instagram|perfil|seguidor(es)?|meus videos|nos meus videos|feed) ", ["perfil", "pilha"]),
 ("mostra o celular", r" (celular|rolando|reels?|tiktok|assist\w+|um video bonito|video bonito|viral\w*) ", ["celular", "pilha"]),
 ("fala de escrever", r" (escrev\w+|anot\w+|caderno|bloco de notas|rascunho) ", ["notas", "palavra_emoji", "pilha"]),
 ("mede tempo ou quantidade", r" (horas|dias|semanas|meses|anos|noites|minutos|segundos|mil|milhao|milhoes|bilhoes|\d[\d.,]*|dinheiro|reais) ", ["chao", "pula", "pilha"]),
 ("confessa a dor", r" (sofr\w+|dificil|trav\w+|medo|erro\w*|errad\w+|pior|dor|perdi|chor\w+|fracass\w+|cansad\w+|problema\w*) ", ["parede", "janela", "pilha"]),
 ("emociona", r" (vida|familia|deus|fe|saudade|amor|mae|pai|filh\w+|sonho\w*|coracao|alma|perdendo|perdido) ", ["grade", "script", "pilha"]),
 ("promete", r" (vou te (mostrar|ensinar|contar)|voce vai|vamos|a gente vai|imagina) ", ["ceu", "pilha"]),
 ("vira o jogo", r"^ (mas|so que|porem|ate que|ai) ", ["pula", "palavra", "trilha", "pilha"]),
 ("pergunta", r"\?", ["trilha", "pilha"]),
]
MUNDOS = dict(perfil=1, celular=1, notas=1, grade=1, ceu=1, mesa=1, visor=1)
EMO = dict(escrev="✍️", livro="📖", ler="📖", ideia="💡", pens="🧠", mente="🧠", dinheiro="💸", amor="❤️", coracao="❤️", celular="📱", video="🎥", camera="🎥", grav="🎥", viag="✈️", viaj="✈️", tempo="⏳", hora="⏰", fogo="🔥", casa="🏠", comida="🍝", music="🎧", ouv="👂", olh="👀", estud="📚", trabalh="💼", premio="🏆", ganh="🏆", deus="🙏", ora="🙏", fe="🙏", treino="💪", fort="💪", cafe="☕", mundo="🌎")

LIGA = set("que e mas porque para pra quando se com ate sem ou como".split())
def frases(ws):
    """fala -> blocos de 2 a 7 palavras. Primeiro as pausas de verdade (ponto, silêncio); dentro delas, a divisão de menor custo:
    prefere vírgula, respiro e palavra de ligação; foge de bloco de 1 palavra e de linha que termina em "de", "o", "que"."""
    sent, a = [], []
    for i, w in enumerate(ws):
        a.append(w)
        if i + 1 == len(ws) or w["w"][-1:] in ".?!…" or ws[i + 1]["s"] - w["e"] > .45: sent.append(a); a = []
    out = []
    for s in sent:
        n = len(s); best = [(0, 0)] + [(1e9, 0)] * n
        for f in range(1, n + 1):
            for i in range(max(0, f - 7), f):
                q, u = f - i, s[f - 1]; c = {1: 6, 2: 1.6, 3: .3, 4: 0, 5: 0, 6: .5, 7: 1.4}[q] + 1.2 + max(0, u["e"] - s[i]["s"] - 2.6) * 2
                if f < n:
                    enum = u["w"].endswith(",") and any(v["w"].endswith(",") or v["w"].lower() == "e" for v in s[f + 1 if nrm(s[f]["w"]) in VAZIAS else f:f + 3]) and f - max([0] + [j + 1 for j in range(f - 1) if s[j]["w"][-1:] in ","]) <= 3
                    c += 3 if enum else -1.8 if u["w"][-1:] in ",;:" else 0; c -= min(1.5, max(0, s[f]["s"] - u["e"]) * 6)
                    c += 3.5 if nrm(u["w"]) in VAZIAS else 0; c -= .9 if nrm(s[f]["w"]) in LIGA else 0
                if best[i][0] + c < best[f][0]: best[f] = (best[i][0] + c, i)
        cor, f = [], n
        while f: cor.append((best[f][1], f)); f = best[f][1]
        out += [s[x:y] for x, y in reversed(cor)]
    return out
def cortes(f, n):
    """onde quebrar um título em n linhas: linhas parecidas, sem terminar em palavra vazia"""
    import itertools
    def nota(c): L = [f[a:b] for a, b in zip(c, c[1:])]; t = [sum(len(w["w"]) + 1 for w in l) for l in L]; return max(t) - min(t) + sum(9 for l in L[:-1] if nrm(l[-1]["w"]) in VAZIAS)
    return min(((0, *c, len(f)) for c in itertools.combinations(range(1, len(f)), n - 1)), key=nota)
def e_lista(fs, i):
    """'ideias, ganchos e roteiros': 3+ itens de 1 ou 2 palavras separados por vírgula/e, numa frase ou em frases vizinhas"""
    ws = fs[i] + (fs[i + 1] if i + 1 < len(fs) and fs[i][-1]["w"].endswith(",") and len(fs[i]) <= 2 else []); it, a = [], []
    for w in ws:
        n = nrm(w["w"])
        if w["w"].lower() == "e" and a: it.append(a); a = []; continue
        a.append(w)
        if w["w"].endswith(","): it.append(a); a = []
    if a: it.append(a)
    it = [[w for w in x if nrm(w["w"]) not in VAZIAS] for x in it]; ok = len(it) >= 3 and all(1 <= len(x) <= 2 for x in it) and not any(verbo(x[0]["w"]) for x in it) and "," in "".join(w["w"] for w in ws)
    return (it[:4], len(ws) > len(fs[i])) if ok else None
def energia(video, ws):
    """volume de cada palavra em relação às vizinhas: é o que a pessoa enfatizou com a voz"""
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout; x = np.frombuffer(r, np.int16).astype(float)
    if len(x) < 16000: return [0.0] * len(ws)
    v = np.array([20 * np.log10(np.sqrt(np.mean(x[int(w["s"] * 16000):max(int(w["e"] * 16000), int(w["s"] * 16000) + 800)] ** 2)) + 1) if int(w["s"] * 16000) < len(x) else 0 for w in ws])
    return [float(np.clip(v[i] - np.median(v[max(0, i - 6):i + 7]), -6, 6)) for i in range(len(v))]
VERBOS = set("assiste assistem segura consegue conseguem mando manda faz fazem fica ficam pode podem quer querem sabe sabem precisa precisam existe acontece muda mudam fala falam vive vivem acha acham parece deixa deixam passa passam comeca usa usam vejo veem pega leva coloca entra sai digo disse fiz fez vi viu deu dei veio".split())
def verbo(p): n = nrm(p); return n in VERBOS or (len(n) > 4 and bool(re.search(r"(ava|avam|ando|endo|indo|aram|eram|iram|ei|ou|ia|iam|asse|esse|aria|eria)$", n)) and n not in ("dia", "familia", "historia", "ideia", "energia", "igreja", "alegria", "materia", "poesia", "noticia"))
ARTIGO = set("o a os as um uma meu minha meus minhas seu sua seus suas esse essa este esta do da dos das no na de".split())
def chave(f, gat, fn=""):
    """a palavra que manda: o assunto (nome depois de artigo) ganha do verbo; ênfase da voz, nome próprio e número contam muito"""
    def p(i, w):
        n = nrm(w["w"]); s = min(len(n), 9) * .22 + w.get("en", 0) * .28 + (min(w["e"] - w["s"], .9) / max(3, len(n))) * 6
        if n in VAZIAS: s -= 4
        if verbo(w["w"]) and fn != "chama para agir": s -= 1.6
        if i and nrm(f[i - 1]["w"]) in ARTIGO: s += .8
        if gat and n and re.search(rf"\b{n}\b", gat): s += 2.2
        if i and w["w"][:1].isupper(): s += 2
        if re.search(r"\d", n): s += 2
        return s + (.7 if i == len(f) - 1 else 0)
    return max(range(len(f)), key=lambda i: p(i, f[i]))

# ---------------------------------------------------------------- montagem
def montar_pilha(f, k, t_am=1.0, nome=False):
    """linhas curtas, palavra vazia cola na seguinte, a palavra-chave ganha linha e tamanho próprios"""
    ps = []; aberto = 0
    for i, w in enumerate(f):
        p = dict(p=limpa(w["w"]) + ("?" if w["w"].endswith("?") and "?" not in limpa(w["w"]) else ""), t=round(w["s"], 2), am=i == k)
        cola = i > 0 and i != k and i - 1 != k and aberto < 2 and (nrm(f[i - 1]["w"]) in VAZIAS or nrm(w["w"]) in VAZIAS) and len(limpa(f[i - 1]["w"]) + p["p"]) <= 10
        aberto = aberto + 1 if cola else 1
        if cola: p["cola"] = True
        if i == k: p["fator"] = 1.75 if nome else 1.35 if len(p["p"]) <= 9 else 1.12
        ps.append(p)
    return ps
def tamanhos(ps, tam, dx):
    o = []
    for i, p in enumerate(ps):
        q = {a: b for a, b in p.items() if a != "fator"}
        if "fator" in p: q["tam"] = round(tam * p["fator"])
        if not q.get("cola") and i and dx: q["dx"] = round(dx * ((i * 7) % 3) / 2, 2)
        o.append(q)
    return o
def achar_lugar(ps, rosto, evita, tam0=132, tam1=74):
    """testa lados, alturas e tamanhos; fica com o maior texto que não encosta no rosto e cabe com ele no quadro"""
    fx0, fy0, fx1, fy1 = rosto; fw, fh = fx1 - fx0, fy1 - fy0; melhor = None
    for tam in range(tam0, tam1 - 1, -6):
        for dx in (.35, 0):
            pp = tamanhos(ps, tam, dx); b0 = caixa(dict(tipo="pilha", x=0, y=0, tam=tam, palavras=pp, rot=0)); w, h = b0[2], b0[3]
            for lado, x, y in [("direita", fx1 + 40, fy0 + fh * .55 - h * .3), ("esquerda", fx0 - 40 - w, fy0 + fh * .55 - h * .3), ("peito à esquerda", max(56, fx0 - w * .55), fy1 + 46), ("peito à direita", min(W - 56 - w, fx1 - w * .45), fy1 + 46), ("peito", (fx0 + fx1 - w) / 2, fy1 + 60), ("acima da cabeça", (fx0 + fx1 - w) / 2, fy0 - h - 50)]:
                rot = 0 if lado == "acima da cabeça" else (3 if "direita" in lado else -4); bb = caixa(dict(tipo="pilha", x=x, y=y, tam=tam, palavras=pp, rot=rot)); f = [fx0 - 14, fy0, fx1 + 14, fy1 + 10]
                if bb[0] < 44 or bb[2] > W - 44 or bb[1] < 170 or bb[3] > 1500 or cruza(bb, f): continue
                s = tam * 1.0 + (26 if lado in ("direita", "esquerda") else 0) - (46 if lado == evita else 0) - (30 if evita and lado.split()[-1] == evita.split()[-1] and lado != evita else 0) - (18 if "acima" in lado else 0) + (6 if dx else 0)
                if melhor is None or s > melhor[0]: melhor = (s, dict(tipo="pilha", x=round(x), y=round(y), rot=rot, tam=tam, palavras=pp), lado, bb)
    return melhor
def enquadrar(bb, rosto, t, t0, fim, zmax=1.34):
    """câmera que mostra texto + rosto com folga, contando o avanço de 2,2%/s até o fim da cena"""
    u = [min(bb[0], rosto[0]), min(bb[1], rosto[1]), max(bb[2], rosto[2]), max(bb[3], rosto[3])]; der = 1 + .022 * max(0, fim - t0)
    z = max(1, min(zmax, W / (u[2] - u[0] + 110) / der, H / (u[3] - u[1] + 620) / der)); return dict(t=round(max(0, t), 2), x=round((u[0] + u[2]) / 2), y=round((u[1] + u[3]) / 2 + 40), z=round(z, 3))

def planejar(a):
    ws = [w for w in json.load(open(a.words, encoding="utf8"))["words"] if limpa(w["w"])]; en = energia(a.video, ws)
    for w, e in zip(ws, en): w["en"] = e
    fs, R = frases(ws), rostos(a.video); mat = json.load(open(a.material, encoding="utf8")) if a.material else {}; src = a.src or os.path.basename(a.video); fim_v = ws[-1]["e"] + .8
    sem = random.Random(" ".join(nrm(w["w"]) for w in ws)); usados, lidos, leitura, pend = {}, 0, [], []
    antes = set()
    for p in a.anterior or []: antes |= {c["tipo"] for c in (lambda d: d.get("roteiro") or d)(json.load(open(p, encoding="utf8")))["cenas"]}
    padrao = [W * .33, H * .24, W * .67, H * .5]; fotos = mat.get("fotos", []); cenas = []; ult_mundo = -9; evita = None; i = 0; tm = 0.0; teto = .18 if a.calmo else .36; ultf = None
    if not R: pend.append("nenhum rosto achado no vídeo: as posições são palpite, confira todos os quadros")
    fortes = [g[0]["s"] for n, g in enumerate(fs) if e_lista(fs, n)]              # lista tem prioridade: mundo mais fraco não gasta a vez dela
    while i < len(fs):
        f = fs[i]; t0 = f[0]["s"]; tn = fs[i + 1][0]["s"] if i + 1 < len(fs) else fim_v; txt = " " + " ".join(nrm(w["w"]) for w in f) + " "; fala = " ".join(w["w"] for w in f)
        achou = [(n, re.search(g, txt if g != r"\?" else fala), op) for n, g, op in FUNC]; achou = [x for x in achou if x[1]]; fn, gat, ops = (achou[0][0], achou[0][1].group(0), list(achou[0][2])) if achou else ("explica", "", ["pilha", "palavra", "trilha"])
        for _, _, o in achou[1:]: ops[-1:-1] = [x for x in o if x not in ops]
        li = e_lista(fs, i); lug = [w for w in f if nrm(w["w"]) in LUG]
        if li: fn, ops = "lista", ["mesa"] + ops; tn = fs[i + 2][0]["s"] if li[1] and i + 2 < len(fs) else fim_v if li[1] else tn
        elif len(lug) >= 2: fn, ops = "passeia por lugares", ["visor"] + ops
        k = chave(f, gat, fn); porque = []; rosto = rosto_em(R, t0, tn) or padrao; du = tn - t0
        def pode(o):
            if o == ultf and o != "pilha": return "acabou de usar"
            if o in MUNDOS:
                if usados.get(o): return "já usado neste vídeo"
                if t0 < 1.2: return "abertura fica com a pessoa"
                if o not in ("mesa", "visor") and any(-.1 <= x - tn < 3.2 for x in fortes): return "guardei a vez para a lista que vem logo"
                if t0 - ult_mundo < 3.2: return "mundo gráfico há pouco"
                if (tm + du) / fim_v > teto: return "passaria da dose de mundos"
                if du < 1.1: return "frase curta demais"
                if o == "visor" and not all(nrm(w["w"]) in {nrm(x) for x in mat.get("lugares", {})} for w in lug): return "faltam fotos dos lugares"
                if o in antes and sem.random() < .7: return "usado no vídeo anterior"
            if o == "chao" and not a.mesa: return "sem mesa ou chão informado (--mesa)"
            if o == "parede" and (not a.recorte or usados.get(o)): return "sem recorte da pessoa (--recorte)" if not a.recorte else "já usado"
            if o in ("pula", "rabisco", "janela", "chao", "script") and usados.get(o, 0) >= (2 if o == "pula" else 1): return "já usado"
            if o == "pula" and not 3 <= len(limpa(f[k]["w"])) <= 7: return "palavra-chave longa demais"
            if o == "trilha" and not 3 <= len(f) <= 6: return "pede 3 a 6 palavras"
            if o == "script" and not re.fullmatch(r"[a-zà-ú ]{3,9}", limpa(f[k]["w"]).lower()): return "palavra não cabe em cursiva"
            if a.calmo and o in ("pula", "trilha", "rabisco"): return "agitado demais para o tom calmo"
            if o in ("palavra", "trilha") and fn == "explica" and usados.get(o, 0) >= 2: return "já usado 2 vezes"
        esc = "pilha"
        if fn == "explica":                                                     # sem motivo forte, varia sem repetir a vizinha
            ops = sem.sample(["pilha", "pilha", "palavra", "trilha"], 4)
        for o in ops:
            m = pode(o)
            if not m: esc = o; break
            porque.append(f"{o}: {m}")
        if esc == "rabisco" and f[-1]["w"][-1:] not in ".?!…" and i + 1 < len(fs) and len(f) + len(fs[i + 1]) <= 11:   # o título leva a frase inteira e tem tempo de assentar
            i += 1; f = f + fs[i]; tn = fs[i + 1][0]["s"] if i + 1 < len(fs) else fim_v; du = tn - t0; fala = " ".join(w["w"] for w in f)
        pal = [dict(p=limpa(w["w"]) + ("?" if w["w"].endswith("?") else ""), t=round(w["s"], 2), am=j == k) for j, w in enumerate(f)]; entra = None; tx = []; cam = None; extra = {}
        pele = lambda ps: dict(tipo="mini", fixo=True, x=540, y=1330, tam=44, palavras=ps)
        if esc in MUNDOS:
            de, ate = round(t0 - .08, 2), round(tn - .08, 2); c = dict(tipo=esc, de=de, ate=ate); proxf = lambda n: [({"src" if "src" in x else "img": x.get("src") or x.get("img"), **({"ini": x["ini"]} if "ini" in x else {})}) for x in sem.sample(fotos, min(n, len(fotos)))]
            quadro = lambda n: dict(src=src, ini=round((n * 3.7 + 1) % max(2, fim_v - 3), 1))
            def foto(q, n):                                                      # foto cuja descrição bate com a palavra; senão, quadro do próprio vídeo
                m = [x for x in fotos if any(nrm(d) in nrm(q) or nrm(q) in nrm(d) for d in x.get("diz", []))]
                if m: return {j: v for j, v in m[0].items() if j != "diz"}
                pend.append(f"{de:.1f}s {esc}: falta imagem de “{q}” (pus um quadro do próprio vídeo)"); return quadro(n)
            if esc == "mesa":
                pos = [(170, 420), (560, 880), (130, 1420), (560, 1900)]; it = li[0]; c.update(fotos=[dict(foto(" ".join(limpa(w["w"]) for w in x), n), x=pos[n][0], y=pos[n][1], rotulo=" ".join(limpa(w["w"]) for w in x), t=round(x[0]["s"], 2)) for n, x in enumerate(it)])
                c["cam"] = [dict(t=(de if n == 0 else round(q["t"] - .1, 2)), x=q["x"] + 260, y=q["y"] + 330, z=1.15, r=(3, -3, 2, -2)[n]) for n, q in enumerate(c["fotos"])]; todas = f + (fs[i + 1] if li[1] else []); c["textos"] = [dict(pele([dict(p=w["w"], t=round(w["s"], 2)) for w in todas]), y=1600, tam=36)]; i += 1 if li[1] else 0
            elif esc == "visor": c.update(paradas=[dict({j: v for j, v in next(v for q, v in mat["lugares"].items() if nrm(q) == nrm(w["w"])).items()}, nome=limpa(w["w"]), t=round(w["s"] if n else de, 2)) for n, w in enumerate(lug)], textos=[dict(pele([dict(p, novo=nrm(p["p"]) in LUG or None, am=nrm(p["p"]) in LUG) for p in pal]), y=1262)])
            elif esc == "perfil":
                posts = proxf(8) or [dict(quadro(n), texto="") for n in range(8)]; c.update(src=src, ini=de, posts=posts, rola=round(de + max(.8, du * .45), 2), textos=[dict(pele(pal), y=1560)], **{"nome": "seuperfil", "nomeReal": "Seu nome", "bio": [], **mat.get("perfil", {})}); pend.append(f"{de:.1f}s perfil: " + ("confira capas e números" if fotos and "perfil" in mat else "ponha nome e capas REAIS do cliente; números só se ele passar"))
            elif esc == "celular": c.update(tela=foto(limpa(f[k]["w"]), 2), janela=[dict(t=0, y=360, h=1100, dur=0), dict(t=round(t0 + du * .4, 2), y=230, h=1400)], cam=[dict(t=de, x=540, y=930, z=.8, r=-3), dict(t=round(t0 + du * .5, 2), x=540, y=960, z=.98, r=-8)], textos=[pele(pal)])
            elif esc == "notas":
                ps = []; [ps.extend([p] + ([dict(p=EMO[e], t=round(p["t"] + .15, 2))] if (e := next((e for e in EMO if nrm(p["p"]).startswith(e)), None)) else [])) for p in pal]; c.update(palavras=ps)
            elif esc == "grade": c.update(palavras=[dict(p, italico=(nrm(p["p"]) in VAZIAS and not p["am"]) or None, cola=(j > 0 and not p["am"] and not pal[j - 1]["am"] and j % 2 == 1) or None) for j, p in enumerate(pal)])
            elif esc == "ceu": c.update(palavras=[dict(p, am=False, italico=(nrm(p["p"]) in VAZIAS) or None, cola=(j % 2 == 1 and nrm(p["p"]) in VAZIAS) or None) for j, p in enumerate(pal)], tela=foto(limpa(f[k]["w"]), 3), x=170, y=260, tam=min(200, int(780 / max(1, max(larg(p["p"], 1, "pf") for p in pal)))))
            ent = [e for e in ("mosaico", "zoom", "tinta", "chicote") if e != (cenas[-1].get("entra") if cenas else 0) and not any(x.get("entra") == e and e in ("mosaico", "tinta") for x in cenas)]; c["entra"] = "corte" if esc in ("perfil", "celular") else sem.choice(ent)
            cenas.append(c); usados[esc] = 1; tm += ate - de; ult_mundo = ate; evita = None
        else:
            z = None
            if esc in ("pilha", "pilha_nome"):
                m = achar_lugar(montar_pilha(f, k, nome=esc == "pilha_nome"), rosto, evita, 150 if len(f) <= 3 else 132)
                if m: b, lado, bb = m[1], m[2], m[3]; evita = lado; tx = [b]; cam = [(t0 - .12, enquadrar(bb, rosto, t0 - .12, t0, tn + 1.5))]; porque.append(f"{lado} do rosto, {b['tam']} px")
                else: porque.append("não coube em volta do rosto"); esc = "palavra"
            cx, cy = (rosto[0] + rosto[2]) / 2, min(1380, rosto[3] + (rosto[3] - rosto[1]) * .42)
            if esc in ("palavra", "palavra_emoji"):
                tam = int(min(112, 820 / max(larg(p["p"], 1) for p in pal))); x = min(W - 430, max(430, cx)); tx = [dict(tipo="palavra", x=round(x), y=round(cy), tam=tam, palavras=pal, ate=round(tn, 2))]
                em = [(w["s"], EMO[e]) for w in f for e in EMO if nrm(w["w"]).startswith(e) and len(nrm(w["w"])) > 2][:3]
                if em: tx.insert(0, dict(tipo="emojis", x=0, y=0, sai=round(tn, 2), itens=[dict(e=e, t=round(s + .05, 2), x=round(x + (-300, 290, -210)[n]), y=round(cy + (70, 20, -190)[n]), tam=120) for n, (s, e) in enumerate(em)]))
                cam = [(t0 - .1, enquadrar(caixa(tx[-1]), rosto, t0 - .1, t0, tn + 1.5, 1.2))]
            elif esc == "trilha":
                n = len(pal); lw = max(larg(p["p"], 128) for p in pal); livre = "esquerda" if rosto[0] > W - rosto[2] else "direita"; passo = 165; base = rosto[3] + 90 + passo * (n - 1); tam = int(128 * min(1, 520 / lw)); lw = lw * tam / 128
                base = min(1640, base); x = (max(lw / 2 + 80, rosto[0] - lw * .3) if livre == "esquerda" else min(W - lw / 2 - 80, rosto[2] + lw * .3)); passo = min(passo, (base - rosto[3] - 90) / max(1, n - 1)); tx = [dict(tipo="trilha", x=round(x), y=round(base), passo=round(passo), zig=30, tam=tam, palavras=pal, sai=round(tn, 2))]
                cam = [(p["t"] - .1, dict(t=round(max(0, p["t"] - .1), 2), x=540, y=round(max(rosto[1] + 500, base - j * passo - 230)), z=1.1 + .02 * j)) for j, p in enumerate(pal) if j % 2 == 0]
            elif esc == "pula":
                p = limpa(f[k]["w"]); r = [w for j, w in enumerate(f) if j != k]; tam = int(min(210, 760 / (larg(p, 1) + .16 * len(p)))); tx = [dict(tipo="pula", texto=p, t=round(f[k]["s"], 2), am=fn != "vira o jogo", x=round(min(W - 420, max(420, cx))), y=round(cy + 40), tam=tam)]
                if r:
                    m = achar_lugar(montar_pilha(r, chave(r, "") if len(r) > 2 else -1), [rosto[0], rosto[1], rosto[2], rosto[3]], "peito", 110, 66)
                    if m and not cruza(m[3], caixa(tx[0])): tx.append(m[1])
                    else: tx = [dict(tipo="palavra", x=round(min(W - 430, max(430, cx))), y=round(cy), tam=int(min(112, 820 / max(larg(q["p"], 1) for q in pal))), palavras=pal, ate=round(tn, 2))]; esc = "palavra"; porque.append("as duas partes não couberam sem se encostar")
                u = [caixa(q) for q in tx]; cam = [(t0 - .1, enquadrar([min(q[0] for q in u), min(q[1] for q in u), max(q[2] for q in u), max(q[3] for q in u)], rosto, t0 - .1, t0, tn + 1.5, 1.25))]
            elif esc == "chao":
                mx, my, ml = map(float, a.mesa.split(",")); r = [w for j, w in enumerate(f) if j < k]; dep = [w for j, w in enumerate(f) if j > k]; tx = [dict(tipo="chao", texto=limpa(f[k]["w"]).upper(), x=mx, y=my, larg=ml, alt=round(min(H - my - 20, ml * .85)), t=round(f[k]["s"], 2), **({"antes": [dict(p=limpa(w["w"]), t=round(w["s"], 2)) for w in dep]} if dep else {}))]
                m = achar_lugar(montar_pilha(r, -1), rosto, evita, 120, 70) if r else None
                if m: tx.insert(0, m[1])
                cam = [(t0 - .1, dict(t=round(max(0, t0 - .1), 2), x=540, y=880, z=1.16)), (f[k]["s"] - .15, dict(t=round(f[k]["s"] - .15, 2), x=540, y=1000, z=1.0))]
            elif esc == "script":
                r = [w for j, w in enumerate(f) if j != k]; m = achar_lugar(montar_pilha(r, -1), rosto, evita, 116, 74) if r and k == len(f) - 1 else None
                if m: b, bb = m[1], m[3]; tx = [b, dict(tipo="script", texto=limpa(f[k]["w"]).lower(), t=round(f[k]["s"], 2), x=round(bb[0] + 20), y=round(bb[3] - 60), tam=min(230, int(620 / larg(limpa(f[k]["w"]).lower(), 1, "script"))))]; cam = [(t0 - .1, enquadrar([bb[0], bb[1], bb[2], bb[3] + 200], rosto, t0 - .1, t0, tn + 1.5))]
                else: esc = "palavra"; tx = [dict(tipo="palavra", x=540, y=round(cy), tam=100, palavras=pal, ate=round(tn, 2))]; cam = [(t0 - .1, dict(t=round(t0, 2), x=540, y=900, z=1.1))]
            elif esc == "rabisco":
                n = 3 if len(f) >= 6 else 2; cor = cortes(f, n); ls = [f[cor[q]:cor[q + 1]] for q in range(n)]; b = dict(tipo="rabisco", x=540, y=0, tam=84, linhas=[dict(p=" ".join(limpa(w["w"]) for w in l), t=round(l[0]["s"], 2)) for l in ls]); bb = caixa(b); b["y"] = round(rosto[1] - bb[3] - 60) if rosto[1] - bb[3] > 230 else round(rosto[3] + 90); tx = [b]; cam = [(t0 - .1, dict(t=round(max(0, t0 - .1), 2), x=540, y=900, z=1.0))]
            elif esc in ("parede", "janela"):
                p = limpa(f[k]["w"]).upper(); tx = [pele(pal)]; y0 = round(max(120, rosto[1] - 190)); h = round(min(1180, 1480 - y0)); extra = dict(janela=[dict(t=round(t0, 2), y=y0, h=h)]); tx[0]["y"] = min(1400, y0 + h - 110)
                if esc == "parede": tx.insert(0, dict(tipo="parede", atras=True, texto=p, x=540, y=round(rosto[3] + 80), alt=round(rosto[3] + 80 - y0 + 60), t=round(f[k]["s"], 2))); extra["recorte"] = a.recorte
                cam = [(t0 - .1, dict(t=round(max(0, t0 - .1), 2), x=round(cx), y=round((rosto[1] + rosto[3]) / 2 + 160), z=1.05))]
            de, ate = round(max(0, t0 - .08), 2) if cenas else 0, round(tn - .08, 2); ant = cenas[-1] if cenas else None
            junta = ant and ant["tipo"] == "fala" and not extra and "janela" not in ant and ate - ant["de"] < 5.2 and esc not in ("rabisco", "chao") and not any(q["tipo"] in ("rabisco", "chao", "trilha", "palavra") for q in ant["textos"]) and esc not in ("trilha",)
            if junta:                                                            # mesma cena: o texto velho desfoca e a câmera anda até o novo
                for q in ant["textos"]:
                    if q.get("desfoca") is None and q["tipo"] not in ("emojis",): q["desfoca"] = round(t0 - .05, 2); q["sai"] = round(t0 + (.25 if any((caixa(q) and caixa(n) and cruza(caixa(q), caixa(n))) for n in tx) else 1.4), 2)
                ant["textos"] += tx; ant["cam"] += [c for _, c in cam]; ant["ate"] = ate
            else:
                if cenas and not entra: entra = next(e for e in sem.sample(["foco", "recuo", "zoom", "negativo"], 4) if e != ant.get("entra")) if ant["tipo"] != "fala" or sem.random() < .5 else "corte"
                c0 = [c for _, c in cam]; c0[0]["t"] = de; cenas.append(dict(tipo="fala", src=src, ini=de, de=de, ate=ate, entra=entra or "foco", cam=c0, textos=tx, **extra))
        usados[esc] = usados.get(esc, 0) + 1; ultf = esc; leitura.append((t0, fala if fn != "lista" or not li[1] else fala + " " + " ".join(w["w"] for w in fs[i]), fn, limpa(f[k]["w"]), esc, "; ".join(porque))); i += 1
    for x, y in zip(cenas, cenas[1:]): x["ate"] = y["de"]                          # sem buraco preto entre cenas
    cenas[-1]["ate"] = round(fim_v, 2); sfx = []
    for c in cenas[1:]:
        if c["tipo"] != "fala" or c["entra"] in ("negativo", "zoom"): sfx.append(dict(t=round(c["de"] - .1, 2), src="sons/whoosh.mp3", vol=.4))
    for c in cenas:
        for q in c.get("textos", []):
            if q["tipo"] in ("pula", "chao", "parede"): sfx.append(dict(t=q["t"], src="sons/impacto.mp3", vol=.4))
        for q in (c.get("fotos", []) + c.get("paradas", [])[1:]): sfx.append(dict(t=q["t"], src="sons/click.mp3", vol=.6))
    json.dump(json.loads(json.dumps(dict(roteiro=dict(dur=round(fim_v, 2), voz=src, cenas=cenas, sfx=sfx))), object_hook=lambda d: {k: v for k, v in d.items() if v is not None and v is not False or k == "am"}), open(a.o, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    md = ["# Leitura do roteiro (rascunho automático)", "", "Releia frase por frase. Troque o que for óbvio demais, e mude a palavra-chave quando o sentido pedir outra.", "", "| t | frase | o que faz | palavra que manda | escolha | por quê |", "|---|---|---|---|---|---|"] + [f"| {t:.1f} | {q} | {n} | **{k}** | `{e}` | {p} |" for t, q, n, k, e, p in leitura]
    if pend: md += ["", "## Pendências", *[f"- {p}" for p in dict.fromkeys(pend)]]
    lm = re.sub(r"\.json$", "", a.o) + ".leitura.md"; open(lm, "w", encoding="utf8").write("\n".join(md) + "\n"); print("\n".join(md[5:])); print(f"\n{len(cenas)} cenas, mundos em {tm / fim_v:.0%} do tempo -> {a.o} + {lm}")

# ---------------------------------------------------------------- conferência
def conferir(a):
    d = json.load(open(a.roteiro, encoding="utf8")); r = d.get("roteiro") or d; erros, avisos = [], []; cache = {}; ditas = []
    def todas(o):
        if isinstance(o, dict):
            if "p" in o and "t" in o: ditas.extend((nrm(x), o["t"], isinstance(o["p"], str) and " " in o["p"]) for x in str(o["p"]).split())
            elif "texto" in o and "t" in o: ditas.extend((nrm(x), o["t"], " " in o["texto"]) for x in str(o["texto"]).split())
            elif "rotulo" in o: ditas.extend((nrm(x), o["t"], False) for x in o["rotulo"].split())
            for v in o.values(): todas(v)
        elif isinstance(o, list): [todas(v) for v in o]
    todas(r["cenas"]); fim = 0
    for c in r["cenas"]:
        if abs(c["de"] - fim) > .04: erros.append(f"{c['de']:.2f}s: buraco ou sobreposição entre cenas (a anterior acaba em {fim:.2f}s)")
        fim = c["ate"]
        if c["tipo"] != "fala": continue
        cam = c.get("cam") or [dict(t=c["de"], x=540, y=960, z=1)]; v = os.path.join(a.public, c["src"]); R = None
        if os.path.exists(v):
            ch = (v, c.get("ini", 0), round(c["ate"] - c["de"], 2))
            if ch not in cache: cache[ch] = [(f[0] - c.get("ini", 0) + c["de"], *f[1:]) for f in rostos(v, c.get("ini", 0), c["ate"] - c["de"])]
            R = cache[ch]
        else: avisos.append(f"{c['de']:.1f}s: {v} não existe, rosto não conferido")
        vivos = []
        for b in c.get("textos", []):
            if caixa(b) is None: continue
            tpal = [p["t"] for p in b.get("palavras", b.get("linhas", []))] or [b.get("t", c["de"])]; t1 = min(x for x in (b.get("sai"), b.get("desfoca"), b.get("ate"), c["ate"]) if x is not None); nome = f"{b['tipo']} “{' '.join(p['p'] for p in b.get('palavras', b.get('linhas', []))) or b.get('texto', '')}”"
            for t in sorted({round(min(t1, tpal[-1] + .15), 2), round(t1 - .04, 2)} | ({round(x + .1, 2) for x in tpal} if b["tipo"] == "trilha" else set())):
                bx = caixa(b, t); s = bx if b.get("fixo") else na_tela(bx, cam_em(cam, t))
                sobra = max(16 - s[0], s[2] - (W - 16), 16 - s[1], s[3] - (H - 60))
                if sobra > 0: erros.append(f"{t:.2f}s: {nome} sai {sobra:.0f} px da tela (caixa {[round(q) for q in s]})")
                f = rosto_em(R, t) if R and not b.get("atras") else None
                if f:
                    fx = f[2] - f[0]; miolo = [f[0] + .1 * fx, f[1] + .22 * (f[3] - f[1]), f[2] - .1 * fx, f[3] - .06 * (f[3] - f[1])]; ff = na_tela(miolo, cam_em(cam, t)); q = cruza(s, ff) / max(1, (ff[2] - ff[0]) * (ff[3] - ff[1]))
                    if q > .06: erros.append(f"{t:.2f}s: {nome} cobre {q:.0%} do rosto")
            if s[3] > 1560 and not b["tipo"] == "chao": avisos.append(f"{t:.2f}s: {nome} fica na faixa da interface do Instagram (abaixo de 1560)")
            if not b.get("atras"): vivos.append((tpal[0], t1, bx, nome, b.get("fixo")))
        for x in range(len(vivos)):
            for y in range(x + 1, len(vivos)):
                A, B = vivos[x], vivos[y]
                if A[4] == B[4] and min(A[1], B[1]) - max(A[0], B[0]) > .1 and cruza(A[2], B[2]) > .12 * min((A[2][2] - A[2][0]) * (A[2][3] - A[2][1]), (B[2][2] - B[2][0]) * (B[2][3] - B[2][1])) and not {A[3].split()[0], B[3].split()[0]} & {"script", "mao"}: erros.append(f"{B[0]:.2f}s: {B[3]} em cima de {A[3]}")
    if a.palavras:
        ws = [w for w in json.load(open(a.palavras, encoding="utf8"))["words"] if nrm(w["w"])]; falta = []
        for w in ws:
            m = [abs(t - w["s"]) for n, t, fr in ditas if n == nrm(w["w"]) and (abs(t - w["s"]) < 2.5 if fr else True)]
            if not m or min(m) > 2.5: falta.append(f"{w['w']}({w['s']:.1f}s)")
            elif min(m) > .15 and not any(fr for n, t, fr in ditas if n == nrm(w["w"]) and abs(t - w["s"]) < 2.5): erros.append(f"{w['s']:.2f}s: “{w['w']}” entra {min(m):.2f} s fora da fala")
        print(f"fala com texto na tela: {1 - len(falta) / max(1, len(ws)):.0%}")
        if falta: (erros if len(falta) > .15 * len(ws) else avisos).append("sem texto: " + " ".join(falta))
    print("\n".join(["✗ " + e for e in erros] + ["⚠ " + x for x in avisos]) or "GEOMETRIA E TEMPO: OK"); sys.exit(bool(erros))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("planejar"); p.add_argument("video"); p.add_argument("words"); p.add_argument("-o", default="roteiro.json")
    for x in ("--src", "--recorte", "--mesa", "--material"): p.add_argument(x)
    p.add_argument("--calmo", action="store_true"); p.add_argument("--anterior", nargs="*")
    c = sp.add_parser("conferir"); c.add_argument("roteiro"); c.add_argument("--palavras"); c.add_argument("--public", default="public"); a = ap.parse_args(); (planejar if a.cmd == "planejar" else conferir)(a)
