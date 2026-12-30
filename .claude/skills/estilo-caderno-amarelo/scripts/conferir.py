#!/usr/bin/env python3
"""Confere o roteiro antes do render: ritmo da referência, legibilidade, desenho proibido e mesmice com os vídeos já feitos.
conferir.py <projeto> [--registrar "nome"]"""
import sys, os, json, re, difflib
P = os.path.abspath(os.path.expanduser(sys.argv[1])); AQ = os.path.dirname(os.path.abspath(__file__)); HI = os.path.join(AQ, "..", "historico.json"); av = sys.argv[:]; sys.argv = ["x", P, "--so-plano"]; sys.path.insert(0, AQ)
import render as R
B, T, prob, avi = R.BL, R.DUR, [], []; seg = lambda b: (b["f1"] - b["f0"]) / 30
fr = {k: sum(seg(b) for b in B if b["fundo"] == k) / T for k in ("papel", "fala", "midia")}
print("tela: " + ", ".join(f"{k} {v:.0%}" for k, v in fr.items()) + "   (referência: papel 41%, fala 46%, mídia 12%)")
gr = [b["_g0"] / 30 for b in B if b["_g0"]]; print(f"palavra grande a cada {T/max(1,len(gr)):.1f}s (referência 1,7s); blocos: {len(B)}")
if fr["fala"] and not .2 <= fr["papel"] <= .6: avi.append(f"papel amarelo em {fr['papel']:.0%} do tempo: a referência fica perto de 40%")
if fr["papel"] and fr["fala"] > .8: avi.append("quase só a pessoa: faltam telas de papel")
tr = [0] + [b["f0"] / 30 for a, b in zip(B, B[1:]) if a["fundo"] != b["fundo"] or b.get("midia") or b.get("zoom")] + [T]; 
for x, y in zip(tr, tr[1:]):
    if y - x > 6.5: avi.append(f"{x:.1f}s a {y:.1f}s sem trocar de tela nem dar zoom ({y-x:.1f}s)")
for b in B:
    n = f"bloco {b['i']} '{b.get('t','')}'"
    if b["_g0"] and (b["f1"] - b["_g0"]) < 4: prob.append(f"{n}: a palavra grande some em {(b['f1']-b['_g0'])/30:.2f}s, não dá para ler. Junte com o bloco vizinho")
    elif b["_g0"] and b["f1"] - b["_g0"] < 7: avi.append(f"{n}: destaque de {(b['f1']-b['_g0'])/30:.2f}s, só vale em rajada de palavras")
    for g in b["g"]:
        for ln in g:
            t = " ".join(m for m, _ in ln[1])
            if ln[0] and len(t) > 13: avi.append(f"{n}: destaque longo demais ({len(t)} letras)")
            if not ln[0] and not b["legenda"] and len(t) > 30: avi.append(f"{n}: linha pequena com {len(t)} letras vai encolher muito")
    for d in b.get("desenhos", []):
        if re.search("diab|demon|capeta|caveira|mal", d.lower()): prob.append(f"{n}: desenho proibido ({d})")
rec = [k for k in ("circulo", "icone", "topo", "recorte", "atras", "fonte", "zoom") if any(b.get(k) for b in B)] + (["estica"] if any(isinstance(b.get("alt"), list) for b in B) else [])
print("recursos usados:", ", ".join(rec) or "nenhum")
if len(rec) < 3: avi.append("menos de 3 recursos (ícone atrás, topo, recorte, palavra atrás, esticada, zoom, fonte temática, desenhos): vai ficar só legenda")
if R.V.get("virada") is None: avi.append('sem "virada": escolha a palavra em que o vídeo passa a falar com quem assiste; a batida entra nela')
elif not .3 <= json.load(open(f"{P}/eventos.json"))["virada"] / T <= .75: avi.append("a virada está muito no começo ou no fim (na referência, 55%)")
cod = " ".join(b["fundo"][0] + ("G" if b["_g0"] else "p") + "".join(k[0] for k in ("circulo", "icone", "topo", "recorte", "atras") if b.get(k)) for b in B)
H = json.load(open(HI)) if os.path.exists(HI) else []
for h in H:
    s = difflib.SequenceMatcher(None, cod.split(), h["cod"].split()).ratio()
    if s > .75 and h["nome"] != R.V.get("nome"): avi.append(f"sequência {s:.0%} igual ao vídeo '{h['nome']}': mude ordem, abertura ou recursos")
print("\n".join(["PROBLEMA: " + p for p in prob] + ["aviso: " + p for p in avi]) or "tudo certo"); print(f"PROBLEMAS: {len(prob)}")
if "--registrar" in av: nm = av[av.index("--registrar") + 1]; json.dump([h for h in H if h["nome"] != nm] + [{"nome": nm, "cod": cod, "recursos": rec}], open(HI, "w"), ensure_ascii=False, indent=1); print("registrado")
sys.exit(1 if prob else 0)
