"""Recomendação de motor por objetivo.

Não existe nota de qualidade inventada: os pontos vêm de fatos do catálogo (idioma, licença, controle de emoção), do hardware
encontrado e do que foi MEDIDO aqui (tempo de geração, conferência da fala e as suas próprias avaliações).
"""
from statistics import mean

from . import banco, hardware, instalador
from .catalogo import MODELOS, tem

# pesos por critério: emo = direção de emoção, pt = português do Brasil, vel = rapidez, per = criar/variar personagens
OBJETIVOS = {
    "cinema": ("Narração cinematográfica", dict(emo=3, pt=3, vel=0.5, per=1), "reflexao"),
    "storytelling": ("Storytelling emocional", dict(emo=4, pt=3, vel=0.5, per=1), "esperanca"),
    "publicidade": ("Vídeo publicitário", dict(emo=2, pt=4, vel=1, per=0.5), "entusiasmo"),
    "documentario": ("Documentário", dict(emo=1, pt=4, vel=1, per=0.5), "neutro"),
    "animacao": ("Animação", dict(emo=3, pt=2, vel=0.5, per=3), "alegria"),
    "anime": ("Personagem de anime", dict(emo=4, pt=1, vel=0.5, per=4), "drama"),
    "educativo": ("Vídeo educativo", dict(emo=0.5, pt=4, vel=2, per=0), "neutro"),
    "religioso": ("Conteúdo religioso", dict(emo=3, pt=4, vel=0.5, per=0.5), "conviccao"),
    "motivacional": ("Narração motivacional", dict(emo=3, pt=3, vel=0.5, per=0.5), "conviccao"),
    "conversa": ("Conversa natural", dict(emo=2, pt=4, vel=1, per=1), "acolhimento"),
    "dialogo": ("Diálogo entre personagens", dict(emo=2.5, pt=3, vel=1, per=4), "neutro"),
    "curto": ("Vídeo curto para redes sociais", dict(emo=2, pt=4, vel=2, per=0.5), "entusiasmo"),
}


def _medidas():
    r = {}
    for g in banco.listar("geracao", 600):
        d = r.setdefault(g["modelo"], dict(fator=[], acerto=[], nota=[]))
        if g.get("fator"):
            d["fator"].append(g["fator"])
        if g.get("conferencia"):
            d["acerto"].append(g["conferencia"]["acerto"])
        notas = [v for k, v in (g.get("avaliacao") or {}).items() if isinstance(v, (int, float))]
        if notas:
            d["nota"].append(mean(notas))
    return {k: {c: round(mean(v), 3) if v else None for c, v in d.items()} | {"n": len(d["fator"]), "n_nota": len(d["nota"])} for k, d in r.items()}


def recomendar(objetivo, comercial=True, permitir_online=False, precisa_clonar=False, hw=None):
    nome, peso, emocao = OBJETIVOS[objetivo]
    hw, med, lista = hw or hardware.diagnostico(), _medidas(), []
    for m in MODELOS.values():
        comp, d, a_favor, contra, fora = hardware.compatibilidade(m, hw), med.get(m["id"], {}), [], [], []
        if comp["estado"] == "incompativel":
            fora += comp["motivos"]
        if comercial and m["licenca"]["tipo"] != "comercial":
            fora.append(f"Licença: {m['licenca']['rotulo'].lower()}.")
        if m.get("online") and not permitir_online:
            fora.append("Envia o texto para a internet; você pediu só modelos locais.")
        if precisa_clonar and not tem(m["id"], "clonagem"):
            fora.append("Não clona voz.")
        pts = peso["pt"] * m["pt"] + peso["emo"] * m["emocao"] * 1.5
        a_favor.append(m["idioma_pt"] + ".") if m["pt"] >= 2 else contra.append(m["idioma_pt"] + ".")
        if m["emocao"] == 2:
            a_favor.append("Aceita direção de emoção em texto.")
        elif m["emocao"] == 1:
            a_favor.append("Tem controle de expressividade, sem escolher a emoção pelo nome.")
        elif peso["emo"] >= 2:
            contra.append("Não tem controle de emoção.")
        pers = tem(m["id"], "desenho") * 1.5 + tem(m["id"], "clonagem") * 1.5 + min(1, len(m["vozes"]) / 6)
        pts += peso["per"] * pers
        if peso["per"] >= 3 and pers >= 1.5:
            a_favor.append("Dá para criar ou clonar vozes diferentes por personagem.")
        if d.get("fator"):
            pts += peso["vel"] * (3 if d["fator"] < 1 else 1.5 if d["fator"] < 4 else 0)
            (a_favor if d["fator"] < 1.5 else contra).append(
                f"Nesta máquina: {str(round(d['fator'], 1)).replace('.', ',')} s de espera por segundo de fala.")
        else:
            pts += peso["vel"] * (2.5 if comp["estado"] == "ideal" else 0)
            if comp["estado"] == "lento":
                contra.append("Vai rodar no processador, mais devagar que o tempo real.")
        if d.get("acerto") is not None:
            pts += (d["acerto"] - 0.9) * 20
            a_favor.append(f"Conferência da fala: {round(d['acerto'] * 100)}% das palavras reconhecidas.") if d["acerto"] >= 0.9 else contra.append(
                f"Conferência da fala: só {round(d['acerto'] * 100)}% das palavras reconhecidas.")
        if d.get("nota"):
            pts += (d["nota"] - 3) * 3
            a_favor.append(f"Sua nota média: {str(round(d['nota'], 1)).replace('.', ',')} de 5 ({d['n_nota']} avaliações).")
        else:
            contra.append("Você ainda não avaliou o realismo dele no Comparador.")
        if not tem(m["id"], "vozes_prontas") and not tem(m["id"], "voz_padrao"):
            contra.append("Precisa de um perfil de voz criado ou clonado.")
        lista.append(dict(modelo=m["id"], nome=m["nome"], pontos=round(pts, 1), instalado=instalador.instalado(m["id"]), estado=comp["estado"], a_favor=a_favor, contra=contra, fora=fora))
    aptos = sorted([x for x in lista if not x["fora"]], key=lambda x: -x["pontos"])
    prontos = [x for x in aptos if x["instalado"]]
    return dict(objetivo=objetivo, nome=nome, emocao=emocao, escolhido=(prontos or [None])[0], melhor_nao_instalado=aptos[0] if aptos and not aptos[0]["instalado"] else None,
                ordem=aptos, descartados=[x for x in lista if x["fora"]],
                criterio="Pontos por idioma, controle de emoção, personagens e velocidade, com o peso deste objetivo, mais o que já foi medido e avaliado aqui.")
