"""Lê TXT, Markdown e SRT e separa em cenas, falas e frases."""
import re

from .texto import RE_PAUSA

_ABREV = r"(?:Dr|Dra|Sr|Sra|Srta|Prof|Profa|Pr|Pra|Bp|Pe|Av|Tel|tel|pág|p|ex|etc|aprox|vs|Ltda|S|A|a|d|C|n|N)"
RE_CENA = re.compile(r"^\s*(?:#{1,6}\s+(.+?)\s*#*|\**\s*((?:cena|parte|bloco|ato|capítulo|take)\s+[\w\d]+(?:\s*[:\-–—.].*)?|(?:abertura|introdução|gancho|hook|encerramento|conclusão|final|cta))\s*:?\s*\**)\s*$", re.I)
RE_FALA = re.compile(r"^\s*\**\s*([A-ZÀ-Ý][\wÀ-ÿ .'’-]{0,30}?)\s*(?:\(([^)]{1,60})\))?\s*\**\s*:\s*\**\s*(.*)$")
NAO_FALANTE = {"obs", "observação", "nota", "atenção", "importante", "exemplo", "dica", "resultado", "motivo", "conclusão", "lembre-se", "http", "https"}


def frases(texto, maximo=320):
    """Divide em frases sem quebrar em 'Dr.', '3.500' ou '...'."""
    marcado = re.sub(rf"\b({_ABREV})\.(?=\s)", "\\1\uE010", texto.strip())
    partes = re.split(r"(?<=[.!?…])[\"')\]]*\s+(?=[\"'(\[]*[A-ZÀ-Ý0-9—-])", re.sub(r"\s+", " ", marcado))
    saida = []
    for p in partes:
        p = p.replace("\uE010", ".").strip()
        if not p:
            continue
        # marcação de pausa sozinha pertence à frase anterior
        if saida and not RE_PAUSA.sub("", p).strip(" .") :
            saida[-1] += " " + p
            continue
        m = RE_PAUSA.match(p)
        if saida and m:
            saida[-1] += " " + m.group(0)
            p = p[m.end():].strip()
        saida.extend(partir_longo(p, maximo))
    return saida


def partir_longo(p, maximo):
    if not maximo or len(p) <= maximo:
        return [p] if p else []
    meio = None
    for padrao in (r"(?<=[.!?])\s", r"[;:]\s", r",\s", r"\s"):
        cortes = [m.end() for m in re.finditer(padrao, p) if 20 < m.end() < len(p) - 15 and m.end() <= maximo]
        if cortes:
            meio = min(cortes, key=lambda c: abs(c - min(maximo, len(p) // 2 if len(p) < 2 * maximo else maximo)))
            break
    if meio is None:
        meio = maximo
    return partir_longo(p[:meio].strip(), maximo) + partir_longo(p[meio:].strip(), maximo)


def _limpar_md(l):
    l = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", l)
    l = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", l)
    l = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", l) if re.match(r"^\s*(?:[-*+]\s|\d+[.)]\s)", l) else l
    l = re.sub(r"^\s*>\s?", "", l)
    return re.sub(r"(\*\*|__|\*|`|~~)", "", l)


def _tempo(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def ler_srt(texto):
    cenas, atual, fim_ant = [], None, None
    for b in re.split(r"\n\s*\n", texto.replace("\r", "").strip()):
        m = re.search(r"(\d+:\d\d:\d\d[,.]\d{1,3})\s*-->\s*(\d+:\d\d:\d\d[,.]\d{1,3})[^\n]*\n(.+)", b, re.S)
        if not m:
            continue
        ini, fim, t = _tempo(m[1]), _tempo(m[2]), re.sub(r"<[^>]+>|\{[^}]+\}", "", m[3]).replace("\n", " ").strip()
        if not t:
            continue
        if atual is None or (fim_ant is not None and ini - fim_ant > 2.0):
            atual = dict(titulo=f"Cena {len(cenas) + 1}", trechos=[])
            cenas.append(atual)
        atual["trechos"].append(dict(texto=t, falante=None, tempo_srt=[ini, fim]))
        fim_ant = fim
    if not cenas:
        raise ValueError("não achei legendas neste SRT")
    return cenas


def ler(texto, formato="txt", dialogo=None):
    """dialogo: True/False força; None detecta (duas ou mais pessoas com 'NOME: fala')."""
    texto = texto.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if formato == "srt" or re.search(r"\d+:\d\d:\d\d,\d{3}\s*-->", texto[:400]):
        return ler_srt(texto)
    if formato in ("md", "markdown"):
        texto = re.sub(r"\A---\n.*?\n---\n", "", texto, flags=re.S)
        texto = re.sub(r"```.*?```|<!--.*?-->", "", texto, flags=re.S)
    linhas = texto.split("\n")
    nomes = [m[1].strip() for l in linhas if (m := RE_FALA.match(_limpar_md(l))) and m[1].strip().lower() not in NAO_FALANTE and not RE_CENA.match(l)]
    if dialogo is None:
        dialogo = len(nomes) >= 2 and len(nomes) >= 0.5 * len([l for l in linhas if l.strip() and not RE_CENA.match(l)])
    cenas, bloco, falante, direcao = [], [], None, None

    def fechar():
        nonlocal bloco
        if bloco:
            if not cenas:
                cenas.append(dict(titulo="Cena 1", trechos=[]))
            for f in frases(" ".join(bloco)):
                cenas[-1]["trechos"].append(dict(texto=f, falante=falante, **({"direcao": direcao} if direcao else {})))
            bloco = []
    for l in linhas:
        if not l.strip() or re.fullmatch(r"\s*([-*_=])\1{2,}\s*", l):
            fechar()
            continue
        m = RE_CENA.match(l)
        if m:
            fechar()
            falante = None
            cenas.append(dict(titulo=_limpar_md(m[1] or m[2]).strip(" :"), trechos=[]))
            continue
        l = _limpar_md(l)
        m = RE_FALA.match(l) if dialogo else None
        if m and m[1].strip().lower() not in NAO_FALANTE:
            fechar()
            falante, direcao, l = m[1].strip(), m[2], m[3]
        # rubrica entre colchetes que não é pausa ([música sobe]) não é fala
        l = re.sub(r"\[(?!\s*pausa)[^\]]*\]", "", l, flags=re.I)
        if l.strip():
            bloco.append(l.strip())
    fechar()
    cenas = [c for c in cenas if c["trechos"]]
    if not cenas:
        raise ValueError("o roteiro está vazio")
    return cenas
