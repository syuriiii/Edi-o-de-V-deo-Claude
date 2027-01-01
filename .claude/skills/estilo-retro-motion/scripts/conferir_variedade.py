"""Acusa fórmula no roteiro: sequência copiada dos exemplos ou de outro vídeo, recurso repetido em seguida.
uso: conferir_variedade.py roteiro.json [roteiro_anterior.json ...]   (os exemplos da skill entram sempre)
Aviso não é proibição: corrija ou justifique pelo conteúdo do roteiro."""
import sys, json, pathlib
from difflib import SequenceMatcher
def ler(p): return json.loads(pathlib.Path(p).read_text())["cenas"]
def recursos(c):
    r = set() if c["tipo"] == "camadas" else {c["tipo"]}
    for l in c.get("camadas", []):
        r |= {k for k in ("fogo", "escreve", "vira", "gira") if l.get(k)}
        if l.get("linhas"): r.add("texto atrás")
        if l.get("entra") in ("pendulo", "cai"): r.add(l["entra"])
    r |= {"texto " + ("cacos" if t.get("linhas") else t.get("estilo", "serif")) for t in c.get("textos", [])}
    return r or {"só imagem"}
def assin(c): return "+".join(sorted(recursos(c)))
alvo = ler(sys.argv[1]); eu = pathlib.Path(sys.argv[1]).resolve(); av = []
for p in sorted((pathlib.Path(__file__).resolve().parent.parent / "exemplos").glob("*.json")) + [pathlib.Path(x) for x in sys.argv[2:]]:
    if p.resolve() == eu or p.read_bytes() == eu.read_bytes(): continue
    r = SequenceMatcher(None, [assin(c) for c in alvo], [assin(c) for c in ler(p)], autojunk=False).ratio()
    print(f"parecido com {p.name}: {r:.0%}")
    if r > .55: av.append(f"sequência quase igual à de {p.name} ({r:.0%}): remonte pelo conteúdo deste roteiro")
for i, (a, b) in enumerate(zip(alvo, alvo[1:]), 2):
    if assin(a) == assin(b): av.append(f"cena {i}: mesma montagem da anterior ({assin(b)})")
    if b.get("entra", "sobe") == a.get("entra", "sobe") != "corte" and i > 2: av.append(f"cena {i}: mesma transição '{b.get('entra', 'sobe')}' em seguida")
todos = [x for c in alvo for x in recursos(c)]
for x in sorted(set(todos)):
    if x in ("fogo", "escreve", "pendulo", "cai", "mesa", "vira", "polaroid", "neon", "papel", "faixa") and todos.count(x) > 2: av.append(f"'{x}' aparece em {todos.count(x)} cenas")
print("\n".join("⚠ " + a for a in av) or "VARIEDADE: OK"); sys.exit(bool(av))
