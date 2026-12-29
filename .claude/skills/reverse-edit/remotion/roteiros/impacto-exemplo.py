"""Roteiro da calibração do estilo impacto-pb (reconstrução da referência "Pressure"). Serve de exemplo de SINTAXE, não de estrutura.
uso: python3 impacto-exemplo.py > roteiro.json   (mídia em public/cal/, fora do Git)"""
import json, sys
s = lambda q: round(q / 30, 4)                       # quadro -> segundo
P = lambda *a: [{"t": t, "at": s(q)} for t, q in a]   # palavras de uma linha: (texto, quadro em que aparece)
cena = lambda de, ate, fundo, *textos, **k: {"de": s(de), "ate": s(ate), "fundo": fundo, "textos": list(textos), **k}
midia = lambda n, **k: {"tipo": "midia", "src": f"cal/{n}.png", "escuro": 0, **k}
foto = lambda n, **k: {"src": f"cal/{n}.png", "escuro": 0, **k}
r = {"dur": s(831), "formato": sys.argv[1] if len(sys.argv) > 1 else "4:3", "apaga": 1.75,
 "direcao": {"tema": "pressão faz bem ao cérebro", "tom": "seco, tenso", "ideia": "o fundo vira do avesso quando a frase vira"},
 "cenas": [
  cena(0, 51, midia("fala"), {"linhas": [P(("your", 1), ("brain", 12), ("needs", 27), ("pressure", 39))]}),
  cena(51, 102, {"tipo": "mosaico", "itens": [
      foto("m0", at=s(51), c=[.25, 0, .5, .5]), foto("m1", at=s(58), c=[0, 0, .25, .25]), foto("m2", at=s(67), c=[.75, 0, .25, .25]),
      foto("m3", at=s(75), c=[0, .25, .25, .25]), foto("m4", at=s(84), c=[.75, .25, .25, .25]), foto("m5", at=s(92), c=[0, .5, .5, .5]), foto("m6", at=s(100), c=[.5, .5, .5, .5])]},
      {"linhas": [P(("PRESSURE", 51))], "tam": "g", "sombra": True}),
  cena(102, 177, midia("costas"), {"linhas": [P(("it", 118), ("needs", 118))], "tam": "p", "ate": s(140)},
      {"linhas": [P(("CONSTANT", 140)), P(("PRESSURE", 157))], "tam": "gg", "cy": .508}, entra="estrobo-giro"),
  cena(177, 228, {"tipo": "cartao", "src": "cal/cartao.png", "cima": {"t": "stress", "at": s(183)}, "baixo": {"t": "pressure", "at": s(213)}}),
  cena(228, 249, {"tipo": "branco"}, {"linhas": [P(("is", 228), ("not", 231), ("a", 237), ("bad", 243))]}),
  cena(249, 278, {"tipo": "preto"}, {"linhas": [P(("bad", 249), ("thing.", 252))]}),
  cena(278, 333, {"tipo": "branco"}, {"linhas": [P(("we", 287), ("have", 291), ("this", 296), ("thing", 302))], "tam": "p", "ate": s(308)},
      {"linhas": [P(("where", 309), ("we", 315), ("feel", 320), ("like", 330))], "tam": "p"}, entra="estrobo"),
  cena(333, 371, midia("teclado"), {"linhas": [P(("like", 333), ("stress", 338), ("is", 350))], "tam": "p", "ate": s(355)}, {"linhas": [P(("BAD", 355))], "tam": "xg"}),
  cena(371, 419, {"tipo": "rajada", "fotos": [foto(f"r{i}") for i in range(6)]}),
  cena(419, 449, {"tipo": "preto"}, {"linhas": [P(*[(t, 419) for t in "you need to relax".split()])]}),
  cena(449, 494, {"tipo": "branco"}, {"linhas": [P(*[(t, 449) for t in "you need to chill".split()])]}),
  cena(494, 546, {"tipo": "preto"}, {"linhas": [P(("“stress", 510), ("will", 521), ("kill", 526), ("you”", 534))]}),
  cena(546, 620, midia("cadeira")),
  cena(620, 648, {"tipo": "preto"}, {"linhas": [P(("NO", 630))], "tam": 62, "estouro": 2}),
  cena(648, 689, midia("final"), {"linhas": [P(("being", 650), ("bored", 662), ("will", 672), ("kill", 678), ("you.", 689))], "tam": "p"}),
  cena(689, 831, {"tipo": "branco"}, {"linhas": [P(("being", 689), ("bored", 689), ("will", 689), ("kill", 689), ("you.", 693))], "tam": "p"}),
 ]}
json.dump({"roteiro": r}, sys.stdout, ensure_ascii=False)
