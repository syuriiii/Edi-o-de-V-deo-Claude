#!/usr/bin/env python3
"""CONSERTO AUTOMÁTICO DOS CORTES — roda sozinho dentro do `editar.py decupar`, antes do render.

  consertar_cortes.py <cortes.json> --frases frases.json --saida cortes_ok.json [--max-pausa .30] [--respiro .12]

Não importa como o corte foi escolhido (ID de frase, cortes-auto ou tempo à mão): aqui cada borda é refeita pelo SOM.
  - começo e fim vão até a palavra inteira (consoante, "s", vogal final sussurrada), sem entrar na fala que ficou de fora;
  - silêncio e respiração do começo, do fim e do meio saem, deixando só o respiro natural;
  - nenhuma palavra escolhida se perde (se a voz não foi achada nela, vale o tempo do Whisper).
Exceções, no clipe: "fixo_ini"/"fixo_fim": true (borda escolhida ouvindo) e "manter_pausa": true (pausa/respiração que
deve ficar, porque tirar soa pior ou é emoção/abraço/aplauso).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fala import Fala  # noqa: E402

PRE, POS = 0.06, 0.10      # folga antes/depois da fala medida


def consertar(D, F, max_pausa=0.30, respiro=0.12, cauda=0.0):
    from renderizar import resolver
    ref = {f["arq"]: f for f in F["frases"]}
    pal = {}
    for f in F["frases"]:
        pal.setdefault(f["arq"], []).extend(f["palavras"])
    for v in pal.values():
        v.sort(key=lambda w: w["ini"])
    pecas = []
    for c in D["clipes"]:
        extra = {k: c[k] for k in ("rot", "zx", "cx", "cy", "nota", "fixo_ini", "fixo_fim", "manter_pausa") if k in c}
        for r in resolver([c], F)[0]:
            ws = r["palavras"] if "frase" in c else \
                [w for w in pal[r["arq"]] if r["ini"] - .03 <= (w["ini"] + min(w["fim"], w["ini"] + .4)) / 2 <= r["fim"] + .03]
            pecas.append({"arq": r["arq"], "ini": r["ini"], "fim": r["fim"], "ws": ws, "nota": r["nota"], **extra})
    usadas = {(p["arq"], w["ini"]) for p in pecas for w in p["ws"]}
    saida, notas, emendas = [], [], []
    for n, p in enumerate(pecas):
        fl = Fala.de(ref[p["arq"]]["audio"]); k = p["arq"]
        extra = {x: p[x] for x in ("rot", "zx", "cx", "cy", "nota") if x in p}
        if not p["ws"]:   # clipe sem fala (abraço, plano solto): entra como está
            saida.append({"arq": k, "ini": p["ini"], "fim": p["fim"], "exato": True, **extra}); continue
        w0, w1 = p["ws"][0], p["ws"][-1]
        fora = [w for w in pal[k] if (k, w["ini"]) not in usadas]
        antes = max([w["ini"] + min(w["fim"] - w["ini"], .45) for w in fora if w["ini"] < w0["ini"]] or [0])
        depois = min([w["ini"] for w in fora if w["ini"] > w1["ini"]] or [fl.dur])
        # vizinha escolhida no mesmo take: não repetir o pedaço dela
        if n and pecas[n - 1]["arq"] == k and pecas[n - 1]["ws"] and pecas[n - 1]["ws"][-1]["ini"] < w0["ini"]:
            antes = max(antes, saida[-1]["fim"])
        if n + 1 < len(pecas) and pecas[n + 1]["arq"] == k and pecas[n + 1]["ws"] and pecas[n + 1]["ws"][0]["ini"] > w1["ini"]:
            depois = min(depois, pecas[n + 1]["ws"][0]["ini"])
        a0 = max(antes, w0["ini"] - .60); b0 = min(depois, max(w1["fim"], w1["ini"] + .1) + .50, fl.dur)
        il = [list(x) for x in fl.ilhas(a0, b0)]
        # cada palavra escolhida tem de estar em alguma ilha; ilha sem palavra escolhida (som solto) sai
        for w in p["ws"]:
            m0, m1 = w["ini"], max(w["ini"] + .06, min(w["fim"], w["ini"] + .35))
            # (o Whisper costuma marcar o começo cedo: vale qualquer ilha até o fim da palavra)
            if not any(x < max(m1, w["fim"]) and y > m0 for x, y in il):
                il.append([m0, m1])
        il.sort()
        # fica só a ilha de cada palavra escolhida (a vizinha descartada não deixa rabo); sem contato direto, a mais próxima
        fica = set()
        for w in p["ws"]:
            d = [i for i, x in enumerate(il) if x[0] < w["fim"] - .01 and x[1] > w["ini"] + .01]
            fica.update(d or [i for i, x in enumerate(il) if x[0] < w["fim"] + .12 and x[1] > w["ini"] - .12])
        il = [x for i, x in enumerate(il) if i in fica]
        # resto baixo de outra palavra/estalo antes da 1ª palavra, separado por 70 ms+ de nada: não entra
        resto = False
        q0, q1 = int(il[0][0] * 100), int((w0["ini"] - .10) * 100)
        for q in range(q1, q0 + 7, -1):
            if not fl.ativo[q - 7:q].any() and fl.db[q0:q - 7].max(initial=-99) < fl.sp - 14:
                il[0][0] = q / 100; resto = True; break
        # som que continua muito depois da última palavra (outra voz, bastidor): pára no ponto mais baixo logo após ela
        if il[-1][1] > w1["fim"] + .20:
            i0, i1 = int((w1["fim"] - .05) * 100), min(len(fl.db), int((w1["fim"] + .35) * 100))
            if i1 > i0 and fl.db[i0:i1].min() < fl.sp - 22:
                il[-1][1] = max(il[-1][0] + .06, (i0 + int(fl.db[i0:i1].argmin())) / 100)
        # a fala é emendada com uma palavra que ficou de fora: o corte ali é inevitável (vai registrado p/ a conferência)
        em_i = not resto and any(x < il[0][0] - .05 and y > il[0][0] + .02 for x, y in fl.ilhas(max(0, il[0][0] - 1), il[0][0] + .3))
        em_f = any(x < il[-1][1] - .02 and y > il[-1][1] + .05 for x, y in fl.ilhas(max(0, il[-1][1] - .3), min(fl.dur, il[-1][1] + 1)))
        g = []
        for x in il:
            if g and (p.get("manter_pausa") or x[0] - g[-1][1] <= max_pausa):
                g[-1][1] = max(g[-1][1], x[1])
            else:
                g.append(x)
        for i, (x, y) in enumerate(g):
            ini = max(a0, x - (PRE if i == 0 else respiro / 2)); fim = min(b0, y + (POS if i == len(g) - 1 else respiro / 2))
            if i == 0 and p.get("fixo_ini"):
                ini = p["ini"]
            if i == len(g) - 1 and p.get("fixo_fim"):
                fim = p["fim"]
            if fim - ini > .08:
                saida.append({"arq": k, "ini": round(ini, 3), "fim": round(fim, 3), "exato": True, **extra})
                if i == 0 and resto:
                    saida[-1]["resto_ini"] = True   # só som baixo, separado da palavra, ficou de fora
                em = ("ini " if i == 0 and em_i and not p.get("fixo_ini") else "") + ("fim" if i == len(g) - 1 and em_f and not p.get("fixo_fim") else "")
                if em:
                    saida[-1]["emenda"] = em
                    fora_txt = " / ".join(filter(None, [f"antes de \"{w0['w']}\"" if "ini" in em else "", f"depois de \"{w1['w']}\"" if "fim" in em else ""]))
                    emendas.append(f"take {k}: fala emendada {fora_txt}")
        di, df = saida[-len(g)]["ini"] - p["ini"], saida[-1]["fim"] - p["fim"]
        pausa = sum(b[0] - a[1] for a, b in zip(g, g[1:]))
        if abs(di) > .1 or abs(df) > .1 or pausa > .1:
            notas.append(f"take {k} \"{w0['w']} … {w1['w']}\": começo {di:+.2f}s, fim {df:+.2f}s"
                         + (f", {pausa:.2f}s de pausa/respiração tirados do meio" if pausa else ""))
    # respiro no fim do vídeo: segue o bruto depois da última palavra, sem alcançar outra fala
    if cauda and pecas and pecas[-1]["ws"] and not pecas[-1].get("fixo_fim") and "fim" not in saida[-1].get("emenda", ""):
        s = saida[-1]; fl = Fala.de(ref[s["arq"]]["audio"])
        seg = [x for x, _ in fl.ilhas(s["fim"], min(fl.dur, s["fim"] + cauda + .3)) if x > s["fim"] + .05]
        s["fim"] = round(max(s["fim"], min([s["fim"] - POS + cauda, fl.dur] + [x - .08 for x in seg])), 3)
    notas += [x + " com palavra que ficou de fora — se soar cortado, escolha outra take ou inclua a palavra" for x in emendas]
    return {**D, "clipes": saida}, notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cortes"); ap.add_argument("--frases", required=True); ap.add_argument("--saida", required=True)
    ap.add_argument("--max-pausa", type=float, default=.30); ap.add_argument("--respiro", type=float, default=.12)
    ap.add_argument("--cauda", type=float, default=0.0, help="respiro depois da última palavra do vídeo")
    a, _ = ap.parse_known_args()
    out, notas = consertar(json.load(open(a.cortes)), json.load(open(a.frases)), a.max_pausa, a.respiro, a.cauda)
    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(f"conserto automático: {len(out['clipes'])} trechos, {len(notas)} ajuste(s) relevante(s)")
    for x in notas[:30]:
        print("  ", x)


if __name__ == "__main__":
    main()
