"""historia.json (decisão editorial) → linha do tempo de pedaços do ÁUDIO MESTRE, com bordas seguras.

Regra nº 1 do projeto: NUNCA comer começo nem fim de fala. O Whisper costuma marcar o fim da palavra
cedo demais e o começo tarde demais; por isso cada borda é estendida pela ENERGIA real do áudio até a voz
acabar de verdade (sem invadir a palavra vizinha que ficou de fora), e só então ganha um respiro.
"""
import numpy as np

from .util import SR, rms_quadros

PASSO = 0.01  # 10 ms


class Energia:
    def __init__(self, x, sr=SR):
        r, n = rms_quadros(x, sr, PASSO)
        self.d = 20 * np.log10(r)
        self.piso = float(np.percentile(self.d, 10))
        self.limiar = self.piso + 9

    def voz(self, t):
        i = int(t / PASSO)
        return 0 <= i < len(self.d) and self.d[i] > self.limiar

    def vale(self, a, b):
        """Instante mais silencioso entre a e b, se for silêncio de verdade (abaixo do limiar); senão None."""
        i, j = max(0, int(a / PASSO)), min(len(self.d), int(b / PASSO) + 1)
        if j - i < 2:
            return None
        # suaviza 3 passos para não cair num buraco de 10 ms no meio de uma palavra
        seg = np.convolve(self.d[i:j], np.ones(3) / 3, "same")
        k = int(np.argmin(seg))
        # silêncio de verdade, ou o ponto mais baixo de uma transição colada (≥ 8 dB abaixo do pico em volta)
        return (i + k) * PASSO if seg[k] < self.limiar - 3 or (seg[k] < self.limiar + 4 and seg.max() - seg[k] >= 8) else None

    def no_vale(self, t, raio=0.08):
        """A borda está no ponto mais baixo da vizinhança (corte certo mesmo sem silêncio)."""
        i, r = int(t / PASSO), max(1, int(raio / PASSO))
        viz = self.d[max(0, i - r): i + r + 1]
        return len(viz) > 0 and self.d[min(i, len(self.d) - 1)] <= viz.min() + 2 and viz.max() - viz.min() >= 8

    def estender(self, t, direcao, maximo, limite):
        """Anda a partir de t enquanto houver voz (até `maximo` s e sem passar de `limite`)."""
        passos = 0
        while passos * PASSO < maximo:
            t2 = t + direcao * PASSO
            if (direcao < 0 and t2 <= limite) or (direcao > 0 and t2 >= limite) or not self.voz(t2):
                break
            t, passos = t2, passos + 1
        return t


def _ids(spec, falas_por_id):
    a, _, b = spec.partition("-")
    ids = sorted(falas_por_id)
    return ids[ids.index(a): ids.index(b or a) + 1]


def itens_para_palavras(historia, falas, palavras):
    """Cada item da sequência vira uma lista de índices de palavras (na ordem da história)."""
    por_id = {f["id"]: f for f in falas}
    blocos = []
    for k, it in enumerate(historia["sequencia"]):
        if "cartela" in it:  # tela da frase: o vídeo "para" e mostra a frase (sem voz, a trilha respira)
            blocos.append({"cartela": it["cartela"], "dur": it.get("dur", 3.2), "item": k, "fundo": it.get("fundo")})
            continue
        fonte = next((f for f in historia.get("fontes", {}) if f in it), None)
        if fonte:  # outra pessoa (ex.: a mãe): índices de palavras da transcrição DELA
            a, b = it[fonte]
            idx = list(range(a, b + 1))
            for x, y in it.get("pular", []):
                idx = [i for i in idx if not x <= i <= y]
            blocos.append({"idx": idx, "item": k, "ato": bool(it.get("ato")), "fonte": fonte,
                           **{c: it[c] for c in ("comeca", "conferido", "respiro_antes") if c in it}})
            continue
        if "t" in it:  # trecho manual em segundos do mestre
            a, b = it["t"]
            idx = [i for i, w in enumerate(palavras) if w["ini"] >= a - 0.05 and w["fim"] <= b + 0.05]
        else:
            ids = _ids(it["s"], por_id)
            idx = list(range(por_id[ids[0]]["p0"], por_id[ids[-1]]["p1"] + 1))
            if "de" in it or "ate" in it:
                idx = idx[it.get("de", 0): it.get("ate", len(idx) - 1) + 1]
            for a, b in it.get("pular", []):
                tira = set(idx[a: b + 1])
                idx = [i for i in idx if i not in tira]
            trava = it.get("txt")
            if trava:  # trava: as 1as palavras têm de bater (evita montar a frase errada se o mapa mudar)
                from .falantes import norm
                real = norm(" ".join(palavras[i]["w"] for i in idx[: len(trava.split())]))
                if norm(trava) not in real and real not in norm(trava):
                    raise ValueError(f"item {k} ({it.get('s')}): trava '{trava}' ≠ '{real}'. Refaça historia.json.")
        if idx:
            blocos.append({"idx": idx, "item": k, "ato": bool(it.get("ato"))})
    return blocos


