#!/usr/bin/env python3
"""Corrige os cortes a partir de trabalho/ajuste.json (revisar.py --ajustar).
1) corrigir.py <projeto> cortes   → regrava cortes.json (fim/começo certos, silêncios fora); guarda o antigo em trabalho/antes_revisao/
2) (refazer o decupado)
3) corrigir.py <projeto> tempos   → leva palavras.json e roteiro.json (se houver) para os tempos novos"""
import json, os, shutil, sys
P, acao = sys.argv[1].rstrip("/"), sys.argv[2]; B = P + "/trabalho/antes_revisao"; J = lambda p: json.load(open(p)); G = lambda p, o: json.dump(o, open(p, "w"), ensure_ascii=False, indent=1, default=float)
if acao == "cortes":
    os.makedirs(B, exist_ok=True)
    for f in ("trabalho/cortes.json", "final/decupado_relatorio.json", "trabalho/final/palavras.json", "edit/src/roteiro.json", "final/decupado.mp4", "audio/voz_tratada.wav"):
        if os.path.exists(P + "/" + f): shutil.copy(P + "/" + f, B)
    a = J(P + "/trabalho/ajuste.json"); C = a["clipes"]; W = J(P + "/trabalho/final/palavras.json")["palavras"]; N = []
    for k, c in enumerate(C):
        if not c["txt"]: N.append(dict(arq=c["arq"], ini=c["ini"], fim=c["fim"], exato=True, k=k)); continue
        ult, prox = k == len(C) - 1, C[k + 1] if k + 1 < len(C) else None
        ini = max(0, c["ini"] if k == 0 else max(c["E0"] - .05, c["lim0"])); folga = .09 if c["txt"][-1] in ".?!:" else .05
        fim = min(c["E1"] + folga, max(c["lim1"], c["E1"])); fim = max(fim, c["fim"]) if ult else fim
        if prox and prox["arq"] == c["arq"] and prox["ini"] >= c["fim"] - .05: fim = min(fim, max(c["fim"], prox["ini"]))
        ini, fim = round(ini, 3), round(fim, 3); cur = ini; first = True
        for u, v, _ in a["silencios"]:      # silêncio no meio da fala (não na borda): deixa 0,16 s
            if u < c["t"] + (.5 if k == 0 else .1) or v > c["t"] + c["d"] - .1: continue
            x, y = c["ini"] + u - c["t"] + .08, c["ini"] + v - c["t"] - .08
            if y - x < .08 or x > fim or y > fim: continue
            N.append(dict(arq=c["arq"], ini=round(cur, 3), fim=round(x, 3), exato=True, cont=not first, k=k)); cur, first = y, False
        N.append(dict(arq=c["arq"], ini=round(cur, 3), fim=fim, exato=True, cont=not first, k=k))
    G(P + "/trabalho/cortes.json", {**{q: w for q, w in J(P + "/trabalho/cortes.json").items() if q != "clipes"}, "clipes": [{q: w for q, w in n.items() if q != "k"} for n in N]}); G(B + "/donos.json", [n["k"] for n in N]); shutil.copy(P + "/trabalho/ajuste.json", B)   # o decupar grava outro ajuste.json; os tempos precisam deste
    print(os.path.basename(P), f"{sum(c['d'] for c in C):.1f}s → {sum(n['fim'] - n['ini'] for n in N):.1f}s,", len(C), "→", len(N), "pedaços")
else:
    A = J(B + "/decupado_relatorio.json")["segmentos_detalhe"]; Z = J(P + "/final/decupado_relatorio.json")["segmentos_detalhe"]; dono = J(B + "/donos.json"); assert len(Z) == len(dono), "refaça o decupado"
    ta, tz = [0.], [0.]
    for s in A: ta.append(ta[-1] + s["fim"] - s["ini"])
    for s in Z: tz.append(tz[-1] + s["fim"] - s["ini"])
    def m(t):
        k = next((i for i in range(len(A)) if t < ta[i + 1] - .005), len(A) - 1); s = A[k]["ini"] + t - ta[k]; q = [i for i, d in enumerate(dono) if d == k]
        for i in q:
            if s < Z[i]["ini"]: return tz[i]
            if s <= Z[i]["fim"]: return tz[i] + s - Z[i]["ini"]
        return tz[q[-1] + 1] + (max(0, t - ta[-1]) if k == len(A) - 1 else 0)
    W = J(B + "/palavras.json")["palavras"]; aj = J(B + "/ajuste.json")["clipes"]
    k = lambda t: next((i for i in range(len(A)) if t < ta[i + 1] - .02), len(A) - 1)
    for i, w in enumerate(W):
        kk = k(w["ini"]); ult = i + 1 == len(W) or k(W[i + 1]["ini"]) != kk; a, b = m(w["ini"]), m(w["fim"]); z = [j for j, d in enumerate(dono) if d == kk][-1]
        w["ini"], w["fim"] = round(a, 3), round(max(a + .06, tz[z] + aj[kk]["E1"] - Z[z]["ini"] if ult else b), 3)
    G(P + "/trabalho/final/palavras.json", {"palavras": W})
    if os.path.exists(B + "/roteiro.json"):
        R = J(B + "/roteiro.json"); fb = R["base_dur"]; nb = round(tz[-1] + fb - ta[-1], 3)
        def anda(o):
            if isinstance(o, dict): return {q: round(m(v), 3) if q == "at" or q.endswith("At") else anda(v) for q, v in o.items()}
            return [anda(i) for i in o] if isinstance(o, list) else o
        N = []
        for i in R["itens"]:
            j = anda(i); at = i.get("linhas", [{}])[0].get("at")
            j["de"] = round(max(0, j["linhas"][0]["at"] - (at - i["de"])), 3) if at is not None and at - i["de"] < .2 else round(m(i["de"] + .06), 3); j["ate"] = nb if i["ate"] >= ta[-1] - .02 else round(m(i["ate"]), 3); N.append(j)
        for x, y in zip(N, N[1:]):
            if x["t"] != "zoom" and y["t"] != "zoom" and x["ate"] > y["de"] - .02: x["ate"] = round(y["de"] - .02, 3)
        R["itens"] = N; R["base_dur"] = nb; G(P + "/edit/src/roteiro.json", R)
    print(os.path.basename(P), f"tempos {ta[-1]:.2f} → {tz[-1]:.2f}s")
