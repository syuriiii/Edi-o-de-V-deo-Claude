"""Conferência automática. Só entrega com tudo ✅ (ou com o item explicado ao usuário)."""
import os
from rapidfuzz import fuzz

from .falantes import norm
from .trilha import medir_lufs
from .util import sonda, tc


def conferir(proj, peds, planos, mapa, falas, palavras, energia, fotos, destaques, video, cfg, fontes_en=None):
    itens = []

    def item(ok, txt):
        itens.append(("✅" if ok else "⚠️") + " " + txt)
        return ok

    # 1. nenhuma fala cortada: nas bordas de cada pedaço o áudio do mestre tem de estar sem voz
    cortadas = []
    for k, p in enumerate(peds):
        if "cartela" in p:
            continue
        en_p = (fontes_en or {}).get(p.get("fonte"), energia)
        bordas = []
        if not p.get("costura") and not p.get("conferido"):
            bordas.append((p["ini"] + 0.005, "início"))
        if not (k + 1 < len(peds) and peds[k + 1].get("costura")):
            bordas.append((p["fim"] - 0.005, "fim"))
        for t, lado in bordas:
            if en_p.voz(t) and not en_p.no_vale(t):
                viz = [] if p.get("fonte") else [w for w in palavras if w["ini"] - 0.1 <= t <= w["fim"] + 0.1]
                cortadas.append(f"{lado} {tc(p['out_ini'] if lado == 'início' else p['out_fim'])} "
                                f"('{viz[0]['w'] if viz else '?'}')")
    item(not cortadas, "nenhuma fala cortada no início/fim" + (": " + "; ".join(cortadas[:8]) if cortadas else ""))
    # 2. nada que foi marcado para sair entrou (bastidor, outra voz, ditado, retake)
    por_palavra = {}
    for f in falas:
        for i in range(f["p0"], f["p1"] + 1):
            por_palavra[i] = f
    entrou = sorted({por_palavra[w["i"]]["id"] for w in mapa if por_palavra.get(w["i"], {}).get("sugestao") == "sai"})
    item(not entrou, "sem bastidor/outra voz/ditado/retake" + (f" — confira: {', '.join(entrou)}" if entrou else ""))
    # 3. sem frase repetida (retake que escapou): frases parecidas a menos de 40 s
    frases, cur = [], []
    for w in mapa:
        cur.append(w)
        if w["w"][-1:] in ".?!":
            frases.append(cur)
            cur = []
    rep = []
    for i, a in enumerate(frases):
        ta = norm(" ".join(x["w"] for x in a))
        if len(ta.split()) < 4:
            continue
        for b in frases[i + 1: i + 6]:
            if b[0]["ini"] - a[-1]["fim"] > 40:
                break
            if fuzz.token_set_ratio(ta, norm(" ".join(x["w"] for x in b))) >= 85:
                rep.append(tc(b[0]["ini"]))
    item(not rep, "nenhuma frase repetida" + (f" — em {', '.join(rep)}" if rep else ""))
    # 4. câmeras: todo corte troca de ângulo ou de zoom; plano mínimo
    sem_troca = [tc(planos[i]["q0"] / cfg["fps"]) for i in range(1, len(planos))
                 if planos[i]["cam"] == planos[i - 1]["cam"] and planos[i]["zoom"] == planos[i - 1]["zoom"]]
    curtos = [tc(p["q0"] / cfg["fps"]) for p in planos if p["n"] / cfg["fps"] < cfg["cameras"]["plano_minimo"] - 0.3]
    item(not sem_troca, "todo corte muda o plano (ângulo/zoom)" + (f" — falha em {', '.join(sem_troca[:6])}" if sem_troca else ""))
    item(not curtos, f"nenhum plano < {cfg['cameras']['plano_minimo']} s" + (f" — {', '.join(curtos[:6])}" if curtos else ""))
    # 5. fotos não brigam com destaque e não passam do vídeo
    bate = [f["arq"].split("/")[-1] for f in fotos for d in destaques
            if f["q0"] / cfg["fps"] < d["fim"] and (f["q0"] + f["n"]) / cfg["fps"] > d["ini"]]
    # 5b. legenda sempre visível quando ele fala (fora do destaque)
    import re
    ass = os.path.join(proj, "trabalho", "legenda.ass")
    if os.path.exists(ass) and cfg["legenda"].get("fala", True):
        def seg(x):
            h, m, r = x.split(":")
            return int(h) * 3600 + int(m) * 60 + float(r)
        evs = [(seg(a), seg(b)) for a, b in re.findall(r"Dialogue: 0,([\d:.]+),([\d:.]+),Fala,", open(ass).read())]
        sem_leg = [tc(w["ini"]) for w in mapa
                   if not any(d["ini"] - 0.05 <= (w["ini"] + w["fim"]) / 2 <= d["fim"] + 0.05 for d in destaques)
                   and not any(a - 0.02 <= (w["ini"] + w["fim"]) / 2 <= b + 0.02 for a, b in evs)]
        item(not sem_leg, "legenda aparece em toda fala fora do destaque" + (f" — sem legenda em {', '.join(sem_leg[:6])}" if sem_leg else ""))
    item(not bate, "fotos sem sobrepor destaque" + (f" — {', '.join(bate)}" if bate else ""))
    # 6. técnica do arquivo final
    if video:
        s = sonda(video)
        dur_esp = sum(p["quadros"] for p in peds) / cfg["fps"]
        item(abs(s["dur"] - dur_esp) < 2 / cfg["fps"] + 0.03, f"duração {s['dur']:.2f}s = linha do tempo {dur_esp:.2f}s (sincronia)")
        lufs, pico = medir_lufs(video)
        if lufs is not None:
            item(abs(lufs + 14) <= 1.5 and pico <= -0.5, f"volume {lufs:.1f} LUFS, pico {pico:.1f} dBFS (alvo -14 / ≤ -1)")
    ok = all(i.startswith("✅") for i in itens)
    txt = "# Conferência\n" + ("**tudo certo ✅**\n\n" if ok else "**há itens para ver ⚠️**\n\n") + "\n".join(f"- {i}" for i in itens) + "\n"
    with open(f"{proj}/conferencia.md", "w") as f:
        f.write(txt)
    return ok, txt
