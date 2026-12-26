# Midia (fotos/, rec/, voz/, mus/, img/) fica na pasta do projeto, fora do Git: copie estes .py para la.
import os, sys, math; os.environ['VOX_H']='1440'
sys.path.insert(0,'/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-vox/scripts')
import vox; from vox import *; from vox import _desenha
P=os.path.dirname(os.path.abspath(__file__)); V=1.15; C=Camada; M=720
AM,LA,MG,RX,NO,TE=(255,206,20),(255,128,20),(224,0,130),(104,20,160),(40,12,70),(18,120,128)
def w(t): return t/V+.12          # tempo da palavra na voz acelerada (voz entra em .12)
_m={}
def memo(f):
    def g(*a,**k):
        c=(f.__name__,a,tuple(k.items()))
        if c not in _m:_m[c]=f(*a,**k)
        return _m[c]
    return g
@memo
def el(n,l,b=12): return sombra(recorte(largura(aparar(abrir(f'{P}/rec/{n}.png')),l),b),12,18,18,.5)
@memo
def fundo(c1,c2,raio=None,seed=3,x=780,y=780):
    h,l=2100,1560; k=np.linspace(0,1,h)[:,None,None]; a=np.empty((h,l,4),'float32'); a[...,:3]=np.float32(c1)*(1-k)+np.float32(c2)*k
    if raio:
        yy,xx=np.mgrid[0:h,0:l].astype('float32'); an=np.arctan2(yy-y,xx-x); m=((np.sin(an*13)*9).clip(-1,1)*.5+.5)*.5
        a[...,:3]=a[...,:3]*(1-m[...,None])+np.float32(raio)*m[...,None]
    a[...,:3]*=tex_papel(h,l,seed)[...,None]; a[...,3]=255; return a.clip(0,255).astype('uint8')
def F(*a,**k): return C(fundo(*a,**k),540,M,4,foco=False)
@memo
def raios(cor_,n=14):
    s=2000; y,x=np.mgrid[0:s,0:s].astype('float32')-s/2; an=np.arctan2(y,x); r=np.hypot(x,y); a=np.zeros((s,s,4),'uint8'); a[...,:3]=cor_
    a[...,3]=(((np.sin(an*n)*8).clip(-1,1)*.5+.5)*255*(1-r/(s/2)).clip(0,1)**.6); return a
def R(cor_,y=M,al=.3,v=6): return C(raios(cor_),540,y,3.6,rot=lambda t:t*v,alfa=al,foco=False)
@memo
def poeira(seed=1):
    a=np.zeros((1900,1500,4),'uint8'); r=np.random.RandomState(seed)
    for _ in range(80): cv2.circle(a,(r.randint(1500),r.randint(1900)),r.randint(2,6),(255,240,205,int(r.randint(90,210))),-1,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),1.3)
def PO(t0): return C(poeira(),kf((t0,520),(t0+6,570),e=lim),kf((t0,800),(t0+6,640),e=lim),.8,foco=False,alfa=.8)
@memo
def tit(s,l,h,c=VERMELHO,seed=2): return sombra(titulo(s,l,h,c,seed,.6),6,10,10,.35)
@memo
def tira(s,tam=54,c=PAPEL,t=PRETO,f='CourierPrime-Bold.ttf',seed=1,mx=960):
    a=aparar(texto(s,tam,t,f),0); 
    if a.shape[1]>mx-90: a=largura(a,mx-90)
    b=rasgado(a.shape[0]+58,a.shape[1]+90,c,seed); return sombra(colar(b,a,b.shape[1]/2,b.shape[0]/2),7,11,10,.45)
@memo
def mao(s,tam,c=PRETO,f='MrsSaintDelafield-Regular.ttf'): return aparar(texto(s,tam,c,f,pad=.6))
@memo
def foto(n,l,cx=(0,0,1,1),tom=None,b=20):
    a=abrir(f'{P}/fotos/{n}'); h,k=a.shape[:2]; a=a[int(cx[1]*h):int(cx[3]*h),int(cx[0]*k):int(cx[2]*k)]; a=largura(a,l)
    if tom: a=pb(a,1.2,4,tom)
    f=rgba((248,244,234),a.shape[0]+2*b,l+2*b,5); f[b:-b,b:-b,:3]=a[...,:3]; return sombra(f,10,18,20,.5)
