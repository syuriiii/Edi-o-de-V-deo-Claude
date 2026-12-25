"""Telas em motion (Remotion, pasta motion/): a "galeria da vida dele" — fotos penduradas na parede sob a luz
(mural Vox em volta, fora de foco) e as telas de frase datilografadas na mesma parede.
Cada tela vira um clipe .mp4 (cache por conteúdo em trabalho/motion/), que o render encaixa na linha do tempo.
TEMPO tem de ser igual ao de motion/src/Galeria.tsx: a trilha põe uma tecla de máquina em cada letra."""
import hashlib
import json
import os
import shutil
import subprocess

from .util import ASSETS, RAIZ

TEMPO = {"inicio": 0.35, "letraCima": 0.05, "pausa": 0.22, "letraBaixo": 0.07, "traco": 0.7, "palavra": 0.9, "letraPalavra": 0.06}
MOTION = os.path.join(RAIZ, "motion")


def teclas(props):
    """Instantes (s, relativos ao início do clipe) de cada letra datilografada, e do traço vermelho."""
    out, traco = [], None
    if props["modo"] == "frase":
        c = (props.get("cima") or "").replace(" ", "")
        b = (props.get("baixo") or "").replace(" ", "")
        out += [("cima", TEMPO["inicio"] + k * TEMPO["letraCima"]) for k in range(len(c))]
        tb = TEMPO["inicio"] + len(c) * TEMPO["letraCima"] + (TEMPO["pausa"] if c else 0)
        out += [("baixo", tb + k * TEMPO["letraBaixo"]) for k in range(len(b))]
        if props["tom"] == "trevas" and props.get("traco", True):
            traco = tb + len(b) * TEMPO["letraBaixo"] + 0.1
    elif props.get("palavra"):
        p = props["palavra"].replace(" ", "")
        out += [("palavra", TEMPO["palavra"] + k * TEMPO["letraPalavra"]) for k in range(len(p))]
    return out, traco


def _publico(T):
    pub = os.path.join(T, "motion", "public")
    os.makedirs(os.path.join(pub, "fontes"), exist_ok=True)
    os.makedirs(os.path.join(pub, "proj"), exist_ok=True)
    f = os.path.join(pub, "fontes", "Cutive-Regular.ttf")
    if not os.path.exists(f):
        shutil.copy(os.path.join(ASSETS, "fontes", "Cutive-Regular.ttf"), f)
    return pub


def _arquivo(pub, arq):
    """Copia a imagem para public/proj (nome estável pelo caminho) e devolve o caminho relativo."""
    arq = os.path.abspath(os.path.expanduser(arq))
    nome = hashlib.md5(arq.encode()).hexdigest()[:10] + os.path.splitext(arq)[1].lower()
    dst = os.path.join(pub, "proj", nome)
    if not os.path.exists(dst):
        shutil.copy(arq, dst)
    return "proj/" + nome


def preparar(telas, T, W, H, fps):
    """telas: [{"modo","tom","fundo","foto"?,"palavra"?,"cima"?,"baixo"?,"vizinhas":[],"dur","semente"}].
    Renderiza o que falta (um bundle só) e devolve a lista de clipes (mesma ordem)."""
    if not telas:
        return []
    T = os.path.abspath(T)
    pub = _publico(T)
    pasta = os.path.join(T, "motion")
    trabalhos, saidas = [], []
    for tl in telas:
        props = dict(tl, fundo=_arquivo(pub, tl["fundo"]), vizinhas=[_arquivo(pub, v) for v in tl.get("vizinhas", [])],
                     fps=fps, largura=W, altura=H)
        if tl.get("foto"):
            props["foto"] = _arquivo(pub, tl["foto"])
        chave = hashlib.md5((json.dumps(props, sort_keys=True) + open(os.path.join(MOTION, "src", "Galeria.tsx")).read())
                            .encode()).hexdigest()[:12]
        saida = os.path.join(pasta, f"{tl['modo']}_{chave}.mp4")
        trabalhos.append({"props": props, "saida": saida})
        saidas.append(saida)
    falta = [j for j in trabalhos if not os.path.exists(j["saida"])]
    if falta:
        if not os.path.isdir(os.path.join(MOTION, "node_modules")):
            subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=MOTION, check=True)
        cfg = os.path.join(pasta, "trabalhos.json")
        with open(cfg, "w") as f:
            json.dump({"public": pub, "trabalhos": falta}, f)
        print(f"[motion] renderizando {len(falta)} telas no Remotion…")
        subprocess.run(["node", os.path.join(MOTION, "render.mjs"), cfg], cwd=MOTION, check=True)
    return saidas
