import os,sys,math,json; os.environ.pop('VOX_H',None)
sys.path.insert(0,'/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-vox/scripts')
import vox; from vox import *; from vox import _desenha
C=Camada; M=960; P=os.path.dirname(os.path.abspath(__file__)); EV='/root/projetos/evento'
RF='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/reverse-edit/remotion/public/fonts/'
CAV=RF+'Caveat-600.ttf'; REE='ReenieBeanie.ttf'; MAQ='CourierPrime-Bold.ttf'; ANT='Anton-Regular.ttf'
TINTA=(38,34,58); KR=(196,160,112); CR=(243,232,208); AM,LA,MG,RX,NO=(255,206,20),(255,128,20),(224,0,130),(104,20,160),(40,12,70)
_m={}
def memo(f):
    def g(*a,**k):
        c=(f.__name__,a,tuple(k.items()))
        if c not in _m:_m[c]=f(*a,**k)
        return _m[c]
    return g
@memo
def papelf(c1=(206,170,120),c2=(120,82,50),seed=3,luz=(.3,.25),h=2700,l=1700):
    """mesa de scrapbook: papel envelhecido com luz de abajur, manchas e fibras"""
    y,x=np.mgrid[0:h,0:l].astype('float32'); r=np.hypot((x/l-luz[0])*1.0,(y/h-luz[1])*1.25).clip(0,1)[...,None]
    a=np.empty((h,l,4),'float32'); a[...,:3]=np.float32(c1)*(1-r**.9)+np.float32(c2)*r**.9
    R_=np.random.RandomState(seed)
    m=ruido(h,l,170,seed)*.6+ruido(h,l,47,seed+1)*.4; a[...,:3]*=(1-.17*((m-.5)*3).clip(0,1))[...,None]
    for _ in range(9): cv2.line(a,(int(R_.randint(l)),0),(int(R_.randint(l)),h),tuple(float(v) for v in (*(np.float32(c2)*.92),255)),1,cv2.LINE_AA) if _<2 else None
    a[...,:3]*=(tex_papel(h,l,seed)**1.6)[...,None]; a[...,3]=255; return a.clip(0,255).astype('uint8')
def FP(*a,**k): return C(papelf(*a,**k),540,M,1.25,foco=False)
@memo
def luzq(l=2200,c=(255,206,130)):
    y,x=np.mgrid[0:l//4,0:l//4].astype('float32')/(l//4)-.5; a=np.zeros((l//4,l//4,4),'uint8'); a[...,:3]=c; a[...,3]=255*((1-np.hypot(x,y)*2).clip(0,1)**2); return cv2.resize(a,(l,l))
def LUZ(x,y,al=.35,c=(255,206,130)): return C(luzq(2200,c),x,y,1,modo='luz',alfa=lambda t:val(al,t)*(1+.05*math.sin(t*5.3)+.03*math.sin(t*13)),fixa=True,foco=False)
@memo
def poeira(seed=1):
    a=np.zeros((2300,1500,4),'uint8'); r=np.random.RandomState(seed)
    for _ in range(90): cv2.circle(a,(r.randint(1500),r.randint(2300)),r.randint(2,6),(255,236,196,int(r.randint(80,200))),-1,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),1.4)
def PO(t0,s=1,al=.6): return C(poeira(s),kf((t0,500),(t0+9,600),e=lim),kf((t0,1060),(t0+9,800),e=lim),.75,foco=False,alfa=al)
@memo
def tit(s,l,h,c=VERMELHO,seed=2,g=.6): return sombra(titulo(s,l,h,c,seed,g),6,10,10,.35)
@memo
def mao(s,tam,c=TINTA,f=CAV): return aparar(texto(s,tam,c,f,pad=.7))
@memo
def tira(s,tam=54,c=CR,t=(40,30,26),f=MAQ,seed=1,mx=930):
    a=aparar(texto(s,tam,t,f),0)
    if a.shape[1]>mx-90: a=largura(a,mx-90)
    b=rasgado(a.shape[0]+56,a.shape[1]+88,c,seed); return sombra(colar(b,a,b.shape[1]/2,b.shape[0]/2),7,11,10,.45)
@memo
def fita(l=190,h=58,c=(236,214,150),seed=1):
    a=rgba(c,h,l,seed); r=np.random.RandomState(seed); e=r.randint(0,7,(h,2)); x=np.arange(l)[None]
    a[...,3]=((x>=e[:,:1])&(x<l-e[:,1:]))*190; return sombra(a,2,4,5,.25)