@memo
def multidao(l=1700,tom=None):   # público real de 2026 (Universal.org), recortado na linha das cabeças
    a=abrir(f'{P}/fotos/luau1.jpg')[238:520,70:]; a=largura(a,l); h,k=a.shape[:2]; r=np.random.RandomState(4)
    y=46+cv2.resize(r.randn(1,k//34+2).astype('float32'),(k,1),interpolation=cv2.INTER_CUBIC)[0]*9; a=a.copy(); a[...,3]=((np.arange(h)[:,None]-y[None]).clip(0,1)*255)
    if tom: a=pb(a,1.25,6,tom)
    return sombra(recorte(a,9),0,-6,16,.4)
@memo
def templo(l=1080,tom=None):     # fachada real do Templo
    a=abrir(f'{P}/tmp/t11.png'); k=1080/771; o=600; p=np.array([(9,54),(14,36),(300,74),(560,110),(757,136),(757,190),(771,205),(771,478),(0,478),(0,150),(14,130)],float); p=np.c_[p[:,0]*k,p[:,1]*1.4+o].astype(int)
    m=np.zeros(a.shape[:2],'uint8'); cv2.fillPoly(m,[p],255); a[...,3]=m; a=aparar(a)
    a=largura(a,l); a=pb(a,1.35,34,tom) if tom else cor(a,1.0,1.25); return sombra(recorte(a,10),8,14,20,.5)
@memo
def risco(l,h=70,c=VERMELHO,seed=1,esp=20):
    a=np.zeros((h,l,4),'uint8'); r=np.random.RandomState(seed); x=np.linspace(24,l-24,60); y=h/2+np.sin(x/l*5)*h*.12+r.randn(60)*1.6; cv2.polylines(a,[np.int32(np.c_[x,y])],False,(*c,255),esp,cv2.LINE_AA); return a
@memo
def anel(l,h,c=VERMELHO,esp=14):
    a=np.zeros((h+40,l+40,4),'uint8'); t=np.linspace(-.3,6.35,140); x=(l/2)*(1-.02*t)*np.cos(t)+l/2+20; y=(h/2)*(1-.015*t)*np.sin(t)+h/2+20; cv2.polylines(a,[np.int32(np.c_[x,y])],False,(*c,255),esp,cv2.LINE_AA); return a
@memo
def onda(c,seed=0,h=900):
    l=1700; x=np.arange(l); a=rgba(c,h,l,seed+20); y=60+34*np.sin(x/l*2*math.pi*(3+seed*.7)+seed*1.9); a[...,3]=((np.arange(h)[:,None]-y[None]).clip(0,1)*255); return sombra(a,0,-8,16,.4)
def mar(t0,y,cs,d0=1.6):
    return [C(onda(c,i),kf((t0,540-40*(-1)**i),(t0+7,540+60*(-1)**i),e=lim),kf((t0,y+900+i*60),(t0+.7+.08*i,y+450+i*95,sai)),d0-i*.22,foco=False) for i,c in enumerate(cs)]
@memo
def fju(l=300,c=(255,255,255)):
    a=aparar(abrir('/root/projetos/fju/img/logo.png')[:,:520]); a[...,:3]=c; return largura(a,l)
def marca(claro=True): return C(fju(150,(255,255,255) if claro else (40,26,40)),540,66,1,fixa=True,foco=False,alfa=.85)
def cai(t,a,b,d=.42): return kf((t,a),(t+d,b,mola))
def vai(t,a,b,d=.5): return kf((t,a),(t+d,b,sai))
def est(t,d=.34,v=1): return kf((t,.001),(t+d,v,mola))
def bate(t,v=1,d=.2): return kf((t,2.3*v),(t+d,v,entra))
def cam(t0,t1,z0=-.22,z1=.1,dx=24,dy=-18,r=.6): return kf((t0,(0,0,z0,-r)),(t0+.75,(0,0,0,0),sai),(t1+.6,(dx,dy,z1,r),lim))
def treme(f,ts,a=16):            # tranco de câmera nos impactos
    def g(t):
        x,y,z,r=f(t)
        for q in ts:
            if q<=t<q+.35: k=(1-(t-q)/.35)**2*a; x+=math.sin((t-q)*95)*k; y+=math.cos((t-q)*83)*k
        return x,y,z,r
    return g
def final(t0):
    L=[F((34,8,74),(214,40,120),(255,120,40),7,780,860),R((255,190,70),560,.35,7),
       C(templo(1180,(1.0,.66,.62)),540,kf((t0,1500),(t0+.7,1075,sai)),1.5,foco=False,alfa=.95),
       C(multidao(1700,(.62,.42,.78)),540,kf((t0+.05,1900),(t0+.75,1470,sai)),1.15,foco=False),PO(t0),
       C(sombra(largura(aparar(abrir(f'{P}/rec/logo_c.png')),860),0,14,26,.55),540,410,1,esc=est(t0+.05,.45),foco=False),
       C(tira('SÁBADO · 9 DE JANEIRO · 15H',64,AM,NO,'Anton-Regular.ttf',3,900),cai(t0+.35,-700,540),800,.95,rot=-1.6,tremor=.1,foco=False),
       C(tira('ESPLANADA DO TEMPLO DE SALOMÃO',58,PAPEL,NO,'Anton-Regular.ttf',5,900),cai(t0+.55,1800,540),940,.95,rot=1.1,tremor=.1,foco=False),
       C(tira('São Paulo/SP',44,MG,(255,255,255),seed=8),540,vai(t0+.78,1700,1075),.95,tremor=.1,foco=False)]
    return Cena(L,treme(cam(t0,t0+4,-.18,.05,0,-10,.3),[t0+.4],10),1,4)
class Filme:
    """[(cena,inicio,transicao)] transições: papel (folhas varrem de baixo), mergulho (câmera atravessa), vira (chicote lateral)"""
    D={'papel':.66,'mergulho':.5,'vira':.42}
    def __init__(s,l): s.l=l; s.c={}
    def p(s,i,t):
        if i not in s.c: s.c[i]=s.l[i][0]()
        return pinta(s.c[i],t)
    def __call__(s,t):
        for i in range(1,len(s.l)):
            _,a,tr=s.l[i]; d=s.D[tr]; k=(t-(a-d/2))/d
            if 0<=k<1: return s.tr(i,tr,k,t)
        return s.p(max(i for i,c in enumerate(s.l) if t>=c[1] or i==0),t)
    def tr(s,i,tr,k,t):
        if tr=='mergulho':
            z=1+entra(k,2)*1.5; q=s.p(i-1,t); u=suave((k-.5)/.32)
            A=np.float32([[z,0,540*(1-z)],[0,z,M*(1-z)]]); q=cv2.warpAffine(q,A,(W,H)); 
            if u<=0: return q
            return q*(1-u)+s.p(i,t)*u
        if tr=='vira':
            e=entrasai(k,3); x=int(W*e); q=np.zeros((H,W,3),'float32'); a=s.p(i-1,t); b=s.p(i,t); q[:,:W-x]=a[:,x:]; q[:,W-x:]=b[:,:x]; n=int(90*math.sin(math.pi*k))
            return cv2.blur(q,(n,1)) if n>2 else q
        q=s.p(i-1 if k<.5 else i,t)
        for n,c in enumerate((AM,LA,MG,RX)):
            f=_m.setdefault(('folha',n),None)
            if f is None:
                h=2300; a=rgba(c,h,1300,n+3); X=np.arange(1300); y=60+36*np.sin(X/1300*2*math.pi*(2.5+.5*n)+n*1.7); yy=np.arange(h)[:,None]; a[...,3]=np.minimum((yy-y[None]).clip(0,1),(h-60-y[None]-yy).clip(0,1))*255; f=_m[('folha',n)]=sombra(a,0,-10,18,.4)
            _desenha(q,C(f,540,M+(1-2*lim(k*1.18-.06*n))*1950,1,fixa=True,foco=False),t,(0,0,0,0),1,0)
        return q
def rodar(q,dur,arq):
    if sys.argv[1]=='folha': folha(q,[float(x) for x in sys.argv[3].split(',')],sys.argv[2],300,6)
    else: render(arq,float(sys.argv[4]),sys.argv[2],None,int(os.environ.get('PROCS',4)),float(sys.argv[3]))
