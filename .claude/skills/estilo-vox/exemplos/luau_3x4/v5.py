from base import *; from base import _m
es,bm,an,q15,mi,ol,on,te,sa,ea,lu,ac=map(w,(.48,.9,1.94,2.4,2.68,3.6,4.22,5.06,5.7,6.76,7.32,7.52)); FIM=w(8.25)
@memo
def placa():
    a=np.zeros((250,980,4),'uint8'); a[...]=(238,44,44,255); a[176:]=(250,248,244,255); colar(a,aparar(texto('BRESSER-MOOCA',118,(255,255,255),'Anton-Regular.ttf')),490,90); colar(a,aparar(texto('Metrô · Linha 3-Vermelha',42,PRETO)),490,213); return sombra(recorte(a,8),10,14,16,.5)
@memo
def trilho():
    a=rgba((58,50,66),900,1500,6); 
    for i in range(9): y=int(60+i*i*11); cv2.rectangle(a,(int(750-160-i*62),y),(int(750+160+i*62),y+10+i*3),(120,96,84,255),-1)
    for s in (-1,1): cv2.fillPoly(a,[np.int32([(750+s*110,0),(750+s*125,0),(750+s*560,900),(750+s*500,900)])],(196,196,206,255),cv2.LINE_AA)
    return a
def c1():
    return Cena([F((60,30,110),(236,110,60),(255,150,80),5,780,620),R((255,220,150),560,.4),
     C(tit('DESCE AQUI',930,300,AM),540,kf((-.25,-300),(.3,262,mola)),2,foco=False),C(trilho(),540,1270,1.4,foco=False),
     C(el('trem',690),540,kf((-.3,700),(.55,905,sai),(an-.15,915,lim),(an+.2,1100,entra)),1,esc=kf((-.3,.12),(.55,1,sai),(an-.15,1.05,lim),(an+.25,2.4,entra)),tremor=.12),
     C(placa(),540,cai(bm-.2,1800,1230),.92,rot=-2,ini=bm-.2,foco=False,tremor=.05),PO(0),marca()],
     treme(cam(-.4,an,-.1,.05),[.45,bm+.1],12),1,8)
@memo
def mapa():
    a=rgba((240,228,200),1500,1300,5); r=np.random.RandomState(3)
    for y in range(-1,8):
        for x in range(-1,7): 
            x0,y0=x*215+(y%2)*40+14,y*205+14; c=[(226,206,168),(206,216,186),(232,196,160)][r.randint(3)]; cv2.rectangle(a,(x0,y0),(x0+187,y0+177),(*c,255),-1)
    a[...,:3]=(a[...,:3]*tex_papel(1500,1300,8)[...,None]).clip(0,255); return sombra(recorte(a,10),12,16,20,.45)
_P=np.array([(170,1180),(170,900),(480,900),(480,600),(820,600),(820,380)],float)
def _pt(k):
    d=np.hypot(*np.diff(_P,axis=0).T); s=np.r_[0,np.cumsum(d)]/d.sum(); return np.interp(k,s,_P[:,0]),np.interp(k,s,_P[:,1])
def rota(t):
    a=np.zeros((1440,1080,4),'uint8'); k=lim((t-an)/(ol-an-.1)); n=int(44*k)
    for i in range(n): x,y=_pt(i/44); cv2.circle(a,(int(x),int(y)),13,(*VERMELHO,255),-1,cv2.LINE_AA)
    return a
@memo
def pino():
    a=np.zeros((330,240,4),'uint8'); cv2.circle(a,(120,115),105,(*VERMELHO,255),-1,cv2.LINE_AA); cv2.fillPoly(a,[np.int32([(24,158),(216,158),(120,320)])],(*VERMELHO,255),cv2.LINE_AA); cv2.circle(a,(120,115),44,(255,248,235,255),-1,cv2.LINE_AA); return sombra(recorte(a,10),8,12,12,.5)
def relog(t):
    n=int(round(15*sai((t-an)/(mi-an+.1),2)))
    if n not in _m: _m[n]=tira(f'uns {n} min a pé',92,AM,NO,'Anton-Regular.ttf',6)
    return _m[n]
def c2():
    t=an-.25; k=lambda t:lim((t-an)/(ol-an-.1)); passo=lambda t:abs(math.sin((t-an)*9))*46*(k(t)<1)
    return Cena([F((24,130,120),(12,80,96),(40,150,136)),C(mapa(),540,M,1.3,rot=-3,foco=False),
     C(rota,540,M,1.05,foco=False),C(pino(),820,cai(q15,-300,250),1.02,ini=q15,foco=False,tremor=.1),
     C(el('tenis',430,9),lambda t:_pt(k(t)*.9)[0]+40,lambda t:_pt(k(t)*.9)[1]-60-passo(t),.95,rot=lambda t:math.sin((t-an)*9)*9*(k(t)<1),foco=False),
     C(relog,540,cai(an,1800,1290),.9,rot=-2,foco=False),PO(t),marca()],cam(t,ol+.2,-.2,.1),1,7)
def c3():
    t=ol-.2
    return Cena([F((255,196,70),(230,50,110),(255,150,60),5,780,600),R((255,244,190),520,.5),
     C(tit('OLHA',900,400),540,kf((t,900),(t+.45,330,mola),(te-.25,330),(te+.02,-450,entra)),2.2,fim=te+.05,foco=False),
     C(tit('TEMPLO DE',800,170),540,cai(te-.05,900,215),2.2,ini=te-.05,foco=False),C(tit('SALOMÃO',940,300),540,cai(sa-.05,1000,450),2.1,ini=sa-.05,foco=False),
     C(templo(1180),540,kf((t+.3,1900),(on+.3,1330,sai),(te-.1,1290),(te+.35,900,mola)),1.4,foco=False),
     C(onda(RX,1),540,kf((t+.3,2600),(on+.3,2150,sai),(te-.1,2110),(te+.35,1660,mola)),1.3,foco=False),
     C(multidao(1700),540,vai(ea-.1,2000,1240,.6),1.15,ini=ea-.1,foco=False),
     C(tira('é aqui!',110,AM,NO,'Anton-Regular.ttf',6),540,1010,.95,rot=-4,esc=bate(ea+.1),ini=ea+.1,foco=False,tremor=.1),PO(t),marca()],
     treme(cam(t,FIM,-.2,.12),[te+.1,ea+.28],20),1,6)
quadro=Filme([(c1,0,None),(c2,an,'mergulho'),(c3,ol-.05,'papel'),(lambda:final(FIM-.05),FIM+.05,'mergulho')]); DUR=FIM+2.7
if __name__=='__main__': rodar(quadro,DUR,__file__)
