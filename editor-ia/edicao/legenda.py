"""Legenda (ASS/libass): fala normal + destaques nas viradas de chave.

Padrão de gosto (de todos os clientes aprovados): branca, SEM contorno, sem amarelo, só sombra suave;
destaque em 2 linhas coladas com pesos contrastantes (Light pequena em cima, ExtraBold grande embaixo),
entrando do desfoque e assentando. Enquanto o destaque está na tela, a legenda normal some.
"""
import os

from .util import ASSETS


def _t(s):
    s = max(0, s)
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def _limpa(w, correcoes):
    base = w.strip()
    chave = base.lower().strip(".,!?;:")
    if chave in correcoes:
        return base.replace(base.strip(".,!?;:"), correcoes[chave])
    return base


def blocos(mapa, max_palavras, max_chars, correcoes):
    """Agrupa palavras em legendas: quebra em pontuação, pausa > 0,4 s, ou limite de palavras/caracteres."""
    out, cur = [], []
    for k, w in enumerate(mapa):
        txt = _limpa(w["w"], correcoes)
        if cur and (len(cur) >= max_palavras or len(" ".join(c[0] for c in cur + [(txt,)])) > max_chars
                    or w["ini"] - cur[-1][2] > 0.4):
            out.append(cur)
            cur = []
        cur.append((txt, w["ini"], w["fim"]))
        if txt[-1:] in ".?!," and len(cur) >= 2:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    res = []
    for i, b in enumerate(out):
        fim = b[-1][2] + 0.25
        if i + 1 < len(out):
            fim = min(fim, out[i + 1][0][1])
        res.append({"txt": " ".join(x[0] for x in b).strip(" ,"), "ini": b[0][1], "fim": fim})
    return res


LETRA_CIMA, PAUSA, LETRA_BAIXO = 0.045, 0.15, 0.06


def _datilo(txt, t0, passo, sombra=False):
    """Letra a letra no ritmo da máquina de escrever: aparece, vem desfocada e assenta nítida."""
    out, k = [], 0
    for c in txt:
        if c == " ":
            out.append(" ")
            continue
        a = round((t0 + k * passo) * 1000)
        k += 1
        if sombra:
            out.append(f"{{\\alpha&HFF&\\t({a},{a + 60},\\alpha&H50&)}}{c}")
        else:
            out.append(f"{{\\alpha&HFF&\\blur6\\t({a},{a + 50},\\alpha&H00&)\\t({a},{a + 260},\\blur0.5)}}{c}")
    return "".join(out)


def teclas(destaques):
    """Instantes de cada letra dos destaques (a trilha põe uma tecla de máquina de escrever, bem baixinho)."""
    out = []
    for d in destaques:
        linhas = d["linhas"] if len(d["linhas"]) > 1 else ["", d["linhas"][0]]
        c, b = linhas[0].replace(" ", ""), linhas[1].replace(" ", "")
        out += [(d["ini"] + k * LETRA_CIMA, "dcima") for k in range(len(c))]
        tb = d["ini"] + (len(c) * LETRA_CIMA + PAUSA if c else 0)
        out += [(tb + k * LETRA_BAIXO, "dbaixo") for k in range(len(b))]
    return out


