"""Preparação do português brasileiro para leitura em voz alta.

Só troca a FORMA escrita pela forma falada (3:16 -> capítulo três, versículo dezesseis). Nunca resume, corrige ou reescreve.
Cada troca é devolvida em `mudancas` para o usuário conferir, e o texto preparado é editável antes de gerar.
"""
import re

UNI = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove".split()
DEZ = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
CEN = "_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
ESC = [("", ""), ("mil", "mil"), ("milhão", "milhões"), ("bilhão", "bilhões"), ("trilhão", "trilhões"), ("quatrilhão", "quatrilhões")]
ORD_U = "_ primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono".split()
ORD_D = "_ décimo vigésimo trigésimo quadragésimo quinquagésimo sexagésimo septuagésimo octogésimo nonagésimo".split()
ORD_C = "_ centésimo ducentésimo trecentésimo quadringentésimo quingentésimo sexcentésimo septingentésimo octingentésimo nongentésimo".split()
MESES = "_ janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def _ate_mil(n, fem):
    if n == 100:
        return "cem"
    p = []
    if n >= 100:
        c = CEN[n // 100]
        p.append(c[:-2] + "as" if fem and n >= 200 else c)
        n %= 100
    if n >= 20:
        p.append(DEZ[n // 10])
        n %= 10
    if n or not p:
        p.append({1: "uma", 2: "duas"}.get(n, UNI[n]) if fem else UNI[n])
    return " e ".join(p)


def cardinal(n, fem=False):
    n = int(n)
    if n < 0:
        return "menos " + cardinal(-n, fem)
    if n < 1000:
        return _ate_mil(n, fem)
    grupos, i = [], 0
    while n:
        n, g = divmod(n, 1000)
        if g:
            grupos.append((i, g))
        i += 1
    if i > len(ESC):
        return " ".join(UNI[int(c)] for c in str(n))
    partes = []
    for i, g in reversed(grupos):
        if i == 0:
            partes.append((g, _ate_mil(g, fem)))
        elif i == 1:
            partes.append((g, "mil" if g == 1 else _ate_mil(g, fem) + " mil"))
        else:
            partes.append((g, _ate_mil(g, False) + " " + ESC[i][0 if g == 1 else 1]))
    txt = partes[0][1]
    for k, (g, t) in enumerate(partes[1:], 1):
        # "mil e cem", "dois mil e vinte e seis", mas "mil duzentos e cinquenta"
        ultimo = k == len(partes) - 1
        txt += (" e " if ultimo and (g <= 100 or g % 100 == 0) else ", " if grupos[-1][0] == 0 and k < len(partes) - 1 else " ") + t
    return txt.replace(", ", " ") if len(partes) < 4 else txt


def ordinal(n, fem=False):
    n = int(n)
    if not 0 < n < 1000:
        return cardinal(n, fem)
    p = [t[d] for t, d in ((ORD_C, n // 100), (ORD_D, n // 10 % 10), (ORD_U, n % 10)) if d]
    return " ".join(x[:-1] + "a" if fem else x for x in p)


def decimal(txt, fem=False):
    """'1.250,5' -> 'mil duzentos e cinquenta vírgula cinco'."""
    inteiro, _, frac = txt.replace(".", "").partition(",")
    if not frac:
        return cardinal(inteiro, fem)
    zeros = len(frac) - len(frac.lstrip("0"))
    resto = frac.lstrip("0")
    falado = " ".join(["zero"] * zeros + ([cardinal(resto)] if resto and len(frac) <= 3 else [UNI[int(c)] for c in resto]))
    return f"{cardinal(inteiro, fem)} vírgula {falado}"


ROM = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)


def romano(s):
    t = 0
    for a, b in zip(s, s[1:] + " "):
        v = ROM[a]
        t += -v if b in ROM and ROM[b] > v else v
    return t


LIVROS = {
    "Gênesis": "Gn", "Êxodo": "Êx Ex", "Levítico": "Lv", "Números": "Nm", "Deuteronômio": "Dt", "Josué": "Js", "Juízes": "Jz", "Rute": "Rt",
    "Samuel": "Sm", "Reis": "Rs", "Crônicas": "Cr", "Esdras": "Ed", "Neemias": "Ne", "Ester": "Et", "Jó": "Jó", "Salmo": "Sl Salmos",
    "Provérbios": "Pv Pr", "Eclesiastes": "Ec", "Cânticos": "Ct Cantares", "Isaías": "Is", "Jeremias": "Jr", "Lamentações": "Lm", "Ezequiel": "Ez",
    "Daniel": "Dn", "Oseias": "Os", "Joel": "Jl", "Amós": "Am", "Obadias": "Ob", "Jonas": "Jn", "Miqueias": "Mq", "Naum": "Na", "Habacuque": "Hc",
    "Sofonias": "Sf", "Ageu": "Ag", "Zacarias": "Zc", "Malaquias": "Ml", "Mateus": "Mt", "Marcos": "Mc", "Lucas": "Lc", "João": "Jo", "Atos": "At",
    "Romanos": "Rm", "Coríntios": "Co", "Gálatas": "Gl", "Efésios": "Ef", "Filipenses": "Fp", "Colossenses": "Cl", "Tessalonicenses": "Ts",
    "Timóteo": "Tm", "Tito": "Tt", "Filemom": "Fm", "Hebreus": "Hb", "Tiago": "Tg", "Pedro": "Pe", "Judas": "Jd", "Apocalipse": "Ap"}
_livro = {ab: nome for nome, abs_ in LIVROS.items() for ab in [nome, *abs_.split()]}
_LIV = "|".join(sorted(map(re.escape, _livro), key=len, reverse=True))
NUMERADOS = {"Samuel", "Reis", "Crônicas", "Coríntios", "Tessalonicenses", "Timóteo", "Pedro", "João"}
_CARTAS = {"Coríntios", "Tessalonicenses", "Timóteo", "Pedro", "João"}

ABREV = [(r"Dr\.", "Doutor"), (r"Dra\.", "Doutora"), (r"Sr\.", "Senhor"), (r"Sra\.", "Senhora"), (r"Srta\.", "Senhorita"), (r"Prof\.", "Professor"),
         (r"Profa\.|Profª\.?", "Professora"), (r"Pr\.", "Pastor"), (r"Pra\.", "Pastora"), (r"Bp\.", "Bispo"), (r"Pe\.", "Padre"), (r"Av\.", "Avenida"),
         (r"[Ee]tc\.?", "etcétera"), (r"[Pp]\. ?ex\.", "por exemplo"), (r"[Nn]º|[Nn]\.º", "número"), (r"vs\.?", "versus"),
         (r"[Tt]el\.", "telefone"), (r"[Pp]ág\.", "página"), (r"[Aa]prox\.", "aproximadamente"), (r"a\. ?C\.", "antes de Cristo"),
         (r"d\. ?C\.", "depois de Cristo"), (r"Ltda\.?", "limitada"), (r"S/A|S\.A\.", "esse á")]
UNID = {"km/h": ("quilômetro por hora", "quilômetros por hora"), "km": ("quilômetro", "quilômetros"), "kg": ("quilo", "quilos"), "cm": ("centímetro", "centímetros"),
        "mm": ("milímetro", "milímetros"), "m²": ("metro quadrado", "metros quadrados"), "m": ("metro", "metros"), "ml": ("mililitro", "mililitros"),
        "GB": ("gigabyte", "gigabytes"), "MB": ("megabyte", "megabytes"), "g": ("grama", "gramas"), "min": ("minuto", "minutos"), "°C": ("grau Celsius", "graus Celsius")}
MOEDA = {"R$": ("real", "reais", "centavo", "centavos"), "US$": ("dólar", "dólares", "centavo", "centavos"), "$": ("dólar", "dólares", "centavo", "centavos"),
         "€": ("euro", "euros", "centavo", "centavos")}
LETRAS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "á bê cê dê é efe gê agá i jota cá ele eme ene ó pê quê erre esse tê u vê dáblio xis ípsilon zê".split()))
# siglas que o brasileiro lê como palavra; as outras, sem formar sílaba, são soletradas
PALAVRA = set("ONU NASA SUS AIDS OTAN UNESCO UNICEF ENEM SENAI SENAC SESC SESI PIX SAMU FIFA ANVISA IBAMA PETROBRAS OVNI LASER RADAR UFO COVID".split())
SOLETRA = set("CEO IA EUA OMS UTI USA UOL IOF IPI IPO ISO USB OAB".split())
DICIONARIO_PADRAO = {"TAC": "Taque", "FJU": "efe jota u", "WhatsApp": "uátsap", "CapCut": "quépcãt"}
# substantivos femininos comuns depois de número, para "duas pessoas" e não "dois pessoas"
FEM = r"(?:pessoas?|vezes|vez|horas?|semanas?|noites?|tardes?|manhãs|mulheres|mulher|crianças?|almas?|igrejas?|famílias?|vidas?|histórias?|coisas?|palavras?|" \
      r"partes?|frases?|cidades?|casas?|vagas?|parcelas?|empresas?|marcas?|dicas?|fases?|etapas?|formas?|páginas?|músicas?|fotos?|cenas?|jovens mulheres|" \
      r"amigas?|filhas?|irmãs?|garotas?|meninas?|moedas?|unidades?|toneladas?|milhas?|cartas?|provas?|respostas?|perguntas?|razões|razão|lições|lição|orações|oração|décadas?)"
NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"

PAUSAS = {"curta": 0.35, "": 0.8, "longa": 1.5, "dramática": 1.8, "dramatica": 1.8}
RE_PAUSA = re.compile(r"\[\s*pausa(?:\s+(curta|longa|dram[aá]tica|\d+(?:[.,]\d+)?)\s*s?)?\s*\]", re.I)


def pausa_seg(m):
    v = (m.group(1) or "").lower()
    return PAUSAS[v] if v in PAUSAS else min(10.0, float(v.replace(",", ".")))


def partir_pausas(texto):
    """'A. [pausa 1.5] B.' -> [('A.', 1.5), ('B.', 0)]"""
    saida, ini = [], 0
    for m in RE_PAUSA.finditer(texto):
        saida.append((texto[ini:m.start()].strip(), pausa_seg(m)))
        ini = m.end()
    saida.append((texto[ini:].strip(), 0.0))
    # pausa no começo ou pausas seguidas: soma na anterior
    limpa = []
    for t, p in saida:
        if t or not limpa:
            limpa.append([t, p])
        else:
            limpa[-1][1] += p
    return [tuple(x) for x in limpa]


def _hora(h, m):
    h, m = int(h), int(m or 0)
    if h == 0:
        base = "meia-noite"
    elif h == 12:
        base = "meio-dia"
    else:
        base = cardinal(h, True) + (" hora" if h == 1 else " horas")
    if not m:
        return base
    if m == 30 and h in (0, 12):
        return base + " e meia"
    if m < 10 and h not in (0, 12):                       # "oito horas e cinco minutos", mas "dezenove e trinta"
        return base + " e " + cardinal(m) + (" minuto" if m == 1 else " minutos")
    return base.removesuffix(" horas").removesuffix(" hora") + " e " + cardinal(m)


# antes de meio-dia e meia-noite o artigo muda: "às 12h" se lê "ao meio-dia"
_ART = {"às": ("ao", "à"), "as": ("o", "a"), "das": ("do", "da"), "pelas": ("pelo", "pela")}


def _hora_com_artigo(m):
    art, fala = m["art"], _hora(m["h"], m["m1"] or m["m2"])
    novo = _ART[art.lower()][0 if fala.startswith("meio") else 1] if art and int(m["h"]) in (0, 12) else art
    if not art:
        return fala
    return (novo.capitalize() if art[0].isupper() else novo) + " " + fala


def _ano(a):
    return cardinal(a if len(a) == 4 else ("20" if int(a) < 60 else "19") + a)


def _dia(d):
    return "primeiro" if int(d) == 1 else cardinal(d)


def _biblia(m):
    ordem, livro, cap, resto = m.group("o"), _livro[m.group("l")], m.group("c"), m.group("v")
    if ordem and livro not in NUMERADOS:
        return m.group(0)
    if not ordem and livro in NUMERADOS - {"João"}:
        return m.group(0)
    n = {"I": 1, "II": 2, "III": 3}.get(ordem) or (int(ordem) if ordem else 0)
    nome = (ordinal(n, livro in _CARTAS).capitalize() + " " if n else "") + livro
    fala = f"{nome} {cardinal(cap)}" if livro == "Salmo" else f"{nome}, capítulo {cardinal(cap)}"
    if resto:
        itens = re.split(r"\s*([-–,])\s*", resto)
        falado = cardinal(itens[0])
        for sep, v in zip(itens[1::2], itens[2::2]):
            falado += (" a " if sep in "-–" else " e ") + cardinal(v)
        fala += f", versículo{'s' if len(itens) > 1 else ''} {falado}"
    return fala


def _moeda(m):
    um, varios, cent, cents = MOEDA[m.group(1)]
    escala = m.group(3)
    if escala:
        return f"{decimal(m.group(2))} {escala} de {varios}"
    inteiro, _, frac = m.group(2).replace(".", "").partition(",")
    i, c = int(inteiro), int(frac.ljust(2, "0")[:2]) if frac else 0
    ps = [f"{cardinal(i)} {'de ' if i >= 10**6 and i % 10**6 == 0 else ''}{um if i == 1 else varios}"] if i or not c else []
    if c:
        ps.append(f"{cardinal(c)} {cent if c == 1 else cents}")
    return " e ".join(ps)


def _sigla(m, linha):
    s = m.group(0)
    if s in PALAVRA:
        return s
    if set(s) <= set(ROM) and s not in ("CD", "DC", "MC", "CC", "DM"):
        return s
    # palavra inteira em caixa alta por ênfase ("NUNCA desista") tem sílabas; sigla curta sem sílaba é soletrada
    silabas = re.fullmatch(r"(?:[BCDFGHJLMNPQRSTVXZ]{0,2}[AEIOU]{1,2}[LMNRSXZ]?)+", s)
    if s in SOLETRA or (not silabas and 2 <= len(s) <= 5):
        return " ".join(LETRAS[c] for c in s)
    return s


def preparar(texto, dicionario=None):
    mudancas = []

    def troca(padrao, f, regra, t, flags=0):
        def sub(m):
            novo = f(m) if callable(f) else f
            if novo != m.group(0):
                mudancas.append(dict(de=m.group(0).strip(), para=novo.strip(), regra=regra))
            return novo
        return re.sub(padrao, sub, t, flags=flags)

    # protege as marcações [pausa] e [tag] para que nada dentro delas mude
    guardado = []

    def guardar(m):
        guardado.append(m.group(0))
        return f"\uE000{chr(0xE100 + len(guardado) - 1)}\uE001"
    t = re.sub(r"\[[^\]\n]{1,80}\]", guardar, texto)
    t = t.replace("\u00a0", " ").replace("\u200b", "").replace("“", '"').replace("”", '"').replace("’", "'")

    for de, para in sorted((dicionario or {}).items(), key=lambda x: -len(x[0])):
        if de.strip():
            t = troca(rf"(?<!\w){re.escape(de)}(?!\w)", lambda m, p=para: p, "seu dicionário", t)
    t = troca(rf"(?<!\w)(?:(?P<o>[123]|I{{1,3}})[ªº]?\s*)?(?P<l>{_LIV})\.?\s+(?P<c>\d{{1,3}})(?:\s*[:.]\s*(?P<v>\d{{1,3}}(?:\s*[-–,]\s*\d{{1,3}}(?![\d:]))*))(?!\d)",
              _biblia, "referência bíblica", t)
    t = troca(rf"(?<!\w)(?:(?P<o>[123]|I{{1,3}})[ªº]?\s*)?(?P<l>Salmos?|Sl|Coríntios|Tessalonicenses|Timóteo|Mateus|Marcos|Lucas|Romanos|Isaías|Gênesis|Apocalipse|Provérbios|Hebreus|Efésios|Atos)\s+(?P<c>\d{{1,3}})(?P<v>)(?![\d:%]|\s*(?:anos|disse))",
              _biblia, "referência bíblica", t)
    t = troca(r"\b24/7\b", "vinte e quatro horas por dia, sete dias por semana", "expressão", t)
    t = troca(r"\b(0?[1-9]|[12]\d|3[01])/(0?[1-9]|1[0-2])/(\d{4}|\d{2})\b", lambda m: f"{_dia(m[1])} de {MESES[int(m[2])]} de {_ano(m[3])}", "data", t)
    t = troca(r"\b(0?[1-9]|[12]\d|3[01])/(0?[1-9]|1[0-2])\b(?!/)", lambda m: f"{_dia(m[1])} de {MESES[int(m[2])]}", "data", t)
    t = troca(rf"\b(?:0?1|1º)(?= de (?:{'|'.join(MESES[1:])})\b)", "primeiro", "data", t, re.I)
    t = troca(r"\b(?:(?P<art>[ÀàAa]s|[Dd]as|[Pp]elas)\s+)?(?P<h>[01]?\d|2[0-3])(?::(?P<m1>[0-5]\d)(?:h|hs)?|\s?h(?:s|rs?)?(?:\s?(?P<m2>[0-5]\d)(?:min)?)?)\b", _hora_com_artigo, "horário", t)
    t = troca(rf"(US\$|R\$|\$|€)\s?({NUM})(?:\s+(milh(?:ão|ões)|bilh(?:ão|ões)|trilh(?:ão|ões)|mil)\b)?",
              lambda m: _moeda(m) if m[3] != "mil" else f"{decimal(m[2])} mil {MOEDA[m[1]][1]}", "dinheiro", t)
    t = troca(rf"({NUM})\s?%", lambda m: decimal(m[1]) + " por cento", "porcentagem", t)
    t = troca(rf"({NUM})\s?({'|'.join(map(re.escape, UNID))})(?![\w²/])", lambda m: f"{decimal(m[1])} {UNID[m[2]][0 if m[1] in ('0', '1') else 1]}", "unidade", t)
    t = troca(r"\b(\d{1,3})\s?([ºª°])(?!\w|C)", lambda m: ordinal(m[1], m[2] == "ª"), "ordinal", t)
    t = troca(r"\b([Ss]éculos?|[Cc]apítulos?|[Vv]olumes?|[Pp]apa \w+|(?:João|Pio|Bento|Pedro|Luís|Henrique|Carlos|Leão|Dom \w+)(?: Paulo)?)\s+([IVXLCDM]+)\b",
              lambda m: f"{m[1]} " + (ordinal(romano(m[2])) if romano(m[2]) <= 10 and m[1][0] not in "cCvV" and "écul" not in m[1] or "écul" in m[1] and romano(m[2]) <= 10
                                       else cardinal(romano(m[2]))), "número romano", t)
    for p, f in ABREV:
        def abre(m, f=f):
            # abreviação no fim da frase: o ponto também encerra a frase
            fim = m.group(0).endswith(".") and re.match(r"\s*$|\s*\n", m.string[m.end():]) and f in ("etcétera", "antes de Cristo", "depois de Cristo", "limitada", "esse á")
            return f + ("." if fim else "")
        t = troca(rf"(?<!\w)(?:{p})(?!\w)", abre, "abreviação", t)
    t = troca(r"\b((?:19|20)\d\d)\s?[-–]\s?((?:19|20)\d\d)\b", lambda m: f"{cardinal(m[1])} a {cardinal(m[2])}", "intervalo", t)
    t = troca(r"\(?\b\d{2}\)?\s?9?\d{4}-\d{4}\b", lambda m: ", ".join(" ".join(UNI[int(c)] for c in g) for g in re.findall(r"\d+", m[0])), "telefone", t)
    t = troca(rf"(?<![\w,.])({NUM})(?=\s+(?:mil\s+)?{FEM}\b)", lambda m: decimal(m[1], True), "número", t, re.I)
    t = troca(rf"(?<![\w])-({NUM})(?![\w])", lambda m: "menos " + decimal(m[1]), "número", t)
    t = troca(rf"(?<![\w])({NUM})(?![\w])", lambda m: " ".join(UNI[int(c)] for c in m[1]) if len(m[1]) > 1 and m[1][0] == "0" and m[1].isdigit() else decimal(m[1]), "número", t)
    linhas = []
    for linha in t.split("\n"):
        letras = [c for c in linha if c.isalpha()]
        gritado = len(letras) > 12 and sum(c.isupper() for c in letras) / len(letras) > 0.7
        linhas.append(linha if gritado else troca(r"(?<![\w-])[A-Z]{2,}(?![\w])", lambda m, l=linha: _sigla(m, l), "sigla", linha))
    t = "\n".join(linhas)
    t = troca(r"\s*&\s*", " e ", "símbolo", t)
    t = troca(r"#(\w+)", lambda m: m[1], "símbolo", t)
    t = troca(r"@(\w[\w.]*\w)", lambda m: "arroba " + m[1].replace(".", " ponto ").replace("_", " "), "símbolo", t)
    # pontuação que os modelos leem mal
    t = re.sub(r"\s*[—–]\s*", ", ", t)
    t = re.sub(r"[*_`#]+", "", t)
    t = re.sub(r"\.{4,}|…", "...", t)
    t = re.sub(r"([!?])\1+", r"\1", t)
    t = re.sub(r",\s*([,.!?;:])", r"\1", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\s+([,.!?;:])", r"\1", t).strip()
    t = re.sub("\uE000(.)\uE001", lambda m: guardado[ord(m[1]) - 0xE100], t)
    if t and t[-1].isalnum():
        t += "."  # sem ponto final os modelos cortam ou arrastam a última palavra
    avisos = [f"Confira a leitura de “{s}”." for s in dict.fromkeys(re.findall(r"\b[A-Z]{3,}\b", t)) if s not in PALAVRA and not t.isupper()][:6]
    return dict(original=texto, preparado=t, mudancas=mudancas, avisos=avisos)
