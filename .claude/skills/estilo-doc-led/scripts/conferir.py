#!/usr/bin/env python3
"""Acusa fórmula: compara o video.json com a receita dos vídeos anteriores (historico.json) e procura mesmice dentro do próprio vídeo.
uso: conferir.py <projeto> [--registrar "nome curto"]   (--registrar guarda a receita depois que o vídeo for aprovado; só números e tipos, nada do conteúdo)"""
import argparse, collections, difflib, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--registrar"); a = ap.parse_args()
P = os.path.expanduser(a.projeto); HF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "historico.json")
V = json.load(open(f"{P}/video.json")); J = json.load(open(f"{P}/palavras.json")); W = J["palavras"]; C = V["cenas"]; H = json.load(open(HF)) if os.path.exists(HF) else []
def t(v):
    if isinstance(v, (int, float)): return float(v)
    m = re.fullmatch(r"#(\d+)([+-][\d.]+)?", v); return W[int(m[1])]["ini"] + float(m[2] or 0)
fim = J["duracao"] + V.get("respiro", .8); T = [t(c["em"]) for c in C] + [fim]; dur = [y - x for x, y in zip(T, T[1:])]
G = [(m[1] if (m := re.match(r"\s*([GSXO]):", g)) else "N") for g in V["legendas"].split("|")]
tipo = lambda c: c.get("tipo", "cheia") + ("+pontos" if c.get("pontos") else "") + (":" + c["cor"] if c.get("cor") else "")
rec = {"abre": [tipo(c) for c in C[:3]], "fecha": tipo(C[-1]), "cenas": [tipo(c) for c in C], "entradas": [c.get("entrada", "suave") for c in C], "textos": "".join(G), "especiais": sorted({tipo(c) for c in C} - {"cheia"})}
av = []
for h in H[-6:]:
    n = h["nome"]
    if h["abre"][0] == rec["abre"][0] and rec["abre"][0] != "cheia": av.append(f"abertura igual à de '{n}' ({rec['abre'][0]})")
    s = difflib.SequenceMatcher(None, h["cenas"], rec["cenas"], autojunk=False).ratio(); x = difflib.SequenceMatcher(None, h["textos"], rec["textos"], autojunk=False).ratio()
    if s > .8 and h["especiais"] == rec["especiais"]: av.append(f"mesma sequência de cenas de '{n}' ({s:.0%})")
    if x > .85: av.append(f"mesmo desenho de texto de '{n}' ({x:.0%})")
if len(H) >= 2 and all(h["fecha"] == rec["fecha"] for h in H[-2:]): av.append(f"3º vídeo seguido fechando em {rec['fecha']}")
usos = collections.Counter((c.get("midia"), round(float(c.get("de", 0)))) for c in C if c.get("midia"))
av += [f"mesma imagem {n}x: {m} em {d}s" for (m, d), n in usos.items() if n > 1]
av += [f"cena {i} parada {d:.1f}s (só matéria, mosaico e fechamento passam de 1,6s)" for i, (c, d) in enumerate(zip(C, dur)) if d > 1.6 and c.get("tipo", "cheia") == "cheia"]
meio = [d for c, d in zip(C, dur) if c.get("tipo", "cheia") == "cheia"]
if len(meio) > 6 and (max(meio) - min(meio)) < .35: av.append("ritmo de metrônomo: todas as cenas com quase a mesma duração")
for i in range(len(G) - 1):
    if G[i] == G[i + 1] == "G": av.append(f"dois textos gigantes seguidos (grupos {i} e {i+1}): qual é o importante?")
if G and G.count("G") / len(G) > .3: av.append(f"gigante demais ({G.count('G')} de {len(G)} grupos): se tudo grita, nada grita")
e = [c.get("entrada") for c in C]
for k in ("clarao", "inverte"):
    if e.count(k) / len(C) > .4: av.append(f"'{k}' em {e.count(k)} de {len(C)} cortes: guarde para as viradas")
if not V.get("direcao"): av.append("falta 'direcao' no video.json: em 1 frase, o que este roteiro pede de diferente")
print(f"{len(C)} cenas, média {sum(dur)/len(dur):.2f}s | textos {''.join(G)} | especiais: {', '.join(rec['especiais']) or 'nenhum'}")
print("\n".join("⚠ " + x for x in av) or "sem cara de fórmula ✅")
if a.registrar:
    H = [h for h in H if h["nome"] != a.registrar] + [{"nome": a.registrar, **rec}]; json.dump(H, open(HF, "w"), ensure_ascii=False, indent=0); print("registrado em historico.json")
sys.exit(1 if av and not a.registrar else 0)
