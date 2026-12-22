#!/usr/bin/env python3
"""Aplica a identidade visual RB num vídeo JÁ DECUPADO (9:16):
  - logo fixa (centro inferior)
  - legenda de fala normal (Montserrat Light, uma linha, baixo)
  - legendas de DESTAQUE (Montserrat ExtraBold, 2 linhas coladas, diagramadas)
  - trilha sonora opcional com ducking

Uso:
  python3 legendar.py final/video.mp4 --transcricao trabalho/final.json \
      --destaques trabalho/destaques.json --logo assets/logo.png \
      --saida final/video_rb.mp4 [--musica trilha.mp3] [--so-frames 2.5,8,13]

destaques.json:
{
  "correcoes": {"dessa black": "nessa black", "agente": "agende"},   # aplicadas na legenda normal
  "destaques": [
    {"de": 2.04, "ate": 4.30, "layout": "pequena_grande",
     "linhas": ["nos descontos que liberamos", "NESSA BLACK"]},
    {"de": 7.58, "ate": 9.80, "layout": "pequena_grande",
     "linhas": ["você ainda ganha", "UM ENVELOPE", "PREMIADO"]},
    {"de": 12.56, "ate": 13.90, "layout": "grande_pequena",
     "linhas": ["essa é", "A ÚLTIMA SEMANA"]},
    {"de": 17.08, "ate": 18.44, "layout": "grande_direita",
     "linhas": ["e agende", "o seu horário"], "centro_y": 1130}
  ]
}
Layouts (ver MANUAL.md §4):
  pequena_grande : linha 1 pequena (minúscula) + 1–2 linhas GRANDES (MAIÚSCULAS)
  grande_pequena : linha 1 GIGANTE (minúscula) + linha 2 pequena (MAIÚSCULAS), mesma largura
  grande_direita : linha 1 GIGANTE (minúscula) + linha 2 pequena alinhada à direita
"""
import argparse
import json
import os
import re
import subprocess
import tempfile

from PIL import ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "..", "fontes")
F_LIGHT = os.path.join(FONTES, "Montserrat-Light.ttf")
F_XBOLD = os.path.join(FONTES, "Montserrat-ExtraBold.ttf")

W, H = 1080, 1920
# ---- especificação medida no vídeo de referência (convertida para 1080x1920) ----
LOGO_LARGURA = 152          # px  (14% da largura)
LOGO_TOPO = 1667            # px  (86,8% da altura) -> base em ~1796
NORMAL_TAM = 51             # px (tamanho tipográfico Montserrat Light)
NORMAL_BASE = 1517          # px  linha de base da legenda normal (79% da altura)
NORMAL_MAX_CHARS = 24       # máx. caracteres por bloco de legenda normal
DEST_LARGURA = 820          # px  largura alvo do bloco de destaque (76% da tela)
DEST_CENTRO_Y = 1230        # px  centro vertical padrão do bloco (63% da altura)
DEST_FUNDO_MAX = 1380       # px  o bloco nunca desce abaixo disso (fica acima da legenda normal)
DEST_GAP_PX = 12            # px entre a tinta de uma linha e a próxima (bem colado)
PEQ_MIN, PEQ_MAX = 50, 76   # px  faixa de tamanho da linha pequena
GRANDE_MAX = 230            # px  teto da linha gigante
# libass mede o Fontsize pela altura winAscent+winDescent da Montserrat (calibrado: 1 em = Fontsize/1.395)
ASS_FATOR = 1.395
# sombra difusa atrás de legendas e logo (legibilidade em fundo claro)
SOMBRA_FORCA = 0.70          # opacidade da sombra
SOMBRA_RAIO = 10             # px de desfoque

_fcache = {}


def fonte(path, size):
    k = (path, int(size))
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(path, int(size))
    return _fcache[k]


def medir(texto, path, size):
    """bbox de tinta (x0, y0_rel_base, x1, y1_rel_base) usando âncora na linha de base."""
    return fonte(path, size).getbbox(texto, anchor="ls")


def largura(texto, path, size):
    b = medir(texto, path, size)
    return b[2] - b[0]


def tamanho_para_largura(texto, path, alvo, teto=999, piso=1):
    s = 100 * alvo / max(1, largura(texto, path, 100))
    return max(piso, min(teto, s))


