#!/usr/bin/env python3
"""Acusa fórmula num roteiro do estilo arquivo-ensaio, antes de renderizar.
   conferir_arquivo.py roteiro.json            confere sozinho e contra os vídeos já feitos (historico.json)
   conferir_arquivo.py roteiro.json --salvar "Nome do vídeo"   guarda depois de aprovado
Só mede forma. Se a imagem combina com a fala, quem confere é você, lendo o plano."""
import json, os, statistics as st, sys
from collections import Counter
from difflib import SequenceMatcher
HIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../styles/arquivo-ensaio/historico.json")
R = json.load(open(sys.argv[1])); R = R.get("roteiro", R); C = R["cenas"]
hist = json.load(open(HIST)) if os.path.exists(HIST) else []
tipos = [c["fundo"]["tipo"] for c in C]; ritmo = [c["ate"] - c["de"] for c in C]
esp = [t for i, t in enumerate(tipos) if t != "midia" and (i == 0 or tipos[i - 1] != t)]
D = R.get("direcao", {})
eu = dict(nome=D.get("tema", "?"), tom=D.get("tom", "?"), abre=tipos[0], fecha=tipos[-1], cenas=esp, paleta=R.get("paleta", {}), musica=R.get("musica", ""))
if "--salvar" in sys.argv:
    eu["nome"] = sys.argv[sys.argv.index("--salvar") + 1]
    hist = [h for h in hist if h["nome"] != eu["nome"]] + [eu]
    json.dump(hist, open(HIST, "w"), ensure_ascii=False, indent=1); print("guardado:", eu["nome"]); sys.exit()
av = []
for k in ("tema", "tom", "ideia"):
    if not D.get(k): av.append(f'falta direcao.{k}: escreva a direção antes das cenas (STYLE.md, seção 0)')
hist = [h for h in hist if h["nome"] != eu["nome"]]
for h in hist[-2:]:
    for k, n in (("abre", "abertura"), ("fecha", "fechamento")):
        if h[k] == eu[k] and eu[k] != "midia": av.append(f'{n} "{eu[k]}" igual ao vídeo "{h["nome"]}"')
for h in hist:
    s = SequenceMatcher(None, h["cenas"], esp).ratio()
    if s > .55: av.append(f'ordem das cenas {s:.0%} igual ao vídeo "{h["nome"]}"')
if hist and hist[-1].get("musica") and os.path.basename(hist[-1]["musica"]) == os.path.basename(eu["musica"]) != "musica.mp3": av.append("mesma música do último vídeo")
for t, n in Counter(esp).items():
    lim = 4 if t == "trio" else max(2, round(R["dur"] / 13))
    if n > lim: av.append(f'cena "{t}" aparece {n}x (máx. {lim} nesta duração)')
ent = [c.get("entra", "corte") for c in C[1:]]; ef = [e for e in ent if e != "corte"]
if len(ef) > .4 * len(ent): av.append(f"efeito em {len(ef)} de {len(ent)} trocas: corte seco tem que ser a maioria")
for a, b in zip(ef, ef[1:]):
    if a == b: av.append(f'entrada "{a}" duas vezes seguidas'); break
gr = [x["estilo"] for c in C for x in c.get("textos", []) if x["estilo"] != "legenda"]
if len(gr) > 3 and Counter(gr).most_common(1)[0][1] > .6 * len(gr): av.append("um só estilo de texto grande domina o vídeo")
src = Counter()
def anda(o):
    if isinstance(o, dict):
        if "src" in o: src[o["src"]] += 1
        for v in o.values(): anda(v)
    elif isinstance(o, list): [anda(v) for v in o]
anda([c for c in C if c["fundo"]["tipo"] != "trio"])
rep = [s for s, n in src.items() if n > 2]
if rep: av.append("imagem usada mais de 2x: " + ", ".join(rep))
cv = st.pstdev(ritmo) / st.mean(ritmo)
if cv < .35: av.append(f"ritmo de metrônomo (variação {cv:.2f}): segure as frases fortes e acelere as listas")
print(f"{len(C)} cenas · mediana {st.median(ritmo):.2f} s · variação {cv:.2f} · {' > '.join(esp)}")
print("\n".join("⚠ " + a for a in av) or "SEM FÓRMULA ✅"); sys.exit(bool(av))
