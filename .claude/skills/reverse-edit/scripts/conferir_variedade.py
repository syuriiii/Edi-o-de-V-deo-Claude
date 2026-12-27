"""Acusa fórmula num roteiro do estilo palavra-no-espaco: cena repetida, ordem copiada de outro vídeo, tudo do mesmo lado.
uso: conferir_variedade.py roteiro.json [roteiro_anterior.json ...]   (o exemplo da skill entra sempre na comparação)
Aviso não é proibição: corrija ou justifique pelo roteiro."""
import sys, json, os
from difflib import SequenceMatcher
def ler(p):
    d = json.load(open(p, encoding="utf8")); return (d.get("roteiro") or d)["cenas"]
def assin(c): return c["tipo"] + ":" + "+".join(t["tipo"] for t in c.get("textos", []))
alvo = ler(sys.argv[1]); av = []
ex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../remotion/roteiros/espaco_demo.json")
for p in [ex] + sys.argv[2:]:
    if os.path.realpath(p) == os.path.realpath(sys.argv[1]): continue
    r = SequenceMatcher(None, [assin(c) for c in alvo], [assin(c) for c in ler(p)], autojunk=False).ratio()
    print(f"parecido com {os.path.basename(p)}: {r:.0%}")
    if r > .6: av.append(f"sequência quase igual à de {os.path.basename(p)} ({r:.0%}): remonte pelo conteúdo deste roteiro")
for a, b in zip(alvo, alvo[1:]):
    ta, tb = [{t["tipo"] for t in c.get("textos", [])} for c in (a, b)]
    if ta & tb: av.append(f"{b['de']:.1f}s: repete {', '.join(sorted(ta & tb))} da cena anterior")
    if a["tipo"] == b["tipo"] != "fala": av.append(f"{b['de']:.1f}s: dois '{b['tipo']}' seguidos")
    if a.get("entra") == b.get("entra") and b.get("entra") not in (None, "corte"): av.append(f"{b['de']:.1f}s: mesma entrada '{b['entra']}' em seguida")
tot = sum(c["ate"] - c["de"] for c in alvo); mundos = [c["tipo"] for c in alvo if c["tipo"] != "fala"]
for m in sorted(set(mundos)):
    if mundos.count(m) > 2: av.append(f"'{m}' aparece {mundos.count(m)} vezes")
if tot > 15 and len({t["tipo"] for c in alvo for t in c.get("textos", [])}) < 4: av.append("menos de 4 tipos de texto no vídeo")
lado = [("esq" if t["x"] < 360 else "dir") for c in alvo if c["tipo"] == "fala" for t in c.get("textos", []) if t["tipo"] in ("pilha", "linha", "mao", "selecao", "caixa")]
if len(lado) >= 4 and len(set(lado)) == 1: av.append(f"todos os blocos na fala começam do mesmo lado ({lado[0]})")
print("\n".join("⚠ " + a for a in av) or "VARIEDADE: OK"); sys.exit(bool(av))
