#!/usr/bin/env python3
"""Acusa fórmula e cena sem piada num roteiro do estilo piada-visual, antes de renderizar.
   conferir_piada.py roteiro.json                      confere sozinho e contra os vídeos já feitos
   conferir_piada.py roteiro.json --salvar "Nome"      guarda depois de aprovado
Só mede forma. Se a piada é boa, quem confere é você, lendo a coluna `piada` e olhando a folha."""
import json, os, statistics as st, sys
from difflib import SequenceMatcher
HIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../styles/piada-visual/historico.json")
R = json.load(open(sys.argv[1])); R = R.get("roteiro", R); C = R["cenas"]; D = R.get("direcao", {})
hist = json.load(open(HIST)) if os.path.exists(HIST) else []
def rotulo(c):                                   # desenho conta pelas peças, para "desenho" não virar tudo igual
    f = c["fundo"]
    return f["tipo"] if f["tipo"] != "desenho" else f["mundo"] + ":" + "+".join(sorted({p.get("pose") or p["p"] for p in f["pecas"]} - {"sombra", "placa"}))
eu = dict(nome=D.get("tema", "?"), ideia=D.get("ideia", ""), cenas=[rotulo(c) for c in C], musica=os.path.basename(R.get("musica", "")))
if "--salvar" in sys.argv:
    eu["nome"] = sys.argv[sys.argv.index("--salvar") + 1]
    json.dump([h for h in hist if h["nome"] != eu["nome"]] + [eu], open(HIST, "w"), ensure_ascii=False, indent=1); print("guardado:", eu["nome"]); sys.exit()
av = [f"falta direcao.{k} (STYLE.md, seção 0)" for k in ("tema", "tom", "ideia") if not D.get(k)]
sem = [f"{c['de']:.1f}s" for c in C if not c.get("piada")]
if sem: av.append("cena sem `piada` escrita: " + ", ".join(sem))
for a, b in zip(C, C[1:]):
    if abs(a["ate"] - b["de"]) > .02: av.append(f"buraco ou sobreposição entre cenas em {a['ate']:.2f}s")
for c in C:
    if c["fundo"]["tipo"] == "print" and not c["fundo"].get("fonte", "").startswith("http"): av.append(f"manchete em {c['de']:.1f}s sem link em `fonte`")
    if c["ate"] - c["de"] > 3: av.append(f"plano de {c['ate'] - c['de']:.1f}s em {c['de']:.1f}s: longo, a não ser que o meme esteja falando")
rit = [c["ate"] - c["de"] for c in C]; med = st.median(rit)
if med > 1.4: av.append(f"mediana de {med:.2f}s por cena (referência 0,87): faltam imagens")
tx = R.get("textos", [])
if len(tx) > .45 * len(C): av.append(f"texto grande em {len(tx)} de {len(C)} cenas (referência ~1 em 4)")
pal = [p for x in tx for l in x["linhas"] for p in l["palavras"]]
if any(len(l["palavras"]) > 5 for x in tx for l in x["linhas"]): av.append("linha de texto com mais de 5 palavras: virou legenda")
tipos = {c["fundo"]["tipo"] for c in C}
if len(C) >= 12 and len(tipos) < 3: av.append("poucos universos: misture desenho, mídia, manchete, cartela…")
for h in hist:
    if h["nome"] == eu["nome"]: continue
    s = SequenceMatcher(None, h["cenas"], eu["cenas"]).ratio()
    if s > .4: av.append(f'cenas {s:.0%} iguais ao vídeo "{h["nome"]}"')
    if h["cenas"][0] == eu["cenas"][0] and eu["cenas"][0] != "midia": av.append(f'abertura igual à de "{h["nome"]}"')
    if h["musica"] and h["musica"] == eu["musica"] != "musica.mp3": av.append(f'mesma música de "{h["nome"]}"')
print(f"{len(C)} cenas · mediana {med:.2f}s · {len(tx)} textos · universos: {', '.join(sorted(tipos))}")
print("\n".join("⚠ " + a for a in av) or "SEM FÓRMULA ✅"); sys.exit(bool(av))
