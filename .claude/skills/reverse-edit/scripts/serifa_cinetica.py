"""Playfair Display Italic 500 (OFL) -> numerais alinhados por padrão + ponto final quadrado e inclinado, como na referência.
uso: python3 serifa_cinetica.py entrada.ttf saida.ttf"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
f=TTFont(sys.argv[1]); go=f.getGlyphOrder(); cm={}
for r in f["GSUB"].table.FeatureList.FeatureRecord:
    if r.FeatureTag=="lnum":
        for li in r.Feature.LookupListIndex:
            for st in f["GSUB"].table.LookupList.Lookup[li].SubTable:
                st=getattr(st,"ExtSubTable",st); cm.update(getattr(st,"mapping",{}))
print("lnum:",len(cm))
for t in f["cmap"].tables:
    for c,g in list(t.cmap.items()):
        if g in cm: t.cmap[c]=cm[g]
g="period"; b=f["glyf"][g]; b.recalcBounds(f["glyf"]); w=b.xMax-b.xMin; h=round(w*.86); s=round(h*.36)
p=TTGlyphPen(None); x=b.xMin-s//2
p.moveTo((x,0)); p.lineTo((x+s,h)); p.lineTo((x+s+w,h)); p.lineTo((x+w,0)); p.closePath(); f["glyf"][g]=p.glyph()
for n in f["name"].names:
    if n.nameID in(1,4,16): n.string="Serifa Cinetica"
    if n.nameID==6: n.string="SerifaCinetica-Italic"
f.save(sys.argv[2])
