import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
S='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-vox/scripts'; sys.path.insert(0,S)
import vox; _r=vox.recorte
def recorte(a,b): return _r(a,b,(226,238,246))
R=np.random.default_rng(5)
def le(p): return cv2.imread(p,-1)
def apara(a,m=6):
    y,x=np.where(a[...,3]>20); return a[max(0,y.min()-m):y.max()+m,max(0,x.min()-m):x.max()+m]
def larg(a,w): return cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA if a.shape[1]>w else cv2.INTER_LANCZOS4)
def reticula(a,p=5,f=.30):  # pontinhos de impressao, so de leve
    h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; u=(x+y)*np.pi/p/1.414; v=(x-y)*np.pi/p/1.414
    d=(np.cos(u)*np.cos(v)+1)/2; o=a.copy(); g=a[...,:3].astype('f4'); lum=g.mean(2)/255
    k=1-f*np.clip((d-lum)*3,0,1); o[...,:3]=(g*k[...,None]).clip(0,255); return o
def cor(a,sat=1.12,con=1.1,quente=0):
    h=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV).astype('f4'); h[...,1]=(h[...,1]*sat).clip(0,255)
    g=cv2.cvtColor(h.astype('uint8'),cv2.COLOR_HSV2BGR).astype('f4'); g=(g-128)*con+128; g[...,2]*=1+quente; g[...,0]*=1-quente
    o=a.copy(); o[...,:3]=g.clip(0,255); return o
def salva(n,a): cv2.imwrite(f'img/{n}.png',a); print(n,a.shape)
for n,w,b in [('celular',560,12),('ukulele',420,11),('colar',900,10),('metro',1150,13),('tenis',900,11),('bolo',900,12),('livro',760,12)]:
    salva(n,recorte(reticula(cor(larg(apara(le(f'cut/{n}.png')),w)),5,.2),b))
l=le('cut/logo.png'); salva('logo',larg(apara(l),1000))
# icone da curtida: miolo da logo oficial
a=le('gen/logo.png'); print('logo src',a.shape)
def poli(src,pts,suav=2):
    m=np.zeros(src.shape[:2],'uint8'); cv2.fillPoly(m,[np.int32(pts)],255,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),suav); return np.dstack([src[...,:3],m])
# templo inteiro (foto do site oficial): mascara reta da fachada
t=cv2.resize(cv2.imread('web/t1.jpg'),None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4)
al=cv2.resize(cv2.imread('cut/t1.png',-1)[...,3],(t.shape[1],t.shape[0]))
P=lambda L:[(x*4,y*4) for x,y in L]
corpo=poli(t,P([(46,118),(434,118),(429,142),(424,146),(424,306),(57,306),(57,146),(50,142)]),1.5)
m=corpo[...,3]; topo=al.copy(); topo[int(122*4):]=0; m=np.maximum(m,np.where(topo>90,255,0).astype('uint8')); corpo[...,3]=m
g=corpo[...,:3].astype('f4'); lo=cv2.GaussianBlur(g,(0,0),160); g=(g-lo*.45)*1.35+38; corpo[...,:3]=g.clip(0,255)
salva('templo',recorte(reticula(cor(larg(apara(corpo),1200),1.0,1.12,.05),6,.3),12))
# galera 2026
q=cv2.resize(cv2.imread('web/luau1.jpg'),None,fx=2.4,fy=2.4,interpolation=cv2.INTER_LANCZOS4); k=2.4/2
pts=[(66,470),(250,462),(440,474),(640,482),(760,480),(900,500),(1100,508),(1300,520),(1600,540),(1600,1066),(150,1066),(100,960),(66,640)]
xs=np.array([p for p in pts],'f4')*k
topo=[(x,np.interp(x,[p[0] for p in xs[:9]],[p[1] for p in xs[:9]])+R.uniform(-7,7)) for x in range(int(66*k),int(1600*k),22)]
salva('galera',recorte(reticula(cor(poli(q,topo+[tuple(p) for p in xs[9:]]),1.15,1.1,.04),6,.25),11))
cv2.imwrite('img/foto26.jpg',cor(np.dstack([q,np.full(q.shape[:2],255,'uint8')]),1.12,1.08,.03)[:,int(130*k):int(1590*k),:3])
e=cv2.resize(cv2.imread('web/luau2.jpg'),None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4); cv2.imwrite('img/entrada26.jpg',e)
p=cv2.imread('web/temploperto.png'); cv2.imwrite('img/perto.jpg',cor(np.dstack([p,np.full(p.shape[:2],255,'uint8')]),1.1,1.12,.1)[...,:3])
cv2.imwrite('img/havai.jpg',reticula(cor(np.dstack([cv2.imread('gen/havai.png')[60:-60,50:-50],]),1.15,1.05),6,.2))
