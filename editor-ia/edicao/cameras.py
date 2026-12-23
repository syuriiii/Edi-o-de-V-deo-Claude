"""Plano de câmeras: qual ângulo (frente/lateral) e qual zoom em cada trecho da linha do tempo.

Regras (perfil → "cameras"):
- TODO corte da decupagem troca de ângulo (o corte some: parece edição de duas câmeras, não jump cut).
- Trecho contínuo longo troca de ângulo numa respiração (pausa entre palavras), nunca no meio da palavra.
- Cada troca muda também o zoom (aberto ↔ fechado), para o plano visual sempre variar.
- Tamanho do plano depende do ato: calmo no começo, mais rápido na luta, frente + push-in na virada/clímax.
- Câmera que não cobre o trecho ou com imagem ruim (preta/borrada/tampada) não é usada.
"""


def _livre(cam, a, b):
    if a < cam["cobre"][0] + 0.05 or b > cam["cobre"][1] - 0.05:
        return False
    return not any(x < b and y > a for x, y in cam["ruins"])


def _pontos_de_troca(ped, palavras, alvo, minimo):
    """Divide um pedaço longo em pausas entre palavras perto do tamanho alvo."""
    cortes, ini = [], ped["ini"]
    gaps = []
    ps = ped["palavras"]
    for j in range(len(ps) - 1):
        a, b = palavras[ps[j]]["fim"], palavras[ps[j + 1]]["ini"]
        gaps.append(((a + b) / 2, b - a))
    while ped["fim"] - ini > alvo[1]:
        cand = [(t, g) for t, g in gaps if ini + minimo <= t <= ped["fim"] - minimo and t - ini <= alvo[1]]
        if not cand:
            break
        meta = ini + (alvo[0] + alvo[1]) / 2
        t = min(cand, key=lambda c: abs(c[0] - meta) - 2 * c[1])[0]   # perto do alvo, preferindo pausa maior
        cortes.append(t)
        ini = t
    return cortes


def planejar(peds, palavras, mc, atos_por_item, cfg):
    cams = mc["cameras"]
    frente = cfg.get("frente", 0)
    planos, cam_ant, zoom_ant = [], None, None
    for ip, p in enumerate(peds):
        if "cartela" in p:
            continue
        ato = atos_por_item.get(p["item"], "antes")
        regra = cfg["atos"].get(ato, cfg["atos"]["antes"])
        trocas = _pontos_de_troca(p, palavras, regra["plano"], cfg["plano_minimo"])
        bordas = [p["ini"], *trocas, p["fim"]]
        for k in range(len(bordas) - 1):
            a, b = bordas[k], bordas[k + 1]
            ok = [i for i, c in enumerate(cams) if _livre(c, a, b)] or [mc["mestre"]]
            if regra.get("frente") and k == 0 and frente in ok and cam_ant != frente:
                cam = frente
            else:
                outras = [i for i in ok if i != cam_ant]
                cam = outras[0] if outras else ok[0]
            zooms = regra["zooms"]
            z = next((z for z in zooms if z != zoom_ant), zooms[0])
            if cam == cam_ant and z == zoom_ant:      # sem outra câmera: pelo menos o zoom muda
                z = zooms[-1] if z != zooms[-1] else zooms[0]
            planos.append({"cam": cam, "ini": round(a, 3), "fim": round(b, 3), "zoom": z, "ato": ato,
                           "corte": k == 0, "ped": ip})
            cam_ant, zoom_ant = cam, z
    return planos


def em_quadros(planos, peds, fps):
    """Converte os planos (tempo mestre) para quadros de saída, colados aos quadros dos pedaços."""
    out, i = [], 0
    for ip, p in enumerate(peds):
        if "cartela" in p:
            out.append({"cartela": p["cartela"], "fundo": p.get("fundo"), "cam": -1, "zoom": "cartela", "ato": "cartela", "corte": True,
                        "q0": round(p["out_ini"] * fps), "n": p["quadros"], "src": 0.0, "ini": 0.0, "fim": 0.0})
            continue
        dentro = [pl for pl in planos if pl.get("ped") == ip]
        q0 = round(p["out_ini"] * fps)
        restante = p["quadros"]
        for j, pl in enumerate(dentro):
            n = restante if j == len(dentro) - 1 else round((pl["fim"] - pl["ini"]) * fps)
            n = min(n, restante)
            out.append(dict(pl, q0=q0, n=n, src=p["ini"] + (q0 - round(p["out_ini"] * fps)) / fps))
            q0 += n
            restante -= n
        i += 1
    return out
