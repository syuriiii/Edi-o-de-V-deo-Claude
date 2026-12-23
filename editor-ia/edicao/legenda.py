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
Style: DestCima,Apple Garamond,{round(tam * 1.45)},&H00FFE0EA,&H00FFFFFF,&H00000000,{sombra},-1,-1,0,0,100,100,0,0,1,0,2,5,60,60,0,1
Style: Nome,Montserrat ExtraBold,{round(H * 0.16)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,4,0,0,0,1
Style: Data,Montserrat Light,{round(tam * 1.5)},&H00FFFFFF,&H00FFFFFF,&H00000000,{sombra},0,0,0,0,100,100,1,0,1,0,2,1,0,0,0,1
Style: DestBaixo,Creato Display ExtraBold,{round(tam * 2.6)},&H00FFFFFF,&H00FFFFFF,&H00000000,{sombra},0,0,0,0,100,100,0,0,1,0,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    janelas = [(d["ini"], d["fim"]) for d in destaques]
    for b in blocos(mapa, cfg["max_palavras"], cfg["max_chars"], correcoes):
        if any(b["ini"] < f and b["fim"] > i for i, f in janelas):
            continue  # fala normal some durante o destaque
        ev.append(f"Dialogue: 0,{_t(b['ini'])},{_t(b['fim'])},Fala,,0,0,0,,{{\\blur0.6\\fad(80,60)}}{b['txt']}")
    cx, cy = W // 2, round(H * (0.62 if vertical else 0.74))
    for d in destaques:
        cima, baixo = d["linhas"]
        g = round(tam * 1.45 * 0.42 + tam * 2.6 * 0.36)  # linhas coladas (mesma linguagem da cartela)
        ev.append(f"Dialogue: 1,{_t(d['ini'])},{_t(d['fim'])},DestCima,,0,0,0,,"
                  f"{{\\pos({cx},{cy - g})\\fad(180,220)\\blur6\\t(0,260,\\blur0.6)\\fscx92\\fscy92\\t(0,300,\\fscx100\\fscy100)}}{cima}")
        ev.append(f"Dialogue: 1,{_t(d['ini'] + 0.12)},{_t(d['fim'])},DestBaixo,,0,0,0,,"
                  f"{{\\pos({cx},{cy + 4})\\fad(120,220)\\blur10\\t(0,220,\\blur0.8)\\fscx135\\fscy135"
                  f"\\t(0,240,0.6,\\fscx97\\fscy97)\\t(240,420,\\fscx100\\fscy100)}}{baixo.upper()}")
    for tt in titulos:
        if tt["tipo"] == "nome":   # nome grande e translúcido "atrás" da cena, deslizando devagar (referência)
            y = round(H * 0.52)
            ev.append(f"Dialogue: 2,{_t(tt['ini'])},{_t(tt['fim'])},Nome,,0,0,0,,{{\\move({round(W*0.06)},{y},{round(W*0.03)},{y})"
                      f"\\alpha&H90&\\fad(600,600)\\blur2}}{tt['texto'].upper()}")
        else:                      # ano / lugar: branco fino no canto inferior esquerdo
            ev.append(f"Dialogue: 2,{_t(tt['ini'])},{_t(tt['fim'])},Data,,0,0,0,,{{\\pos({round(W*0.045)},{round(H*0.93)})"
                      f"\\fad(400,400)}}{tt['texto']}")
    with open(saida, "w") as f:
        f.write(cab + "\n".join(ev) + "\n")
    # libass acha as fontes pela pasta (fontsdir)
    return f"{saida}:fontsdir={fontes}"