def pedacos(blocos, palavras, energia, cfg):
    """Gera os pedaços [ini, fim] do mestre. Une o que é contínuo; quebra pausa longa (vira corte de câmera)."""
    sel = set(i for b in blocos for i in b.get("idx", []))
    pre, pos = cfg["respiro_ini"], cfg["respiro_fim"]
    max_pausa = cfg["max_pausa"]
    out = []
    for b in blocos:
        if "cartela" in b:
            out.append({"cartela": b["cartela"], "ini": 0.0, "fim": b["dur"], "palavras": [], "item": b["item"],
                        "fundo": b.get("fundo")})
            continue
        # quebra o bloco em corridas de palavras consecutivas e sem pausa longa
        corridas, cur = [], [b["idx"][0]]
        for i in b["idx"][1:]:
            j = cur[-1]
            if i == j + 1 and palavras[i]["ini"] - palavras[j]["fim"] <= max_pausa:
                cur.append(i)
            else:
                corridas.append(cur)
                cur = [i]
        corridas.append(cur)
        for nc, c in enumerate(corridas):
            a, z = c[0], c[-1]
            lim_a = palavras[a - 1]["fim"] + 0.03 if a > 0 else 0.0
            lim_z = palavras[z + 1]["ini"] - 0.03 if z + 1 < len(palavras) else 1e9
            # vizinha que SAI: o tempo do Whisper às vezes come o fim da nossa palavra (ou começa a dela cedo).
            # O limite real é o vale de silêncio entre as duas, se existir.
            if z + 1 < len(palavras) and z + 1 not in sel:
                nx = palavras[z + 1]
                v = energia.vale(palavras[z]["fim"] - 0.02, min(nx["fim"], nx["ini"] + max(0.12, (nx["fim"] - nx["ini"]) / 2)))
                if v is not None and v > lim_z:
                    lim_z = v
            if a > 0 and a - 1 not in sel:
                pv = palavras[a - 1]
                v = energia.vale(max(pv["ini"], pv["fim"] - max(0.12, (pv["fim"] - pv["ini"]) / 2)), palavras[a]["ini"] + 0.02)
                if v is not None and v < palavras[a]["ini"]:
                    lim_a = max(v, pv["ini"]) if v > lim_a else lim_a
            if a > 0 and a - 1 in sel and palavras[a]["ini"] - palavras[a - 1]["fim"] > max_pausa:
                lim_a = (palavras[a - 1]["fim"] + palavras[a]["ini"]) / 2   # pausa longa: corta no meio do silêncio
            if z + 1 < len(palavras) and z + 1 in sel and palavras[z + 1]["ini"] - palavras[z]["fim"] > max_pausa:
                lim_z = (palavras[z]["fim"] + palavras[z + 1]["ini"]) / 2
            ini = energia.estender(palavras[a]["ini"], -1, 0.50, lim_a)
            fim = energia.estender(palavras[z]["fim"], +1, 0.45, lim_z)
            ini = max(lim_a, ini - pre)
            fim = min(lim_z, fim + pos)
            out.append({"ini": round(ini, 3), "fim": round(fim, 3), "palavras": c, "item": b["item"],
                        "novo_ato": b.get("ato", False) and nc == 0})
    # junta pedaços vizinhos e contínuos no bruto (sem nada cortado no meio) → menos cortes à toa
    unidos = [out[0]] if out else []
    for p in out[1:]:
        q = unidos[-1]
        if "cartela" in p or "cartela" in q:
            unidos.append(p)
            continue
        no_meio = [i for i in range(q["palavras"][-1] + 1, p["palavras"][0])]
        if p.get("novo_ato"):   # começo de ato fica separado (marca música/câmera); se for fala contínua, costura
            if not no_meio and p["ini"] - q["fim"] < 0.4:
                q["fim"] = p["ini"]
                p["costura"] = True
            unidos.append(p)
            continue
        if p["ini"] >= q["fim"] - 0.001 and p["ini"] - q["fim"] < 0.4 and not no_meio:
            q["fim"], q["palavras"] = p["fim"], q["palavras"] + p["palavras"]
        else:
            unidos.append(p)
    return unidos


