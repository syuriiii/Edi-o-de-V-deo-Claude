# letras e logo oficial viram contornos para o 3D (json: {glifos:{fonte:{c:{a:avanco,s:[{o,h}]}}},logo:[...]})
# rode dentro da pasta do projeto; logo branca com transparencia em kit/logo_branca.png
import json,cv2,numpy as np
from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont as iv; from fontTools.pens.basePen import BasePen
class Pn(BasePen):
    def __init__(s,g): super().__init__(g); s.c=[]
    def _moveTo(s,p): s.c.append([p])
    def _lineTo(s,p): s.c[-1].append(p)
    def _curveToOne(s,a,b,c):
        p=s.c[-1][-1]
        for k in range(1,13): t=k/12; s.c[-1].append(tuple((1-t)**3*p[i]+3*(1-t)**2*t*a[i]+3*(1-t)*t*t*b[i]+t**3*c[i] for i in(0,1)))
    def _qCurveToOne(s,a,c):
        p=s.c[-1][-1]
        for k in range(1,11): t=k/10; s.c[-1].append(tuple((1-t)**2*p[i]+2*(1-t)*t*a[i]+t*t*c[i] for i in(0,1)))
ar=lambda c: .5*sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))
def limpa(c):
    o=[]
    for p in c:
        if not o or abs(p[0]-o[-1][0])+abs(p[1]-o[-1][1])>1e-4: o.append((round(p[0],5),round(p[1],5)))
    if abs(o[0][0]-o[-1][0])+abs(o[0][1]-o[-1][1])<1e-4: o.pop()
    return o
def dentro(p,c): return cv2.pointPolygonTest(np.float32(c).reshape(-1,1,2),(float(p[0]),float(p[1])),False)>0
def formas(cs):
    cs=[c for c in map(limpa,cs) if len(c)>2]; ext=[c for c in cs if sum(dentro(c[0],d) for d in cs if d is not c)%2==0]
    return [dict(o=e,h=[c for c in cs if c not in ext and dentro(c[0],e)]) for e in ext]
G={}
for nome,arq,w,ch in(('fina','Cinzel',400,'0123456789.ABCDEFGHIJKLMNOPQRSTUVZÉÇÃÓÚÊÍÁ?'),('forte','Cinzel',900,'0123456789.ABCDEFGHIJKLMNOPQRSTUVZÉÇÃÓÚÊÍÁ?'),('dial','Montserrat',700,'0123456789')):
    f=iv(TTFont(f'fontes/{arq}.ttf'),{'wght':w}); gs=f.getGlyphSet(); m=f.getBestCmap(); u=f['head'].unitsPerEm; G[nome]={}
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    import pathops
    for c in ch:
        g=m[ord(c)]; pt=pathops.Path(); gs[g].draw(pt.getPen(glyphSet=gs)); pt.simplify(); p=Pn(gs); pt.draw(p); G[nome][c]=dict(a=gs[g].width/u,s=formas([[(x/u,y/u) for x,y in k] for k in p.c]))
i=cv2.imread('kit/logo_branca.png',-1)[...,3]; ys,xs=np.where(i>60); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); i=cv2.copyMakeBorder(i[y0:y1+1,x0:x1+1],20,20,20,20,cv2.BORDER_CONSTANT); i=cv2.GaussianBlur(i,(0,0),2.2); L=x1-x0
cs,_=cv2.findContours((i>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); K=[]
for c in cs:
    if cv2.contourArea(c)<400: continue
    c=c[:,0].astype(float); n=len(c); s=np.stack([np.convolve(np.r_[c[-6:,k],c[:,k],c[:6,k]],np.ones(7)/7,'same')[6:-6] for k in(0,1)],1)
    a=cv2.approxPolyDP(s.astype(np.float32).reshape(-1,1,2),1.1,True)[:,0]; K.append([((x-20-L/2)/L,-(y-20-(y1-y0)/2)/L) for x,y in a])
G['logo']=formas(K); print('logo',len(G['logo']),[len(s['o']) for s in G['logo']],[len(s['h']) for s in G['logo']]); json.dump(G,open('rm/src/glifos.json','w'),separators=(',',':'))