# ------------------------------------------------------------------ layout dos destaques
def diagramar(d):
    """Devolve lista de linhas: {txt, size, x_centro|x_dir, base_y}."""
    L = d["linhas"]
    lay = d.get("layout", "pequena_grande")
    linhas = []
    if lay == "pequena_grande":
        peq, grandes = L[0], L[1:]
        sg = min(tamanho_para_largura(g, F_XBOLD, DEST_LARGURA, 130) for g in grandes)
        sp = min(PEQ_MAX, max(PEQ_MIN, sg * 0.55))
        # se a pequena for longa, ela pode ocupar até a largura das grandes (fica "justificada")
        larg_g = max(largura(g, F_XBOLD, sg) for g in grandes)
        if largura(peq, F_XBOLD, sp) > larg_g:
            sp = tamanho_para_largura(peq, F_XBOLD, larg_g, PEQ_MAX, 40)
        linhas = [(peq, sp, "c")] + [(g, sg, "c") for g in grandes]
    elif lay == "grande_pequena":
        sg = tamanho_para_largura(L[0], F_XBOLD, DEST_LARGURA * 0.93, GRANDE_MAX)
        larg = largura(L[0], F_XBOLD, sg)
        sp = tamanho_para_largura(L[1], F_XBOLD, larg * 1.04, 80, PEQ_MIN)
        linhas = [(L[0], sg, "c"), (L[1], sp, "c")]
    elif lay == "grande_direita":
        sg = tamanho_para_largura(L[0], F_XBOLD, DEST_LARGURA * 0.88, GRANDE_MAX)
        sp = min(PEQ_MAX, max(PEQ_MIN, sg * 0.37))
        linhas = [(L[0], sg, "c"), (L[1], sp, "r")]
    else:
        raise SystemExit(f"layout desconhecido: {lay}")

    # empilha pelas caixas de tinta reais: linhas "bem juntinhas"
    # regra: do ponto mais baixo da linha de cima (com descendentes) até o topo das
    # maiúsculas/ascendentes da de baixo (acentos ignorados) = DEST_GAP_PX.
    # no layout grande_direita a linha pequena encaixa logo abaixo da linha de base da grande.
    sem_acento = str.maketrans("ÚÉÁÃÂÀÇÓÔÕÍÊúéáãâàóôõíê", "UEAAAACOOOIEueaaaaoooie")
    blocos, y = [], 0.0
    for i, (t, s, al) in enumerate(linhas):
        b = medir(t, F_XBOLD, s)
        topo = medir(t.translate(sem_acento), F_XBOLD, s)[1]
        if i == 0:
            base = -topo
        elif lay == "grande_direita":
            base = blocos[-1]["base"] + 0.06 * blocos[-1]["size"] - topo
        else:
            base = y + DEST_GAP_PX - topo
        blocos.append({"txt": t, "size": s, "al": al, "base": base, "x0": b[0], "x1": b[2]})
        y = base + b[3]  # fundo da tinta (inclui descendentes)
    altura = y
    cy = d.get("centro_y", DEST_CENTRO_Y)
    off = cy - altura / 2
    if off + altura > DEST_FUNDO_MAX:
        off = DEST_FUNDO_MAX - altura
    larg_bloco = max(b["x1"] - b["x0"] for b in blocos)
    x_dir = W / 2 + larg_bloco / 2
    for b in blocos:
        b["base"] += off
        b["x"] = W / 2 if b["al"] == "c" else x_dir
    return blocos


# ------------------------------------------------------------------ ASS
def ass_ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_tam(path, px):
    """libass dimensiona pela altura asc+desc; converte tamanho tipográfico (em) -> Fontsize ASS."""
    return px * ASS_FATOR


