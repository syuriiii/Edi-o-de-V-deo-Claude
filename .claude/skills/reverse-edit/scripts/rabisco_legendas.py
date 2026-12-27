"""Legendas do estilo rabisco-papel a partir da transcrição por palavra.
uso: rabisco_legendas.py words.json roteiro.json  -> grava roteiro["legendas"] (1 a 3 palavras, até 16 letras, nunca atravessa troca de plano)
Não legenda plano "papel" que já escreve a frase na tela (tem camada linha/palavra e não tem "legenda": true) nem plano "final"."""
import sys, json
wj, rj = sys.argv[1:3]
W = json.load(open(wj))["words"]; D = json.load(open(rj)); R = D["roteiro"]
def plano(t): return next((p for p in R["planos"] if p["de"] <= t < p["ate"]), None)
def muda(p): return p is None or p["tipo"] == "final" or (p["tipo"] == "papel" and not p.get("legenda") and any(c["tipo"] in ("linha", "palavra") for c in p["camadas"]))
out, g = [], []
def fecha():
    if g: out.append({"de": round(g[0]["s"], 2), "ate": round(g[-1]["e"], 2), "w": " ".join(x["w"].strip(".,;:!…\"") for x in g), "_p": id(plano(g[0]["s"]))})
    g.clear()
for w in W:
    if not w["w"].strip(".,;:!…\"- "): continue
    p = plano(w["s"])
    if muda(p): fecha(); continue
    if g and (id(p) != id(plano(g[0]["s"])) or len(g) == 3 or len(" ".join(x["w"] for x in g + [w])) > 16 or g[-1]["w"][-1] in ".,?!;:" or w["s"] - g[-1]["e"] > 0.35): fecha()
    g.append(w)
fecha()
for a, b in zip(out, out[1:] + [None]):  # segura até a próxima (sem piscar), sem passar do plano nem de 0,6 s de silêncio
    fim = plano(a["de"])["ate"]; prox = b["de"] if b else fim
    a["ate"] = round(min(fim, prox, a["ate"] + 0.6), 2); a.pop("_p")
R["legendas"] = out; json.dump(D, open(rj, "w"), ensure_ascii=False, indent=1); print(len(out), "legendas:", " | ".join(x["w"] for x in out))
