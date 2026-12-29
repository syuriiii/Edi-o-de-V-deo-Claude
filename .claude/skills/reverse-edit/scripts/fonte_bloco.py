"""Desenha a fonte do estilo ideia-literal: "Bloco Alto" (letra altíssima, miolo quase fechado, N em forma de n).
Desenho próprio e livre, feito por código com base só em medidas (proporção, haste, miolo). Tem acentos do português.
uso: python3 -I fonte_bloco.py saida.ttf
MAIÚSCULAS = versão de cartaz (TRYING, 30). minúsculas = variantes altas de a, e, r, t (walk, terrace)."""
import sys, math
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

H, W, S, G = 1000, 202, 86, 20        # altura, largura, haste, espaço entre letras (medidos na referência)
C = W - 2 * S                          # miolo = 30
B = 74                                 # espessura horizontal

def rr(x0, y0, x1, y1, tl=0, tr=0, br=0, bl=0):
    p = []
    def arc(cx, cy, r, a0, a1):
        for i in range(13):
            a = math.radians(a0 + (a1 - a0) * i / 12); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    arc(x0 + bl, y0 + bl, bl, 180, 270) if bl else p.append((x0, y0))
    arc(x1 - br, y0 + br, br, 270, 360) if br else p.append((x1, y0))
    arc(x1 - tr, y1 - tr, tr, 0, 90) if tr else p.append((x1, y1))
    arc(x0 + tl, y1 - tl, tl, 90, 180) if tl else p.append((x0, y1))
    return Polygon(p).buffer(0)

R = 92; r = 14
def corpo(w=W, tl=R, tr=R, br=R, bl=R): return rr(0, 0, w, H, tl, tr, br, bl)
def miolo(y0=B, y1=H - B, x0=S, x1=W - S, t=1, b=1): return rr(x0, y0, x1, y1, r * t, r * t, r * b, r * b)
O = corpo().difference(miolo())
fenda = lambda y0, y1, x0=S, x1=W + 5: box(x0, y0, x1, y1)

g = {}
g["O"] = O
g["C"] = O.difference(fenda(455, 560))
g["G"] = unary_union([O.difference(fenda(500, 610)), box(S + C / 2 - 8, 440, W, 500)])
g["D"] = corpo(tl=0, bl=0, tr=70, br=70).difference(miolo())
g["Q"] = unary_union([O, Polygon([(105, 120), (150, 120), (W + 14, -60), (W - 50, -60)])])
A = corpo(tl=78, tr=78, bl=0, br=0).difference(miolo(-5, 335, b=0)).difference(miolo(405, H - B, b=0))
g["A"] = A
g["B"] = unary_union([corpo(tl=0, bl=0, tr=66, br=66).difference(miolo(B, 470)).difference(miolo(540, H - B))]).difference(Polygon([(W + 2, 475), (W + 2, 535), (W - 22, 505)]))
g["E"] = unary_union([box(0, 0, S, H), box(0, 0, 160, B), box(0, H - B, 160, H), box(0, 465, 146, 539)])
g["F"] = unary_union([box(0, 0, S, H), box(0, H - B, 160, H), box(0, 465, 146, 539)])
g["H"] = unary_union([box(0, 0, S, H), box(W - S, 0, W, H), box(0, 465, W, 539)])
g["I"] = box(0, 0, S, H)
g["J"] = unary_union([O.intersection(box(0, 0, W, 260)), box(W - S, 200, W, H)])
g["K"] = unary_union([box(0, 0, S, H), Polygon([(S, 440), (S, 590), (W - S + 4, H), (W + 6, H), (S + 34, 515), (W + 8, 0), (W - S + 2, 0)])])
g["L"] = unary_union([box(0, 0, S, H), box(0, 0, 156, B)])
n = corpo(tl=0, tr=R, bl=0, br=0).difference(miolo(-5, H - B, b=0))
g["N"] = n
g["M"] = unary_union([n, affinity.translate(corpo(tl=0, tr=R, bl=0, br=0).difference(miolo(-5, H - B, b=0)).intersection(box(S, 0, W, H + 1)), W - S), box(W - S, H - B, W + 30, H)]).buffer(0)
g["P"] = unary_union([box(0, 0, S, H), corpo(tl=0, bl=0, tr=R, br=0).intersection(box(0, 420, W, H)).difference(miolo(494, H - B))]).difference(Point(0, 0).buffer(1))
g["P"] = g["P"].difference(box(W - 46, 420, W, 466)).union(Point(W - 46, 466).buffer(46).intersection(box(0, 420, W, H)))
g["R"] = unary_union([g["P"], box(W - S, 0, W, 420), box(S, 420, W - 20, 494)]).difference(Polygon([(W + 2, 425), (W + 2, 487), (W - 20, 456)]))
s_ = O.difference(box(S, 300, W, 700)).difference(box(0, 300, W - S, 700))
def S_():
    top = O.intersection(box(0, 640, W, H)).union(box(0, 560, S, 660))
    bot = O.intersection(box(0, 0, W, 360)).union(box(W - S, 340, W, 440))
    dia = Polygon([(0, 565), (S, 600), (W, 440), (W - S, 395)])
    dia = Polygon([(0, 570), (18, 500), (W - S, 400), (W - S, 340), (W, 340), (W, 440), (W - 18, 505), (S, 602), (S, 650), (0, 650)])
    return unary_union([top, bot, dia])