def linha_do_tempo(peds, palavras, fps):
    """Arredonda cada pedaço a quadros inteiros (imagem e som com o MESMO tamanho) e mapeia as palavras."""
    t, quadro, mapa = 0.0, 0, []
    for k, p in enumerate(peds):
        if p.get("costura") and k:          # continua do quadro exato onde o anterior parou (sem pular/repetir som)
            p["ini"] = peds[k - 1]["fim"]
        n = max(1, round((p["fim"] - p["ini"]) * fps))
        p["fim"] = round(p["ini"] + n / fps, 6)
        p["out_ini"], p["out_fim"], p["quadros"] = quadro / fps, (quadro + n) / fps, n
        for i in ([] if p.get("fonte") else p["palavras"]):   # mapa = só as palavras do protagonista
            w = palavras[i]
            mapa.append({"w": w["w"], "i": i, "ini": round(p["out_ini"] + max(0, w["ini"] - p["ini"]), 3),
                         "fim": round(p["out_ini"] + min(p["fim"], w["fim"]) - p["ini"], 3)})
        quadro += n
    return peds, mapa, quadro / fps


def apertar_pausas(peds, palavras, energia, cfg):
    """Tira a "travada": silêncio de verdade (pela energia, não pelo Whisper, que estica a palavra por cima da pausa)
    maior que `pausa_real_max` dentro de um pedaço vira corte; sobra e falta de respiro nas bordas também.
    Cliente: "após a fala 'na base dessa droga' dá uma travada"."""
    lim = cfg.get("pausa_real_max", 0.5)
    pre, pos = cfg["respiro_ini"], cfg["respiro_fim"]
    # respiração (~piso+10 dB) conta como silêncio aqui: a pausa com um respiro no meio também é travada
    voz = np.convolve(energia.d > energia.piso + cfg.get("pausa_db", 16), np.ones(5) / 5, "same") > 0.2
    out = []
    for p in peds:
        if "cartela" in p or p["fim"] - p["ini"] < 2 * lim:
            out.append(p)
            continue
        i0, i1 = int(p["ini"] / PASSO), min(len(voz), int(p["fim"] / PASSO))
        v = voz[i0:i1]
        if not v.any():
            out.append(p)
            continue
        on = np.flatnonzero(v)
        brando = lambda t: energia.voz(t)            # limiar normal: protege começo/fim fraco de palavra (S, sussurro)
        # bordas: no máximo o respiro depois da última voz / antes da primeira (sobra de silêncio vira travada)
        ult = energia.estender((i0 + on[-1] + 1) * PASSO, +1, 0.45, p["fim"])
        pri = energia.estender((i0 + on[0]) * PASSO, -1, 0.5, p["ini"])
        # borda pelo SOM de verdade com limiar bem baixo (pega S e começo soprado), margem curta: ~0,3 s de pausa no corte
        fraco = energia.piso + cfg.get("borda_db", 4)
        def anda(t, d, maximo, folga=0.08):
            """Anda enquanto houver som acima do limiar fraco, atravessando buraquinhos (≤ 80 ms) de dentro da palavra
            (ex.: o S de "Só" separado do "ó" por 40 ms)."""
            ult_som, n = t, 0
            while n * PASSO < maximo:
                tt = t + d * n * PASSO
                i = int(tt / PASSO)
                if not 0 <= i < len(energia.d):
                    break
                if energia.d[i] > fraco:
                    ult_som = tt
                elif abs(tt - ult_som) > folga:
                    break
                n += 1
            return ult_som
        ini = max(p["ini"], anda(pri, -1, 0.45) - 0.07) if not p.get("costura") else p["ini"]
        fim = min(p["fim"], anda(ult, +1, 0.25) + 0.10)
        while fim < p["fim"] and energia.voz(fim):    # borda nunca dentro de som
            fim += PASSO
        while not p.get("costura") and ini > p["ini"] and energia.voz(ini):
            ini -= PASSO
        # buracos internos: achados com o limiar alto (respiro = silêncio), bordas do corte com o limiar normal
        cortes, k = [], 0
        while k < len(on) - 1:
            if (on[k + 1] - on[k]) * PASSO > lim:
                a_ = (i0 + on[k] + 1) * PASSO
                b_ = (i0 + on[k + 1]) * PASSO
                z = energia.estender(a_, +1, 0.45, b_) + pos
                b2 = energia.estender(b_, -1, 0.5, a_) - pre
                if b2 - z > 0.12 and not energia.voz(z) and not energia.voz(b2):   # as duas bordas em silêncio real
                    cortes.append((z, b2))
            k += 1
        # cada pedaço vira um plano de câmera: pedaço curto (< plano mínimo) não pode existir → desfaz o corte
        # com a menor pausa até todos caberem (a pausa curta fica; a longa sai)
        minimo = cfg.get("pedaco_minimo", 1.7)
        while cortes:
            bordas = [ini] + [x for c in cortes for x in c] + [fim]
            durs = [bordas[2 * i + 1] - bordas[2 * i] for i in range(len(cortes) + 1)]
            if min(durs) >= minimo:
                break
            i = int(np.argmin(durs))
            # silêncio longo (> 1,2 s) nunca volta: um plano curto é menos ruim que uma travada enorme
            viz = [j for j in (i - 1, i) if 0 <= j < len(cortes) and cortes[j][1] - cortes[j][0] <= 1.2]
            if not viz:
                break
            j = min(viz, key=lambda j: cortes[j][1] - cortes[j][0])
            del cortes[j]
        pedaco = []
        a = ini
        for (z, b) in cortes:
            pedaco.append((a, z))
            a = b
        pedaco.append((a, fim))
        dono = {}
        for i in p["palavras"]:   # palavra vai para o pedaço onde começa (ou o seguinte, se o Whisper a pôs no buraco)
            dono[i] = next((n for n, (a, z) in enumerate(pedaco) if palavras[i]["ini"] < z - 0.02), len(pedaco) - 1)
        for n, (a, z) in enumerate(pedaco):
            q = dict(p)
            q["ini"], q["fim"] = round(a, 3), round(z, 3)
            q["palavras"] = [i for i in p["palavras"] if dono[i] == n]
            if n:
                q["novo_ato"], q["costura"] = False, False
            if q["palavras"] and z - a > 0.15:
                q["apertado"] = n > 0
                out.append(q)
    return out