@memo
def img9(n): return cv2.cvtColor(cv2.imread(f'{P}/tmp/{n}9.png'),cv2.COLOR_BGR2RGB)
_cl=None
def clipe(u,seg=5.04):
    """foto viva: quadro do clipe no instante u (s), com mistura entre quadros"""
    global _cl
    if _cl is None: _cl=np.load(f'{P}/tmp/clipe.npy',mmap_mode='r')
    n=len(_cl); f=min(max(u,0)*24,n-1.001); i=int(f); k=f-i; return cv2.addWeighted(_cl[i],1-k,_cl[min(i+1,n-1)],k,0)
@memo
def _vin(n):
    y,x=np.mgrid[0:n,0:n].astype('float32')/n-.5; v=1-.55*(np.hypot(x,y)*1.35)**2.2; r=np.random.RandomState(8); s=np.zeros((n,n),'float32')
    for _ in range(26):
        p=r.randint(0,n,2); q=p+r.randint(-90,90,2); cv2.line(s,tuple(int(z) for z in p),tuple(int(z) for z in q),float(r.uniform(.15,.5)),1,cv2.LINE_AA)
    s+=((ruido(n,n,60,4)-.72)*2.2).clip(0,.35); return v[...,None],s[...,None]
def velha(a,k):
    """k=1 foto antiga (sépia, lavada, riscada); k=0 cor viva"""
    if k<=.01: return a
    x=a.astype('float32'); g=(x@np.float32([.3,.59,.11]))[...,None]; s=(g*.80+34)*np.float32([1.08,.93,.70]); v,ri=_vin(a.shape[0])
    s=s*.72+(x*.8+36)*np.float32([1.04,.95,.78])*.28; s=s*v+90*(1-v)*.25; s=s*(1-ri)+np.float32((236,214,176))*ri
    return (x*(1-k)+s*k).clip(0,255).astype('uint8')
@memo
def _moldura(n,vel,seed):
    b=int(n*.062); ba=int(n*.235); c=np.float32((250,247,240))*(1-vel)+np.float32((232,214,178))*vel; f=rgba(c,n+b+ba,n+2*b,seed).astype('float32')
    if vel: m=ruido(f.shape[0],f.shape[1],120,seed); f[...,:3]*=(1-.16*vel*((m-.55)*3).clip(0,1))[...,None]
    f[b-3:b+n+3,b-3:b+n+3,:3]*=.8; return f.clip(0,255).astype('uint8'),b,ba
_sb={}
def sombra_r(a,k,*sb):
    """sombra guardada: só o miolo opaco muda de um quadro para o outro"""
    if k not in _sb: _sb[k]=sombra(a,*sb)
    r=_sb[k].copy(); p=(r.shape[0]-a.shape[0])//2; q=r[p:p+a.shape[0],p:p+a.shape[1]]; m=a[...,3]>250; q[m]=a[m]; return r
def pol(foto,vel=0,leg=None,k=1.,seed=5,sb=(12,20,20,.5)):
    """polaroid RGBA a partir da foto (n,n,3); leg=(texto rgba) escrita à mão com progresso k"""
    n=foto.shape[0]; f,b,ba=_moldura(n,vel,seed); f=f.copy(); f[b:b+n,b:b+n,:3]=foto
    if leg is not None and k>0:
        L=leg.copy(); w=L.shape[1]; L[...,3]=L[...,3]*((k*w*1.05-np.arange(w))/20).clip(0,1); colar(f,L,f.shape[1]/2,b+n+ba*.5)
    return (sombra_r(f,('pol',n),*sb) if n==900 else sombra(f,*sb)) if sb else f
@memo
def polf(n,l,vel=0,leg=None,tam=90,rec=None,seed=5,cinza=0):
    a=img9(n)
    if rec: x,y,s=rec; a=a[int(y*900):int((y+s)*900),int(x*900):int((x+s)*900)]
    a=cv2.resize(a,(l,l),interpolation=cv2.INTER_AREA if a.shape[0]>l else cv2.INTER_CUBIC); a=velha(a,vel)
    if cinza: g=a.mean(2,keepdims=True)*.72+62; a=(a*(1-cinza)+g*cinza).clip(0,255).astype('uint8')
    return pol(a,vel*.8,mao(leg,tam) if leg else None,1,seed)
@memo
def anel(l,h,c=VERMELHO,esp=12,seed=1):
    r=np.random.RandomState(seed); a=np.zeros((h+60,l+60,4),'uint8'); t=np.linspace(-.5,7.0,200); q=1+.05*np.sin(t*1.3+seed)-.012*t; x=(l/2)*q*np.cos(t)+l/2+30; y=(h/2)*q*np.sin(t)+h/2+30; cv2.polylines(a,[np.int32(np.c_[x,y]*8)],False,(*c,255),esp,cv2.LINE_AA,3); return a
