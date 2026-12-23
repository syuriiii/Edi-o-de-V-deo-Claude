#!/usr/bin/env python3
"""Depois de esticar/encurtar clipes no cortes.json e refazer o decupado (mesma quantidade de clipes), leva palavras.json,
respiros.json e roteiro.json para os tempos novos. Uso: reposicionar.py <projeto> <relatorio_antigo.json>"""
import json, sys
P, old = sys.argv[1:3]; seg = lambda p: json.load(open(p))["segmentos_detalhe"]
A, B = seg(old), seg(P + "/final/decupado_relatorio.json"); assert len(A) == len(B)
def ac(S):
    t, o = 0.0, []
    for s in S: o.append((t, t + s["fim"] - s["ini"])); t = o[-1][1]
    return o
a, b = ac(A), ac(B); par = list(zip(a, b, A, B)); passo = 1e9
def m(t, eps=0.0):
    for (u, v), (x, y), s, z in par:
        if t < v - eps or v == a[-1][1]: return x + (t - u) + (s["ini"] - z["ini"])
def idx(t): return next((i for i, (u, v) in enumerate(a) if t < v), len(a) - 1)
q = P + "/trabalho/final/palavras.json"; W = json.load(open(q))["palavras"]
for i, w in enumerate(W):
    k = idx(w["ini"]); d = w["fim"] - w["ini"]; ult = i + 1 == len(W) or idx(W[i + 1]["ini"]) != k; w["ini"] = round(m(w["ini"]), 3)
    mais = (B[k]["fim"] - B[k]["ini"]) - (A[k]["fim"] - A[k]["ini"]); w["fim"] = round(b[k][1] - .03 if ult and mais > .03 else w["ini"] + d, 3)
json.dump({"palavras": W}, open(q, "w"), ensure_ascii=False, indent=1)
q = P + "/trabalho/respiros.json"; R = json.load(open(q)); M = []
for u, v in R["mudo"]:
    k = idx(u + .01); cresceu = (B[k]["fim"] - B[k]["ini"]) - (A[k]["fim"] - A[k]["ini"]) > .03
    if cresceu and v > a[k][1] - .05: continue          # era silêncio no fim do clipe que agora tem voz
    M.append([round(m(u), 3), round(m(v - .005) + .005, 3) if v < 90 else v])
R["mudo"] = M; json.dump(R, open(q, "w"), indent=1)
q = P + "/edit/src/roteiro.json"; R = json.load(open(q)); fimbase = R["base_dur"]
def anda(o):
    if isinstance(o, dict): return {k: round(m(v), 3) if k == "at" or k.endswith("At") else anda(v) for k, v in o.items()}
    return [anda(i) for i in o] if isinstance(o, list) else o
N = []
for i in R["itens"]:
    j = anda(i); at = i.get("linhas", [{}])[0].get("at")
    j["de"] = round(j["linhas"][0]["at"] - (at - i["de"]), 3) if at is not None and at - i["de"] < .2 else round(m(i["de"], .07), 3)
    fim = a[-1][1]; j["ate"] = round(b[-1][1] + (i["ate"] - fim), 3) if i["ate"] >= fim - .02 else round(m(i["ate"]), 3); N.append(j)
for x, y in zip(N, N[1:]):
    if x["t"] != "zoom" and y["t"] != "zoom" and x["ate"] > y["de"]: x["ate"] = round(y["de"] - .02, 3)
R["itens"] = N; R["base_dur"] = round(fimbase + b[-1][1] - a[-1][1], 3); json.dump(R, open(q, "w"), ensure_ascii=False, indent=1)
print(P, "reposicionado:", round(a[-1][1], 2), "→", round(b[-1][1], 2), "s")
