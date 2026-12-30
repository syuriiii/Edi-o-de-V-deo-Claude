"""Virais Grotesk = Inter Display (OFL) com o "l" de rabinho (cv05) e um "q" novo, com o mesmo rabinho para a direita.
uso: montar_grotesk.py <pasta com InterDisplay-*.woff2> <saida>"""
import sys,os,re
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
import pathops
src,out=sys.argv[1:]; os.makedirs(out,exist_ok=True)
for w in 'Light Regular Medium SemiBold Bold ExtraBold Black LightItalic Italic MediumItalic SemiBoldItalic BoldItalic ExtraBoldItalic BlackItalic'.split():
    f=TTFont(f'{src}/InterDisplay-{w}.woff2'); gs=f.getGlyphSet(); cm=f.getBestCmap(); L=cm[ord('l')]; Q=cm[ord('q')]
    alt=[g for g in f.getGlyphOrder() if re.match(r'l\.(ss02|cv05|disamb|tail|alt|1)?$',g) or g in('l.ss02',)]
    if not alt:
        for fr in f['GSUB'].table.FeatureList.FeatureRecord:
            if fr.FeatureTag=='cv05':
                for li in fr.Feature.LookupListIndex:
                    for st in f['GSUB'].table.LookupList.Lookup[li].SubTable:
                        st=getattr(st,'ExtSubTable',st); alt=[st.mapping.get(L)] if getattr(st,'mapping',None) and L in st.mapping else alt
    la=alt[0]
    def path(g,dx=0,dy=0):
        r=DecomposingRecordingPen(gs); gs[g].draw(r); p=pathops.Path(); r.replay(TransformPen(p.getPen(glyphSet=gs),(1,0,0,1,dx,dy))); return p
    def b(p): return p.bounds
    q=path(Q); l0=path(L); qb,lb=b(q),b(l0); desc=qb[1]
    # alinha a haste do l (na base) com a haste do q (na base): recorte fino perto do pé
    def foot(p,y):
        r=pathops.Path(); pn=r.getPen(); pn.moveTo((-3000,y));pn.lineTo((5000,y));pn.lineTo((5000,y+12));pn.lineTo((-3000,y+12));pn.closePath()
        return pathops.op(p,r,pathops.PathOp.INTERSECTION).bounds
    fq=foot(q,desc+4); fl=foot(l0,lb[1]+4); t=path(la,fq[2]-fl[2],desc-lb[1])
    r=pathops.Path(); pn=r.getPen(); y=-10; pn.moveTo((-3000,-3000));pn.lineTo((-3000,y));pn.lineTo((5000,y));pn.lineTo((5000,-3000));pn.closePath()
    top=pathops.op(q,r,pathops.PathOp.DIFFERENCE); r2=pathops.op(t,r,pathops.PathOp.INTERSECTION)
    n=pathops.op(top,r2,pathops.PathOp.UNION)
    tp=TTGlyphPen(None); n.draw(Cu2QuPen(tp,1.0)); f['glyf'][Q]=tp.glyph(); f['hmtx'][Q]=(f['hmtx'][Q][0],int(n.bounds[0]))
    f['glyf'][L]=f['glyf'][la]; f['hmtx'][L]=(f['hmtx'][la][0],f['hmtx'][la][1])
    for t_ in f['name'].names:
        s=str(t_)
        if t_.nameID in(1,3,4,6,16): f['name'].setName(s.replace('InterDisplay','ViraisGrotesk').replace('Inter Display','Virais Grotesk').replace('Inter','Virais Grotesk'),t_.nameID,t_.platformID,t_.platEncID,t_.langID)
    for k in('DSIG',): 
        if k in f: del f[k]
    f.flavor=None; f.save(f'{out}/ViraisGrotesk-{w}.ttf')
print('ok',la)