g["S"] = S_()
g["T"] = unary_union([box(-0, H - B, 186, H), box(50, 0, 50 + S, H)])
g["U"] = corpo(tl=0, tr=0).difference(miolo(B, H + 5, t=0))
g["V"] = Polygon([(0, H), (S, H), (W / 2, 190), (W - S, H), (W, H), (W / 2 + 50, 0), (W / 2 - 50, 0)])
g["W"] = affinity.scale(g["M"], 1, -1, origin=(0, H / 2))
g["X"] = unary_union([Polygon([(0, H), (S, H), (W, 0), (W - S, 0)]), Polygon([(W, H), (W - S, H), (0, 0), (S, 0)])])
g["Y"] = unary_union([g["U"].intersection(box(0, 0, W, H)).difference(box(-1, -1, W + 1, 380)), box(0, 380, W, 452), box((W - S) / 2, 0, (W + S) / 2, 400)])
g["Y"] = g["Y"].difference(box(0, 380, 40, 430)).difference(box(W - 40, 380, W, 430)).union(Point(40, 430).buffer(40).intersection(box(0, 380, W, 500))).union(Point(W - 40, 430).buffer(40).intersection(box(0, 380, W, 500)))
g["Z"] = unary_union([box(0, H - B, W, H), box(0, 0, W, B), Polygon([(W - S, H - B), (W, H - B), (S, B), (0, B)])])
g["0"] = O
g["1"] = unary_union([box(48, 0, 48 + S, H), Polygon([(48, H), (48, H - 170), (0, H - 210), (0, H - 120)])])
g["2"] = unary_union([O.intersection(box(0, 640, W, H)), box(W - S, 560, W, 650), box(0, 0, S, 400), box(0, 0, W, B),
                      Polygon([(W, 565), (W - 18, 500), (S, 400), (S, 340), (0, 340), (0, 440), (18, 505), (W - S, 602), (W - S, 650), (W, 650)])])
g["3"] = unary_union([O.difference(box(-1, 330, S, 670)), box(S - 14, 465, W - 20, 539)]).difference(Polygon([(W + 2, 470), (W + 2, 534), (W - 22, 502)]))
g["4"] = Polygon([(W - S - 20, H), (W - 10, H), (W - 10, 0), (W - S - 10, 0), (W - S - 10, 190), (0, 190), (0, 270)]).union(box(0, 190, W + 14, 262)).difference(Polygon([(S - 14, 262), (W - S - 10, 262), (W - S - 10, 820)]))
g["5"] = unary_union([box(0, H - B, W - 12, H), box(0, 480, S, H), O.intersection(box(0, 0, W, 560)).difference(box(-1, 330, S, 480)), rr(0, 520, W, 594, 0, 74, 0, 0)]).difference(box(-1, 330, S, 476))
g["6"] = unary_union([O.difference(fenda(600, 700)).difference(box(S, 520, W + 1, 640)), rr(S - 5, 520, W, 594, 0, 74, 0, 0), box(W - S, 100, W, 540)])
g["7"] = unary_union([box(0, H - B, W, H), Polygon([(W - S, H), (W, H), (W, H - 120), (110, 0), (24, 0), (W - S, H - 140)])])
g["8"] = unary_union([O, box(20, 465, W - 20, 539)]).difference(Polygon([(-2, 470), (-2, 534), (20, 502)])).difference(Polygon([(W + 2, 470), (W + 2, 534), (W - 20, 502)]))
g["9"] = affinity.rotate(g["6"], 180, origin=(W / 2, H / 2))
g["$"] = unary_union([g["S"], box(W / 2 - 22, H - 5, W / 2 + 22, H + 55), box(W / 2 - 22, -55, W / 2 + 22, 5)])
g["."] = box(0, 0, S, 90); g[","] = Polygon([(0, 90), (S, 90), (S, 10), (40, -90), (0, -90), (24, 0), (0, 0)])
g["!"] = unary_union([box(0, 0, S, 90), Polygon([(0, H), (S, H), (S - 14, 170), (14, 170)])])
g["?"] = unary_union([O.intersection(box(0, 640, W, H)), box(W - S, 520, W, 650), Polygon([(W, 525), (W - 50, 420), (W / 2 + 40, 380), (W / 2 + 40, 170), (W / 2 - 44, 170), (W / 2 - 44, 440), (W - S, 530)]), box(W / 2 - 44, 0, W / 2 + 40, 90)])
g["-"] = box(0, 440, 120, 520); g[":"] = unary_union([box(0, 120, S, 210), box(0, 600, S, 690)])
g["/"] = Polygon([(0, 0), (60, 0), (170, H), (110, H)])
g["'"] = Polygon([(0, H), (S, H), (S - 26, 720), (26, 720)]); g["’"] = g["'"]
quote = g["'"]; g['"'] = unary_union([quote, affinity.translate(quote, S + 24)])
pp = affinity.scale(O, .55, .42, origin=(0, 0)); g["%"] = unary_union([affinity.translate(pp, 0, 580), affinity.translate(pp, 170, 0), Polygon([(30, 0), (80, 0), (250, H), (200, H)])])
g["+"] = unary_union([box(0, 440, 200, 520), box(60, 340, 140, 620)])
# minúsculas = maiúsculas, menos as variantes altas
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ": g[c.lower()] = g[c]
g["a"] = unary_union([box(W - S, 0, W, 900), O.intersection(box(0, 760, W, H)), box(0, 700, S, 800),
                      O.intersection(box(0, 0, W, 300)), box(0, 250, S, 480), rr(0, 480, W, 554, R * .7, 0, 0, 0)])