def reparar_bordas(peds, energia, atras=0.5, frente=0.15):
    """Última garantia de "nunca cortar fala": a borda que ainda cai em cima de voz (o Whisper errou o começo ou o
    fim da palavra, ou é o rabo da palavra vizinha) vai para o silêncio mais perto — até `atras` s para fora
    (pega a palavra inteira) ou, se ali é fala colada, até `frente` s para dentro (larga o rabo da vizinha)."""
    def silencio(t, d, lim, off):
        k = 0
        while k * PASSO <= lim:
            u = t + d * k * PASSO
            if u < 0 or not energia.voz(u + off):   # o mesmo quadro que a conferência olha
                # entra mais 40 ms no silêncio (o arredondamento a quadros mexe a borda até 1/fps)
                for _ in range(4):
                    v = u + d * PASSO
                    if v < 0 or energia.voz(v + off) or energia.voz(v + d * PASSO + off):
                        break
                    u = v
                return max(u, 0.0)
            k += 1
        return None
    for k, p in enumerate(peds):
        if "cartela" in p:
            continue
        ant = peds[k - 1] if k else None
        nxt = peds[k + 1] if k + 1 < len(peds) else None
        if not p.get("costura") and energia.voz(p["ini"] + 0.005):
            t = silencio(p["ini"], -1, atras, 0.005)
            if t is not None and ant and "cartela" not in ant and ant.get("fonte") == p.get("fonte") and t < ant["fim"]:
                t = None
            t = t if t is not None else silencio(p["ini"], +1, frente, 0.005)
            if t is not None:
                p["ini"] = round(t, 3)
        if not (nxt and nxt.get("costura")) and energia.voz(p["fim"] - 0.005):
            t = silencio(p["fim"], +1, atras, -0.005)
            if t is not None and nxt and "cartela" not in nxt and nxt.get("fonte") == p.get("fonte") and t > nxt["ini"]:
                t = None
            t = t if t is not None else silencio(p["fim"], -1, frente, -0.005)
            if t is not None:
                p["fim"] = round(t, 3)
    for k, p in enumerate(peds):   # folga de até 30 ms de silêncio para fora (o arredondamento a quadros não pisa na fala)
        if "cartela" in p:
            continue
        ant = peds[k - 1] if k else None
        nxt = peds[k + 1] if k + 1 < len(peds) else None
        mesmo = lambda q: q and "cartela" not in q and q.get("fonte") == p.get("fonte")
        if not p.get("costura"):
            for _ in range(3):
                v = p["ini"] - PASSO
                if v < 0 or energia.voz(v + 0.005) or energia.voz(v - PASSO + 0.005) or (mesmo(ant) and v < ant["fim"]):
                    break
                p["ini"] = round(v, 3)
        if not (nxt and nxt.get("costura")):
            for _ in range(3):
                v = p["fim"] + PASSO
                if energia.voz(v - 0.005) or energia.voz(v + PASSO - 0.005) or (mesmo(nxt) and v > nxt["ini"]):
                    break
                p["fim"] = round(v, 3)
    return peds
