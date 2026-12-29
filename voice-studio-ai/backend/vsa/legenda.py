"""Tempo real de cada palavra e legenda SRT."""
import difflib
import re
import unicodedata

from .texto import RE_PAUSA, preparar


def _n(p):
    p = unicodedata.normalize("NFD", p.lower())
    return "".join(c for c in p if c.isalnum())


def limpo(texto):
    """Texto de tela: sem marcações de pausa ou emoção."""
    return re.sub(r"\s+([,.!?;:])", r"\1", re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", RE_PAUSA.sub(" ", texto)))).strip()


# formas faladas que o reconhecedor costuma escrever por extenso: não são erro de pronúncia
_IGUAIS = {"ta": "esta", "to": "estou", "tava": "estava", "pra": "para", "pro": "para", "ce": "voce", "quatorze": "catorze"}


def comparar_fala(esperado, ouvido):
    """Percentual de palavras pedidas que o reconhecedor ouviu, e quais diferiram. Mede erro grosso, não beleza da voz."""
    a = [_IGUAIS.get(w, w) for w in map(_n, limpo(esperado).split()) if w]
    b = [_IGUAIS.get(w, w) for w in map(_n, preparar(ouvido)["preparado"].split()) if w]
    if not a:
        return dict(acerto=1.0, diferencas=[])
    dif, erros = [], 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        x, y = "".join(a[i1:i2]), "".join(b[j1:j2])
        # grafia diferente do mesmo som ("uátsap"/"whatsapp", "efe jota u"/"fju") não conta quando é muito parecida
        if x and y and difflib.SequenceMatcher(None, x, y).ratio() >= 0.8:
            continue
        erros += max(i2 - i1, j2 - j1)
        dif.append(dict(pedido=" ".join(a[i1:i2]), ouvido=" ".join(b[j1:j2])))
    return dict(acerto=round(max(0.0, 1 - erros / len(a)), 3), diferencas=dif[:8])


def alinhar(texto, ouvidas, inicio, fim):
    """Põe em cada palavra do texto original o tempo da palavra ouvida; o que não casar é interpolado entre as vizinhas."""
    ps = limpo(texto).split()
    if not ps:
        return []
    a, b = [_n(p) for p in ps], [_n(o["texto"]) for o in ouvidas]
    t = [None] * len(ps)
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            if a[m.a + k]:
                o = ouvidas[m.b + k]
                t[m.a + k] = [max(inicio, min(fim, o["inicio"])), max(inicio, min(fim, o["fim"])), True]
    i = 0
    while i < len(ps):
        if t[i] is None:
            j = i
            while j < len(ps) and t[j] is None:
                j += 1
            ini = t[i - 1][1] if i else inicio
            ate = t[j][0] if j < len(ps) else fim
            peso = [len(p) + 1 for p in ps[i:j]]
            c = ini
            for k, w in zip(range(i, j), peso):
                d = max(0.0, ate - ini) * w / sum(peso)
                t[k] = [c, c + d, False]
                c += d
            i = j
        i += 1
    return [dict(texto=p, inicio=round(x[0], 3), fim=round(max(x[0], x[1]), 3), medido=x[2]) for p, x in zip(ps, t)]


def blocos(palavras, max_letras=42, max_seg=5.0):
    """Agrupa palavras em legendas curtas, quebrando em pontuação sempre que der."""
    saida, atual = [], []
    for p in palavras:
        letras = sum(len(x["texto"]) + 1 for x in atual) + len(p["texto"])
        if atual and (letras > max_letras or p["fim"] - atual[0]["inicio"] > max_seg):
            saida.append(atual)
            atual = []
        atual.append(p)
        if re.search(r"[.!?…][\"')]*$", p["texto"]) or (re.search(r"[,;:]$", p["texto"]) and letras > max_letras * 0.55):
            saida.append(atual)
            atual = []
    if atual:
        saida.append(atual)
    return [dict(texto=" ".join(x["texto"] for x in b), inicio=b[0]["inicio"], fim=b[-1]["fim"]) for b in saida]


def _t(s):
    ms = max(0, round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt(itens):
    linhas, ant = [], 0.0
    for i, x in enumerate(itens, 1):
        ini = max(ant, x["inicio"])
        ant = max(ini + 0.05, x["fim"])
        linhas.append(f"{i}\n{_t(ini)} --> {_t(ant)}\n{x['texto']}\n")
    return "\n".join(linhas)
