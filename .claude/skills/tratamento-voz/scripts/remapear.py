#!/usr/bin/env python3
"""Depois do respiros.py + decupar: leva palavras.json e o roteiro.json do Remotion para os tempos novos.
Uso: python3 remapear.py <projeto>   (rodar logo depois de gerar o roteiro.json com os tempos antigos)"""
import json, os, shutil, sys
P = sys.argv[1]; M = json.load(open(P + "/trabalho/respiros.json"))["mapa"]
def m(z):
    for u, v, k in M:
        if z < u: return k
        if z <= v: return k + z - u
    return M[-1][2] + z - M[-1][0]
q = P + "/trabalho/final/palavras.json"; antes = P + "/trabalho/palavras_antes.json"
if not os.path.exists(antes): shutil.copy(q, antes)
W = json.load(open(antes))["palavras"]
for w in W: w["ini"], w["fim"] = round(m(w["ini"]), 3), round(m(w["fim"]), 3)
json.dump({"palavras": W}, open(q, "w"), ensure_ascii=False, indent=1)
r = P + "/edit/src/roteiro.json"; R = json.load(open(r))
def anda(o):
    if isinstance(o, dict): return {k: round(m(v), 3) if k in ("de", "ate", "at", "caixaAt", "botaoAt", "fechaAt") else anda(v) for k, v in o.items()}
    return [anda(i) for i in o] if isinstance(o, list) else o
R["itens"] = anda(R["itens"]); R["itens"][-1]["ate"] = min(R["itens"][-1]["ate"], R["base_dur"])
json.dump(R, open(r, "w"), ensure_ascii=False, indent=1); print("remapeado; base_dur", R["base_dur"])