def gerar(mapa, destaques, W, H, saida, cfg, correcoes=None, titulos=()):
    correcoes = {k.lower(): v for k, v in (correcoes or {}).items()}
    vertical = H > W
    tam = round((W if vertical else H) * (0.052 if vertical else 0.050))
    y_leg = round(H * (0.70 if vertical else 0.90))
    sombra = "&H70000000"
    fontes = os.path.join(ASSETS, "fontes")
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fala,Montserrat Bold,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,{sombra},0,0,0,0,100,100,-0.5,0,1,0,2,2,60,60,{H - y_leg},1
Style: DestCima,Cutive,{round(tam * 1.0)},&H00D3E5EC,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{round(tam * 0.16)},0,1,0,0,2,60,60,0,1
Style: DestBaixo,Cutive,{round(tam * 2.1)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{round(tam * 0.06)},0,1,0,0,8,60,60,0,1
Style: Sombra,Cutive,{round(tam * 2.1)},&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,60,60,0,1
Style: Nome,Cutive,{round(tam * 1.9)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{round(tam * 0.3)},0,1,0,0,1,0,0,0,1
Style: Data,Cutive,{round(tam * 0.95)},&H00D3E5EC,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{round(tam * 0.2)},0,1,0,0,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    janelas = [(d["ini"], d["fim"]) for d in destaques]
    # legenda sempre visível: só as palavras DENTRO do destaque saem (antes cortava o bloco inteiro e sobrava fala sem
    # legenda). Os trechos fora dos destaques viram blocos próprios, que nunca atravessam uma janela.
    trechos, cur = [], []
    for w in mapa:
        meio = (w["ini"] + w["fim"]) / 2
        dentro = any(i - 0.05 <= meio <= f + 0.05 for i, f in janelas)
        if dentro or (cur and any(cur[-1]["fim"] <= i <= w["ini"] for i, f in janelas)):
            if cur:
                trechos.append(cur)
            cur = []
        if not dentro:
            cur.append(w)
    if cur:
        trechos.append(cur)
    todos = [b for tr in trechos for b in blocos(tr, cfg["max_palavras"], cfg["max_chars"], correcoes)]
    if not cfg.get("fala", True):   # testemunho: sem legenda de baixo, o texto vem nos destaques (pedido do cliente)
        todos = []
    for b in todos:
        for i, f in janelas:     # nunca invade o destaque
            if b["ini"] < i < b["fim"]:
                b["fim"] = i
            if b["ini"] < f < b["fim"] and b["ini"] >= i:
                b["ini"] = f
        if b["fim"] - b["ini"] < 0.2:
            continue
        ev.append(f"Dialogue: 0,{_t(b['ini'])},{_t(b['fim'])},Fala,,0,0,0,,{{\\blur0.6\\fad(80,60)}}{b['txt']}")
    cx = W // 2
    for d in ([] if cfg.get("destaque_3d", True) else destaques):   # (destaque 3D vai no render; aqui só a versão chapada)
        # destaque = texto de cinema (máquina de escrever), a linha pequena COLADA sobre a grande
        cima, baixo = (d["linhas"] + [""])[:2] if len(d["linhas"]) > 1 else ["", d["linhas"][0]]
        cima, baixo = cima.upper(), baixo.upper()
        sb = round(tam * 2.1)
        while sb * 0.8 * len(baixo) > W * 0.82 and sb > tam:
            sb = round(sb * 0.94)
        sc = round(sb * 0.48)
        y_top = round(H * (0.60 if vertical else 0.66))              # topo da caixa da linha grande
        y_c = y_top + round(0.21 * sb - 0.07 * sb + 0.24 * sc)       # base da pequena logo acima das maiúsculas (respiro curto)
        t0, tb = 0.0, (len(cima.replace(" ", "")) * LETRA_CIMA + PAUSA) if cima else 0.0
        fim = d["fim"] - d["ini"]
        dur_b = len(baixo.replace(" ", "")) * LETRA_BAIXO
        # faixa escura macia atrás do bloco (leitura em qualquer fundo, como legenda de cinema)
        lw, y0, y1 = round(min(W * 0.9, sb * 0.8 * len(baixo) + W * 0.12)), y_top - round(sc * 1.6), y_top + round(sb * 1.45)
        ev.append(f"Dialogue: 0,{_t(d['ini'])},{_t(d['fim'])},Sombra,,0,0,0,,{{\\an7\\pos({cx - lw // 2},{y0})\\1c&H000000&"
                  f"\\alpha&H60&\\blur{round(sb * 0.55)}\\fad(250,300)\\p1}}m 0 0 l {lw} 0 {lw} {y1 - y0} 0 {y1 - y0}{{\\p0}}")
        # sombra larga e macia atrás das duas linhas (profundidade sem contorno)
        ev.append(f"Dialogue: 1,{_t(d['ini'] + tb)},{_t(d['fim'])},Sombra,,0,0,0,,{{\\an8\\pos({cx + 3},{y_top + 8})\\fs{sb}"
                  f"\\alpha&HFF&\\t(0,{round(dur_b * 1000) + 300},\\alpha&H70&)\\blur{round(sb * 0.16)}\\fad(0,250)}}{baixo}")
        ev.append(f"Dialogue: 2,{_t(d['ini'] + tb)},{_t(d['fim'])},DestBaixo,,0,0,0,,{{\\an8\\pos({cx},{y_top})\\fs{sb}\\fad(0,250)}}"
                  + _datilo(baixo, 0.0, LETRA_BAIXO))
        if cima:
            ev.append(f"Dialogue: 3,{_t(d['ini'])},{_t(d['fim'])},DestCima,,0,0,0,,{{\\an2\\pos({cx + 2},{y_c + 4})\\fs{sc}"
                      f"\\1c&H000000&\\alpha&H50&\\blur{max(3, round(sc * 0.12))}\\fad(0,250)}}" + _datilo(cima, 0.0, LETRA_CIMA, sombra=True))
            ev.append(f"Dialogue: 4,{_t(d['ini'])},{_t(d['fim'])},DestCima,,0,0,0,,{{\\an2\\pos({cx},{y_c})\\fs{sc}\\fad(0,250)}}"
                      + _datilo(cima, 0.0, LETRA_CIMA))
    for tt in titulos:   # nome e idade: datilografados no canto, discretos (documentário)
        x = round(W * 0.06)
        if tt["tipo"] == "nome":
            ev.append(f"Dialogue: 2,{_t(tt['ini'])},{_t(tt['fim'])},Nome,,0,0,0,,{{\\pos({x},{round(H * 0.86)})\\fad(0,500)"
                      f"\\shad0\\bord{max(2, round(H * 0.004))}\\3c&H000000&\\3a&H70&\\blur{max(6, round(H * 0.008))}}}" + _datilo(tt["texto"].upper(), 0.0, 0.07))
        else:
            ev.append(f"Dialogue: 2,{_t(tt['ini'])},{_t(tt['fim'])},Data,,0,0,0,,{{\\pos({x + 4},{round(H * 0.915)})\\fad(0,500)\\bord{max(2, round(H * 0.004))}\\3c&H000000&\\3a&H60&\\blur{max(5, round(H * 0.007))}}}"
                      + _datilo(tt["texto"].upper(), 0.0, 0.07))
    with open(saida, "w") as f:
        f.write(cab + "\n".join(ev) + "\n")
    # libass acha as fontes pela pasta (fontsdir)
    return f"{saida}:fontsdir={fontes}"