g["e"] = unary_union([O.difference(fenda(310, 440)), box(S - 4, 440, W, 510)])
g["r"] = unary_union([box(0, 0, S, H), corpo(tl=0, tr=R, bl=0, br=0).intersection(box(0, 640, W, H)).difference(miolo(600, H - B))])
g["t"] = unary_union([box(0, 90, S, H), O.intersection(box(0, 0, W, 200)), box(0, 760, 165, 834)])
# acentos: ficam por cima, baixinhos, para as linhas poderem encostar
top = H + 26
ac = {"agudo": Polygon([(W / 2 - 24, top), (W / 2 + 30, top), (W / 2 + 74, top + 112), (W / 2, top + 112)]),
      "circ": Polygon([(20, top), (78, top), (W / 2, top + 52), (W - 78, top), (W - 20, top), (W / 2 + 40, top + 112), (W / 2 - 40, top + 112)]),
      "til": Polygon([(12, top), (12, top + 72), (52, top + 104), (108, top + 74), (150, top + 74), (190, top + 104), (190, top + 34), (150, top), (94, top + 26), (52, top + 34)]),
      "ced": Polygon([(W / 2 - 26, 4), (W / 2 + 34, 4), (W / 2 + 34, -34), (W / 2 + 62, -72), (W / 2 + 28, -128), (W / 2 - 58, -128), (W / 2 - 58, -86), (W / 2 + 2, -86), (W / 2 + 2, -56), (W / 2 - 26, -48)])}
ac["grave"] = affinity.scale(ac["agudo"], -1, 1, origin=(W / 2, 0))
for base, tipos in {"A": {"Á": "agudo", "À": "grave", "Â": "circ", "Ã": "til"}, "E": {"É": "agudo", "Ê": "circ"}, "I": {"Í": "agudo"},
                    "O": {"Ó": "agudo", "Ô": "circ", "Õ": "til"}, "U": {"Ú": "agudo"}, "C": {"Ç": "ced"}}.items():
    for ch, t in tipos.items():
        for up in (True, False):
            bg = g[base if up else base.lower()]; dx = (bg.bounds[0] + bg.bounds[2]) / 2 - W / 2
            g[ch if up else ch.lower()] = unary_union([bg, affinity.translate(ac[t], dx)])

def desenha(geom, dx):
    pen = TTGlyphPen(None)
    geom = geom.buffer(0).simplify(.4)
    for p in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        if p.area < 60: continue
        for ring, cw in [(p.exterior, True)] + [(i, False) for i in p.interiors]:
            pts = list(ring.coords)[:-1]
            if ring.is_ccw == cw: pts = pts[::-1]
            pen.moveTo((round(pts[0][0] + dx), round(pts[0][1])))
            for q in pts[1:]: pen.lineTo((round(q[0] + dx), round(q[1])))
            pen.closePath()
    return pen.glyph()

nomes, cmap, glifos, met = [".notdef", "space"], {32: "space"}, {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}, {".notdef": (200, 0), "space": (110, 0)}
for ch, geom in g.items():
    nome = f"u{ord(ch):04X}"; nomes.append(nome); cmap[ord(ch)] = nome
    x0, _, x1, _ = geom.bounds; gl = desenha(geom, G / 2 - x0); glifos[nome] = gl; met[nome] = (round(x1 - x0 + G), round(G / 2))
fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(nomes); fb.setupCharacterMap(cmap); fb.setupGlyf(glifos)
fb.setupHorizontalMetrics(met); fb.setupHorizontalHeader(ascent=1000, descent=0)
fb.setupNameTable({"familyName": "Bloco Alto", "styleName": "Regular"}); fb.setupOS2(sTypoAscender=1000, sTypoDescender=0, sTypoLineGap=0, usWinAscent=1150, usWinDescent=140, sCapHeight=1000)
fb.setupPost(); fb.save(sys.argv[1]); print(sys.argv[1], len(g), "glifos")