def palavras_normais(trans, destaques, corr):
    ws = trans["palavras"]
    # correções de UMA palavra (ex.: "pra" -> "para") valem palavra a palavra, antes de quebrar os blocos
    um = {k.lower(): v for k, v in corr.items() if " " not in k.strip()}
    corr = {k: v for k, v in corr.items() if " " in k.strip()}
    if um:
        ws2 = []
        for w in ws:
            m = re.match(r"^(\W*)(.*?)(\W*)$", w["w"].strip())
            pre, nucleo, pos = m.groups()
            if nucleo.lower() in um:
                rep = um[nucleo.lower()]
                if nucleo[:1].isupper():
                    rep = rep[:1].upper() + rep[1:]
                w = dict(w, w=pre + rep + pos)
            ws2.append(w)
        ws = ws2
    fora = [w for w in ws if not any(d["de"] - 0.05 <= (w["ini"] + w["fim"]) / 2 <= d["ate"] + 0.05 for d in destaques)]
    # 1) frases: quebra em pontuação final, vírgula (se já tem >=10 caracteres), pausa > 0,5 s
    #    ou quando um destaque fica no meio
    frases, g = [], []
    for w in fora:
        if g:
            atual = " ".join(x["w"].strip() for x in g)
            ult = g[-1]["w"].strip()[-1:]
            if (w["ini"] - g[-1]["fim"] > 0.5 or ult in ".?!"
                    or (ult in ",;:" and len(atual) >= 10)
                    or any(g[-1]["fim"] <= d["de"] <= w["ini"] for d in destaques)):
                frases.append(g)
                g = []
        g.append(w)
    if g:
        frases.append(g)
    # 2) cada frase vira blocos equilibrados de até NORMAL_MAX_CHARS (nada de palavra órfã sozinha)
    grupos = []
    for f in frases:
        total = len(" ".join(x["w"].strip() for x in f))
        n = max(1, -(-total // NORMAL_MAX_CHARS))
        if n == 1:
            grupos.append(f)
            continue
        alvo, bloco, acum = total / n, [], 0
        for w in f:
            t = len(w["w"].strip()) + 1
            if bloco and acum + t / 2 > alvo and len(grupos) < 10 ** 6 and sum(1 for _ in bloco) >= 1 \
                    and acum >= alvo * 0.6:
                grupos.append(bloco)
                bloco, acum = [], 0
            bloco.append(w)
            acum += t
        if bloco:
            if len(bloco) == 1 and grupos and len(" ".join(x["w"].strip() for x in grupos[-1] + bloco)) <= NORMAL_MAX_CHARS + 4:
                grupos[-1] += bloco
            else:
                grupos.append(bloco)
    out = []
    for k, g in enumerate(grupos):
        txt = " ".join(x["w"].strip() for x in g)
        for a, b in corr.items():
            txt = re.sub(rf"\b{re.escape(a)}\b", b, txt, flags=re.I)
        ini = g[0]["ini"]
        fim = g[-1]["fim"] + 0.25
        if k + 1 < len(grupos):
            fim = min(fim, grupos[k + 1][0]["ini"])
        for d in destaques:  # nunca coexistir com destaque
            if ini < d["de"] < fim:
                fim = d["de"]
        out.append((ini, fim, txt))
    return out


def gerar_ass(trans, D, caminho, animacao):
    destaques = D.get("destaques", [])
    corr = D.get("correcoes", {})
    nt = ass_tam(F_LIGHT, NORMAL_TAM)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Normal,Montserrat Light,{nt:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,0,0,1,0,1.5,1,0,0,0,1
Style: Dest,Montserrat ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,1,0,2.5,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for ini, fim, txt in palavras_normais(trans, destaques, corr):
        ev.append(f"Dialogue: 0,{ass_ts(ini)},{ass_ts(fim)},Normal,,0,0,0,,"
                  f"{{\\an2\\pos({W / 2:.1f},{NORMAL_BASE + _desc(F_LIGHT, NORMAL_TAM):.1f})\\fad(60,60)}}{txt}")
    for k, d in enumerate(destaques):
        # regra da cliente: a frase pequena do destaque começa com letra MAIÚSCULA ("Especialmente para")
        if d.get("linhas") and d["linhas"][0][:1].islower():
            d["linhas"][0] = d["linhas"][0][:1].upper() + d["linhas"][0][1:]
        preset = d.get("animacao") or (animacao if animacao != "auto" else _auto(k, len(destaques)))
        d["_preset"] = preset
        ev += eventos_destaque(d, diagramar(d), preset, trans)
    open(caminho, "w").write(head + "\n".join(ev) + "\n")


def _desc(path, px):
    """\\an1 ancora no fundo da caixa (descendente); converte linha de base -> fundo da caixa."""
    return 0.28 * px  # calibrado no libass: fundo da caixa fica 0,28 em abaixo da linha de base


# ------------------------------------------------------------------ animações dos destaques
PRESETS = ["impacto", "blur", "palavra", "mascara", "referencia", "pop", "nenhuma"]


def _auto(k, n):
    """Sequência padrão: MÁSCARA em todos os destaques (aprovado pela cliente no vídeo da reserva).
    O 'impacto' saiu do automático: no celular a entrada a 165% com blur e tremida parecia bug
    (rastro duplicado nas letras). Continua disponível pedindo "animacao": "impacto" no destaque."""
    return "mascara"


def _saida(dur, estica=True):
    """Saída padrão (do vídeo de referência): borrão horizontal + some em 240 ms."""
    est = "\\fscx122" if estica else ""
    return f"\\t({dur - 240},{dur},0.7,\\blur16{est}\\alpha&HFF&)"


def _palavras_com_tempo(d, linhas, trans, ini_ev):
    """Tempo (ms desde o início do evento) em que cada palavra do destaque é falada."""
    faladas = [w for w in trans["palavras"] if d["de"] - 0.05 <= w["ini"] <= d["ate"]]
    todas = [p for b in linhas for p in b["txt"].split()]
    out, n_f = [], max(1, len(faladas))
    for j, _ in enumerate(todas):
        w = faladas[min(n_f - 1, round(j * n_f / max(1, len(todas))))] if faladas else None
        out.append(int(((w["ini"] if w else d["de"]) - ini_ev) * 1000))
    return out


def eventos_destaque(d, linhas, preset, trans):
    ini, fim = d["de"] - 0.03, d["ate"] + 0.12
    dur = int((fim - ini) * 1000)
    T = f"Dialogue: {{L}},{ass_ts(ini)},{ass_ts(fim)},Dest,,0,0,0,,"
    tempos = _palavras_com_tempo(d, linhas, trans, ini) if preset == "palavra" else []
    ev, pidx = [], 0
    n = len(linhas)
    maior = max(range(n), key=lambda i: linhas[i]["size"])
    for i, b in enumerate(linhas):
        s = b["size"]
        an = 2 if b["al"] == "c" else 3
        y = b["base"] + _desc(F_XBOLD, s)
        pos = f"\\an{an}\\pos({b['x']:.1f},{y:.1f})\\fs{ass_tam(F_XBOLD, s):.1f}"
        txt = b["txt"]
        palavras = txt.split()
        if preset == "impacto":
            # linhas de apoio deslizam e desfocam; a linha MAIOR "bate": 160% + blur -> 94% -> 100%,
            # com tremida de rotação, brilho (glow) que explode e some, e respiração lenta 100->103%
            if i != maior:
                t0 = 0 if i < maior else 260
                ev.append(T.replace("{L}", "2") + "{" + pos.replace("\\pos", "\\move").replace(
                    f"{y:.1f})", f"{y - 28 if i < maior else y + 28:.1f},{b['x']:.1f},{y:.1f},{t0},{t0 + 260})") +
                    f"\\alpha&HFF&\\blur12\\t({t0},{t0 + 260},0.5,\\alpha&H00&\\blur0)" + _saida(dur) + "}" + txt)
            else:
                h = 150
                ev.append(T.replace("{L}", "3") + "{" + pos +
                          f"\\alpha&HFF&\\fscx165\\fscy165\\blur22\\frz-3"
                          f"\\t({h},{h + 130},0.6,\\alpha&H00&\\fscx94\\fscy94\\blur0\\frz1.5)"
                          f"\\t({h + 130},{h + 260},\\fscx100\\fscy100\\frz0)"
                          f"\\t({h + 260},{dur - 240},\\fscx103\\fscy103)" + _saida(dur) + "}" + txt)
                # glow: cópia só com borda branca bem desfocada, acende no impacto e apaga
                ev.append(T.replace("{L}", "1") + "{" + pos +
                          f"\\1a&HFF&\\4a&HFF&\\3c&HFFFFFF&\\bord18\\blur30\\3a&HFF&\\fscx94\\fscy94"
                          f"\\t({h + 100},{h + 160},\\3a&H28&)\\t({h + 160},{h + 650},\\3a&HFF&\\fscx112\\fscy112)}}" + txt)
        elif preset == "blur":
            # "blur reveal": palavra por palavra sai do desfoque, com tracking fechando (letras se aproximam)
            partes = []
            for j, p in enumerate(palavras):
                t0 = i * 120 + j * 70
                partes.append(f"{{\\alpha&HFF&\\blur24\\t({t0},{t0 + 300},0.6,\\alpha&H00&\\blur0)"
                              f"\\t({dur - 240},{dur},\\alpha&HFF&\\blur16)}}{p}")
            ev.append(T.replace("{L}", "2") + "{" + pos + f"\\fsp{s * 0.12:.1f}\\t(0,520,0.5,\\fsp0)"
                      f"\\t({dur - 240},{dur},\\fscx122)}}" + " ".join(partes))
        elif preset == "palavra":
            # cada palavra aparece NO MOMENTO em que é falada: pop 125% -> 100% saindo do blur
            partes = []
            for p in palavras:
                t0 = max(0, tempos[pidx]) if tempos else 0
                pidx += 1
                partes.append(f"{{\\alpha&HFF&\\blur14\\t({t0},{t0 + 160},0.5,\\alpha&H00&\\blur0)"
                              f"\\t({dur - 240},{dur},\\alpha&HFF&\\blur16)}}{p}")
            ev.append(T.replace("{L}", "2") + "{" + pos + f"\\t({dur - 240},{dur},\\fscx122)}}" + " ".join(partes))
        elif preset == "mascara":
            # máscara: cada linha sobe "de trás" de uma linha invisível (clip), em cascata; sai descendo
            topo = b["base"] - s * 1.15
            base_clip = b["base"] + s * 0.30
            t0 = i * 110
            clip = f"\\clip(0,{topo:.0f},{W},{base_clip:.0f})"
            ev.append(T.replace("{L}", "2") + "{" + pos.replace("\\pos", "\\move").replace(
                f"{y:.1f})", f"{y + s * 1.2:.1f},{b['x']:.1f},{y:.1f},{t0},{t0 + 380})") + clip +
                f"\\blur4\\t({t0},{t0 + 300},\\blur0)\\t({dur - 220},{dur},\\alpha&HFF&\\blur10)}}" + txt)
        elif preset == "referencia":
            ev.append(T.replace("{L}", "2") + "{" + pos + f"\\alpha&HFF&\\blur10\\t(0,140,\\alpha&H00&\\blur0)"
                      + _saida(dur) + "}" + txt)
        elif preset == "pop":
            t0 = i * 80
            ev.append(T.replace("{L}", "2") + "{" + pos + f"\\alpha&HFF&\\fscx120\\fscy120"
                      f"\\t({t0},{t0 + 170},0.5,\\alpha&H00&\\fscx96\\fscy96)\\t({t0 + 170},{t0 + 260},\\fscx100\\fscy100)"
                      + _saida(dur) + "}" + txt)
        else:
            ev.append(T.replace("{L}", "2") + "{" + pos + "}" + txt)
    return ev


def zoom_impacto(destaques, intensidade=0.07, tau=0.13):
    """Expressão ffmpeg: soco de zoom no VÍDEO no instante em que o destaque 'impacto' bate."""
    termos = [f"gte(t,{d['de'] + 0.12:.3f})*{intensidade}*exp(-(t-{d['de'] + 0.12:.3f})/{tau})"
              for d in destaques if d.get("_preset") == "impacto"]
    return "1+" + "+".join(termos) if termos else None


# ------------------------------------------------------------------ efeitos sonoros
# preset de animação -> (efeito, ms depois do início do destaque em que o PICO do som deve cair, ganho extra dB)
SFX_PRESET = {
    "impacto": ("impacto", 280, 0),     # pico no instante em que a linha grande "bate" (165% -> 94%)
    "blur": ("whoosh", 200, -2),
    "mascara": ("whoosh", 400, -2),   # sobe junto com as linhas, pico quando o texto assenta (~400 ms)
    "pop": ("pop", 120, 0),
    "referencia": ("whoosh", 120, -4),
}


def _pico(path):
    """segundo em que o efeito atinge o pico (para sincronizar o 'hit' com a animação)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                       capture_output=True).stdout
    import numpy as np
    x = np.abs(np.frombuffer(r, np.int16).astype(float))
    if not len(x):
        return 0.0
    n = len(x) // 80
    env = x[:n * 80].reshape(n, 80).mean(1)
    return float(env.argmax() * 80 / 8000)


def plano_sfx(destaques, pasta, transicoes, base_db, trans):
    if not pasta:
        return []
    achar = lambda nome: next((os.path.join(pasta, f) for f in sorted(os.listdir(pasta))  # noqa: E731
                               if os.path.splitext(f)[0] == nome), None)
    picos, plano = {}, []

    def por(nome, t_pico, db):
        f = achar(nome)
        if not f:
            return
        if f not in picos:
            picos[f] = _pico(f)
        plano.append((f, t_pico - picos[f], base_db + db))

    for d in destaques:
        p = d.get("_preset", "referencia")
        if p == "palavra":   # um "pop" suave em cada palavra, no instante em que é falada
            faladas = [w for w in trans["palavras"] if d["de"] - 0.05 <= w["ini"] <= d["ate"]]
            for w in faladas[:8]:
                por("pop", w["ini"] + 0.06, -7)
        elif p in SFX_PRESET:
            nome, ms, db = SFX_PRESET[p]
            por(nome, d["de"] + ms / 1000, db)
        for extra in ([d["sfx_extra"]] if isinstance(d.get("sfx_extra"), str) else d.get("sfx_extra", [])):
            por(extra, d["de"] + 0.3, -3)
    for t in [float(x) for x in str(transicoes).split(",") if x.strip()]:
        por("leak", t, -5)
    return plano


# ------------------------------------------------------------------ render
def preparar_logo(path, tmp):
    """Redimensiona a logo em alta qualidade (Lanczos, alfa pré-multiplicado) e pinta de branco
    os pixels transparentes: evita a franja escura/serrilhada ('bordado') na borda."""
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(bb)
    alvo = (LOGO_LARGURA, round(LOGO_LARGURA * im.height / im.width))
    pm = im.convert("RGBa").resize(alvo, Image.LANCZOS).convert("RGBA")
    a_ = pm.getchannel("A")
    out = Image.new("RGBA", alvo, (255, 255, 255, 0))
    out.putalpha(a_)
    out_path = os.path.join(tmp, "logo_hq.png")
    out.save(out_path)
    return out_path



def inicio_cheio(musica, dur_v, ini=None):
    """Acha onde a trilha começa no vídeo: o início do 1º trecho CHEIO (a banda inteira tocando), pulando
    introdução esparsa, alinhado à batida forte. Devolve (início, RMS dBFS do trecho usado).
    Caso real: 'Sweet September' tem 12 s de introdução fraca (-18 a -41 dB); começar em 0 s fez a cliente
    achar que a música 'só começava depois'. O trecho cheio contínuo começa em 37,87 s."""
    import numpy as _np
    sr = 11025
    _b = subprocess.run(["ffmpeg", "-v", "error", "-i", musica, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                        capture_output=True).stdout
    x = _np.frombuffer(_b, _np.int16).astype(float) / 32768
    if not len(x):
        return (ini or 0.0), None
    db = lambda v: 20 * _np.log10(_np.sqrt(_np.mean(v ** 2)) + 1e-9)
    if ini is None:
        # janelas CURTAS (0,25 s): trecho "cheio" = nenhuma pausa/respiro da banda durante o vídeo inteiro.
        # (janelas de 2 s escondiam os respiros a cada 1,5 s do trecho em 12,6 s da 'Sweet September';
        #  a cliente sentiu que a música "não começa no ponto certo". O trecho contínuo começa em 37,88 s.)
        w = p = sr // 4
        e = _np.array([db(x[k:k + w]) for k in range(0, max(1, len(x) - w), p)])
        ref = _np.percentile(e, 75)
        need = max(4, int(min(dur_v + 1, 40) * 4))
        ini, melhor = 0.0, -1.0
        for k in range(max(1, len(e) - need)):
            ok = _np.mean(e[k:k + need] > ref - 7)
            if ok > melhor + 1e-9:
                melhor, ini = ok, k * 0.25
            if ok >= 0.98:
                break
        # alinha ao ataque (batida forte): maior salto de energia em janelas de 20 ms perto do início achado
        h = int(0.02 * sr)
        a0 = max(0, int((ini - 0.5) * sr)); a1 = int((ini + 0.6) * sr)
        env = _np.array([db(x[k:k + h]) for k in range(a0, max(a0 + 2 * h, a1), h)])
        if len(env) > 3:
            on = env[2:] - env[:-2]
            ini = max(0.0, (a0 + (int(on.argmax()) + 1) * h) / sr - 0.01)
        print(f"trilha começa em {ini:.2f}s (início do trecho cheio, na batida forte)")
    seg = x[int(ini * sr):int((ini + dur_v) * sr)]
    return ini, (db(seg) if len(seg) > sr else None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--transcricao", required=True)
    ap.add_argument("--destaques", required=True)
    ap.add_argument("--logo", default=os.path.join(AQUI, "..", "assets", "logo.png"))
    ap.add_argument("--saida", required=True)
    ap.add_argument("--musica", help="trilha de fundo (mp3/wav); entra com ducking sob a voz")
    ap.add_argument("--musica-db", type=float, default=-1, help="volume base da trilha antes do ducking (-1 = música ~6 dB abaixo da voz; -6 a cliente achou baixa, "
                    "audível o vídeo inteiro)")
    ap.add_argument("--musica-ini", type=float, default=None,
                    help="ponto da trilha (s) onde ela começa no vídeo; padrão: auto (início do 1º trecho CHEIO da faixa, "
                         "pulando introdução fraca, na batida forte)")
    ap.add_argument("--duck", type=float, default=1.5, help="força do ducking sob a voz (ratio; 1.5 = leve, música sempre presente)")
    ap.add_argument("--musica-fade-in", type=float, default=0.05, help="fade de entrada da trilha (s); 0.05 = já começa cheia")
    ap.add_argument("--voz", help="áudio da voz já limpo (ex.: saída do DeepFilterNet); substitui o do vídeo")
    ap.add_argument("--sons", help="pasta com os efeitos (impacto, whoosh, swoosh_up, pop, brilho, leak .mp3)")
    ap.add_argument("--transicoes", default="", help="tempos dos cortes com light leak (som de transição)")
    ap.add_argument("--sfx-db", type=float, default=-9, help="volume base dos efeitos sonoros (-9 com o whoosh da máscara: ~3 dB acima da música, abaixo da voz; swoosh_up a -9 ficou alto, whoosh a -18 sumiu)")
    ap.add_argument("--animacao", default="auto", choices=["auto"] + PRESETS,
                    help="auto = máscara em todos os destaques (impacto só se pedido)")
    ap.add_argument("--sem-zoom-impacto", action="store_true", help="desliga o soco de zoom no vídeo")
    ap.add_argument("--leak", help="trilha de light leak gerada por lightleak.py (aplicada em modo screen)")
    ap.add_argument("--so-frames", help="lista de tempos: gera só PNGs de conferência (rápido)")
    a = ap.parse_args()
    if a.so_frames:
        a.leak = None  # conferência rápida: sem transições

    trans = json.load(open(a.transcricao))
    D = json.load(open(a.destaques))
    tmp = tempfile.mkdtemp(prefix="rb_")
    ass = os.path.splitext(a.saida)[0] + ".ass"
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)) or ".", exist_ok=True)
    gerar_ass(trans, D, ass, a.animacao)

    esc = lambda p: p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")  # noqa: E731
    z = None if a.sem_zoom_impacto else zoom_impacto(D.get("destaques", []))
    zf = (f"scale=w='trunc({W}*({z})/2)*2':h='trunc({H}*({z})/2)*2':eval=frame:flags=bicubic,"
          f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2," if z else "")
    logo_hq = preparar_logo(a.logo, tmp)
    dur_v = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  a.video], capture_output=True, text=True).stdout.strip() or 600)

    def grafo(t_off=0.0):
        """vídeo -> (zoom) -> (light leak) -> [sombra suave dos grafismos] -> logo + legendas.
        Logo e legendas são desenhadas numa camada transparente; dela sai uma sombra preta
        bem difusa (boxblur) que garante leitura em fundo claro sem parecer contorno."""
        pre = f"trim=start={t_off},setpts=PTS-STARTPTS," if t_off else ""
        g = (f"[0:v]{pre}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},{zf}"
             f"setsar=1,format=yuv420p[b0];")
        if a.leak:
            g += (f"[2:v]{pre}scale={W}:{H},format=gbrp[lk];[b0]format=gbrp[bb];"
                  f"[bb][lk]blend=all_mode=screen:shortest=1,format=yuv420p[b1];")
        else:
            g += "[b0]null[b1];"
        cor = f"s={W}x{H}:r=30:d={dur_v:.3f}"
        g += (f"color=c=black:{cor},format=rgb24[cv];"
              f"[1:v]format=rgba[lg];[cv][lg]overlay=(W-w)/2:{LOGO_TOPO}:format=auto[cl];"
              f"[cl]setpts=PTS+{t_off}/TB,ass='{esc(ass)}':fontsdir='{esc(os.path.abspath(FONTES))}',"
              f"setpts=PTS-STARTPTS,format=gray,split[m1][m2];"
              # grafismos são todos brancos: o brilho da camada vira a máscara (alfa)
              f"color=c=white:{cor},format=rgb24[wh];[wh][m1]alphamerge[tx];"
              f"[m2]boxblur={SOMBRA_RAIO}:2,lut=c0='val*{SOMBRA_FORCA}'[m3];"
              f"color=c=black:{cor},format=rgb24[bk];[bk][m3]alphamerge[sh];"
              f"[b1][sh]overlay=format=auto:shortest=1[b2];[b2][tx]overlay=format=auto:shortest=1,format=yuv420p[v]")
        return g

    vf = grafo()
    if a.so_frames:
        base = os.path.splitext(a.saida)[0]
        for t in a.so_frames.split(","):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", logo_hq, "-filter_complex",
                            grafo(float(t)), "-map", "[v]", "-frames:v", "1", f"{base}_t{t}.png"], check=True)
            print(f"{base}_t{t}.png")
        return

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", logo_hq] + (["-i", a.leak] if a.leak else [])
    prox = 3 if a.leak else 2
    # ---------------- áudio: voz tratada + trilha com ducking + efeitos sonoros dos destaques
    voz_in = "0:a"
    if a.voz:
        cmd += ["-i", a.voz]
        voz_in, prox = f"{prox}:a", prox + 1
    af = (f"[{voz_in}]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
          f"equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
          f"acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,asplit=2[voz][sc];")
    mix = ["[voz]"]
    if a.musica:
        # nivela a trilha numa referência fixa (-19 dBFS RMS, a trilha aprovada do "Dezembro"):
        # assim --musica-db significa o mesmo volume com qualquer trilha
        import re as _re
        vd = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.musica, "-af", "volumedetect", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        mv = _re.search(r"mean_volume: (-?[\d.]+) dB", vd)
        ajuste = (-19.0 - float(mv.group(1))) if mv else 0.0
        a.musica_ini, rms_trecho = inicio_cheio(a.musica, dur_v, a.musica_ini)
        # nivela pelo trecho que realmente toca (não pela faixa inteira, que inclui introdução fraca).
        # -17.4 dBFS = calibrado no vídeo da reserva (aprovado): com --musica-db -1 a música fica ~6 dB abaixo da voz.
        if rms_trecho is not None:
            ajuste = -17.4 - rms_trecho
        cmd += ["-stream_loop", "-1", "-ss", f"{a.musica_ini:.3f}", "-i", a.musica]
        af += (f"[{prox}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.musica_db + ajuste:.2f}dB,"
               f"afade=t=in:d={a.musica_fade_in},afade=t=out:st={max(0, dur_v - 1.2):.2f}:d=1.2[m];"
               f"[m][sc]sidechaincompress=threshold=0.03:ratio={a.duck:g}:attack=20:release=350[md];")
        prox += 1
        mix.append("[md]")
    else:
        af += "[sc]anullsink;"
    for k, (arq, t_ini, db) in enumerate(plano_sfx(D.get("destaques", []), a.sons, a.transicoes, a.sfx_db,
                                                    trans)):
        cmd += ["-i", arq]
        ms = max(0, int(t_ini * 1000))
        af += (f"[{prox}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},"
               f"volume={db}dB[s{k}];")
        mix.append(f"[s{k}]")
        prox += 1
    af += (f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,"
           f"loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.82:level=false[a]")
    cmd += ["-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.saida]
    subprocess.run(cmd, check=True)
    print("PRONTO:", a.saida, "| legenda:", ass)


if __name__ == "__main__":
    main()