@memo
def seta(l,h,c=VERMELHO,esp=10,curva=.35):
    """seta à mão de (esq) para (dir)"""
    a=np.zeros((h,l,4),'uint8'); t=np.linspace(0,1,60); x=30+(l-80)*t; y=h*.5+np.sin(t*math.pi)*-h*curva; p=np.c_[x,y]; cv2.polylines(a,[np.int32(p*8)],False,(*c,255),esp,cv2.LINE_AA,3)
    e=p[-1]; d=p[-1]-p[-6]; an=math.atan2(d[1],d[0])
    for s in (2.55,-2.55): cv2.line(a,tuple(int(v) for v in e),(int(e[0]+46*math.cos(an+s)),int(e[1]+46*math.sin(an+s))),(*c,255),esp,cv2.LINE_AA)
    return a
@memo
def anexo(n,l,b=10): return sombra(recorte(largura(aparar(abrir(f'{EV}/rec/{n}.png')),l),b),12,18,18,.5)
@memo
def raios(cor_,n=14):
    s=2300; y,x=np.mgrid[0:s,0:s].astype('float32')-s/2; an=np.arctan2(y,x); r=np.hypot(x,y); a=np.zeros((s,s,4),'uint8'); a[...,:3]=cor_
    a[...,3]=(((np.sin(an*n)*8).clip(-1,1)*.5+.5)*255*(1-r/(s/2)).clip(0,1)**.6); return a
@memo
def degrade(c1,c2,c3,seed=3):
    h,l=2700,1700; k=np.linspace(0,1,h)[:,None,None]; a=np.empty((h,l,4),'float32'); u=(k*2).clip(0,1); v=(k*2-1).clip(0,1)
    a[...,:3]=(np.float32(c1)*(1-u)+np.float32(c2)*u)*(1-v)+np.float32(c3)*v; a[...,:3]*=tex_papel(h,l,seed)[...,None]; a[...,3]=255; return a.clip(0,255).astype('uint8')
@memo
def multidao(l=1700,tom=None):
    a=abrir(f'{EV}/fotos/luau1.jpg')[238:520,70:]; a=largura(a,l); h,k=a.shape[:2]; r=np.random.RandomState(4)
    y=46+cv2.resize(r.randn(1,k//34+2).astype('float32'),(k,1),interpolation=cv2.INTER_CUBIC)[0]*9; a=a.copy(); a[...,3]=((np.arange(h)[:,None]-y[None]).clip(0,1)*255)
    if tom: a=pb(a,1.25,6,tom)
    return sombra(recorte(a,9),0,-6,16,.4)
@memo
def templo(l=1080,tom=None):
    a=abrir(f'{EV}/tmp/t11.png'); k=1080/771; o=600; p=np.array([(9,54),(14,36),(300,74),(560,110),(757,136),(757,190),(771,205),(771,478),(0,478),(0,150),(14,130)],float); p=np.c_[p[:,0]*k,p[:,1]*1.4+o].astype(int)
    m=np.zeros(a.shape[:2],'uint8'); cv2.fillPoly(m,[p],255); a[...,3]=m; a=largura(aparar(a),l); a=pb(a,1.35,34,tom) if tom else cor(a,1.0,1.25); return sombra(recorte(a,10),8,14,20,.5)
@memo
def fju(l=300,c=(255,255,255)):
    a=aparar(abrir('/root/projetos/fju/img/logo.png')[:,:520]); a[...,:3]=c; return sombra(largura(a,l),0,3,7,.45)
MARCA=lambda:C(fju(170),540,142,1,fixa=True,foco=False,alfa=.9)
def cai(t,a,b,d=.42): return kf((t,a),(t+d,b,mola))
def vai(t,a,b,d=.55): return kf((t,a),(t+d,b,sai))
def est(t,d=.34,v=1): return kf((t,.001),(t+d,v,mola))
def bate(t,v=1,d=.2): return kf((t,2.3*v),(t+d,v,entra))
def ap(t,d=.3,v=1): return kf((t,0),(t+d,v))
def treme(f,ts,a=14):
    def g(t):
        x,y,z,r=f(t)
        for q in ts:
            if q<=t<q+.35: k=(1-(t-q)/.35)**2*a; x+=math.sin((t-q)*95)*k; y+=math.cos((t-q)*83)*k
        return x,y,z,r
    return g
MARCAE=lambda:C(fju(170,(70,44,58)),540,142,1,fixa=True,foco=False,alfa=.85)
cv2.setNumThreads(1)
