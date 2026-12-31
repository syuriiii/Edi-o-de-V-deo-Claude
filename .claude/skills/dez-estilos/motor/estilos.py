import cv2, numpy as np, json, subprocess, sys, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W,H,NF=1080,1920,72
F32=np.float32
# ---- cena: CENA=arquivo json com {acao, textos}. Sem ele, é a corrida do teste aprovado
CENA=json.load(open(os.environ['CENA'])) if os.environ.get('CENA') else {}
ACAO=CENA.get('acao','correr'); TX=CENA.get('textos',{}); DT=CENA.get('camadas','')
VEL,NC={'correr':(1,18),'andar':(.36,36),'parado':(0,72),'falar':(0,72),'comemorar':(0,36),'orar':(0,72),'triste':(0,72)}[ACAO]; DIV=NC//18; CORRE=ACAO=='correr'
COR={'pele':'9c6240','camisa':'ffc21a','calca':'2c4a78','cachecol':'e23a2e',**CENA.get('cores',{})}; CB={k:np.array([int(v.lstrip('#')[i:i+2],16) for i in (4,2,0)],F32) for k,v in COR.items()}; CT={k:tuple(map(float,v)) for k,v in CB.items()}
perto=lambda A,k,tol=34: np.abs(A-CB[k]).max(2)<tol      # onde a cor chapada é a da peça k
hexa=lambda h:np.array([int(h[i:i+2],16) for i in (5,3,1)],F32)   # BGR
@lru_cache(None)
def cam(n):
    a=cv2.imread(f'{DT}/{n}.png' if DT and os.path.exists(f'{DT}/{n}.png') else f'camadas/{n}.png',-1).astype(F32); a=a if a.shape[2]==4 else np.dstack([a,np.full(a.shape[:2],255,F32)])
    a[...,:3]*=a[...,3:]/255; return a                                     # premultiplicado
@lru_cache(64)
def ps(q,i,s=1.0):
    a=cv2.imread(f'passes/{ACAO}/{q}_{i%NC//DIV:02d}.png',-1).astype(F32); a[...,:3]*=a[...,3:]/255
    return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC).clip(0,255) if s!=1 else a
def por(d,a,x=0,y=0,op=1):       # a premultiplicado RGBA sobre d BGR float
    x,y=int(round(x)),int(round(y)); h,w=a.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,d.shape[1]),min(y+h,d.shape[0])
    if x1<=x0 or y1<=y0: return d
    s=a[y0-y:y1-y,x0-x:x1-x]; r=d[y0:y1,x0:x1]; r*=1-s[...,3:]*op/255; r+=s[...,:3]*op; return d
def rola(d,a,des,y=0,op=1):       # camada periódica, deslocada
    P=a.shape[1]; k=int(round(des))%P; t=np.concatenate([a[:,k:k+W],a[:,:max(0,k+W-P)]],1) if k+W>P else a[:,k:k+W]; 
    if y>0 and t[0,:,3].min()>250: d[:y]=t[y:0:-1,:,:3]
    return por(d,t,0,y,op)
def borra_h(a,n): n=int(n); return cv2.blur(np.pad(a,((0,0),(n,n),(0,0)),mode='wrap'),(n,1))[:,n:-n] if n>1 else a
PX,PY,HP=812,1310,1400                   # raiz e chão no passe
def onde(s,cx=545,chao=1500): return cx-PX*s, chao-PY*s
def bordas(i,s,esp=3,nor=.0,seed=None,amp=0):
    d=ps('id',i,s); a=d[...,3]; g=d[...,:3]; m=np.zeros(a.shape,np.uint8)
    for dx,dy in ((1,0),(0,1)):
        q=np.abs(g-np.roll(g,(dy,dx),(0,1))).max(2)>7; m|=q
    if nor:
        n=ps('nor',i,s)[...,:3]
        for dx,dy in ((2,0),(0,2)): m|=(np.abs(n-np.roll(n,(dy,dx),(0,1))).sum(2)>nor)&(a>200)
    n_,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); m=(st[:,4]>45*s)[lb]&(lb>0); m=(m*255).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); m=cv2.dilate(m,cv2.getStructuringElement(2,(esp,esp)))
    m=cv2.GaussianBlur(m,(0,0),.9).astype(F32); m=np.clip(m*1.35,0,255)
    return treme(m,seed,amp) if amp else m
def treme(m,seed,amp,esc=26):
    r=np.random.default_rng(seed); h,w=m.shape[:2]; n=[cv2.resize(r.standard_normal((h//esc+2,w//esc+2)).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC)*amp for _ in '12']; X,Y=np.meshgrid(np.arange(w,dtype=F32),np.arange(h,dtype=F32)); return cv2.remap(m,X+n[0],Y+n[1],cv2.INTER_LINEAR)
def tinta(m,cor): c=np.zeros(m.shape+(4,),F32); c[...,3]=m; c[...,:3]=m[...,None]/255*np.asarray(cor,F32); return c
def sobre(b,a): return a+b*(1-a[...,3:]/255)
def pincel(a,tams,seed=0,per=False,dens=1.,var=9):       # repinta em pinceladas (RGBA premult)
    r=np.random.default_rng(seed); h,w=a.shape[:2]; out=np.zeros_like(a); g=cv2.GaussianBlur(a[...,:3].mean(2),(0,0),4); gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1); gx,gy=cv2.GaussianBlur(gx,(0,0),6),cv2.GaussianBlur(gy,(0,0),6)
    for t in tams:
        b=cv2.GaussianBlur(a,(0,0),max(.8,t*.28)); n=int(h*w/(t*t)*2.2*dens); X,Y=r.integers(0,w,n),r.integers(0,h,n)
        if t!=tams[0]:   # detalhe só onde falta
            e=np.abs(cv2.GaussianBlur(out,(0,0),1.5)-a).sum(2); k=e[Y,X]>34; X,Y=X[k],Y[k]
        al=a[Y,X,3]; k=al>120; X,Y=X[k],Y[k]; an=np.arctan2(gy[Y,X],gx[Y,X])+np.pi/2+r.normal(0,.28,len(X)); L=t*r.uniform(1.,2.3,len(X)); c=b[Y,X].copy(); c[:,:3]=np.clip(c[:,:3]/np.maximum(c[:,3:],1)*255+r.normal(0,var,(len(X),1))+r.normal(0,var*.4,(len(X),3)),0,255)
        dx,dy=(np.cos(an)*L/2).astype(int),(np.sin(an)*L/2).astype(int)
        for x,y,ex,ey,q in zip(X.tolist(),Y.tolist(),dx.tolist(),dy.tolist(),c.tolist()):
            for d in ((-w,0,w) if per and (x<60 or x>w-60) else (0,)): cv2.line(out,(x-ex+d,y-ey),(x+ex+d,y+ey),(q[0],q[1],q[2],255.),max(2,int(t*.62)),cv2.LINE_AA)
    return sobre(a,out)
def ruido(seed,h=H,w=W,s=1): return cv2.resize(np.random.default_rng(seed).standard_normal((h//s,w//s)).astype(F32),(w,h))
_g=[ruido(k) for k in range(4)]
def grao(d,f,a=4): return d+_g[f%4][...,None]*a
FT=lambda n,t:ImageFont.truetype(f'f/{n}.ttf',t)
def txt(s,f,t,cor,aa=True,pad=20):
    ft=FT(f,t); b=ft.getbbox(s); im=Image.new('L',(b[2]+2*pad,b[3]+2*pad),0); d=ImageDraw.Draw(im); d.fontmode='L' if aa else '1'; d.text((pad,pad),s,font=ft,fill=255); return tinta(np.array(im).astype(F32),cor)
def caixa(w,h,r,cor,op=255): m=np.zeros((h*2,w*2),np.uint8); q=r*2; cv2.rectangle(m,(q,0),(2*w-q-1,2*h-1),255,-1); cv2.rectangle(m,(0,q),(2*w-1,2*h-q-1),255,-1); [cv2.circle(m,(x,y),q,255,-1) for x in (q,2*w-q-1) for y in (q,2*h-q-1)]; return tinta(cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(F32)*op/255,cor)
def suave(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def sombra_chao(d,x,y,w,h,cor=(60,30,40),op=.4): m=np.zeros((H,W),F32); cv2.ellipse(m,(int(x),int(y)),(int(w),int(h)),0,0,360,255.,-1); return por(d,tinta(cv2.GaussianBlur(m,(0,0),6)*op,cor))
def altura(i): return float(np.nonzero(ps('id',i)[...,3].max(1)>100)[0].max())-PY     # pé mais baixo contra o chão
def limiar(l,t,q=.05): return np.clip((l-t)/q+.5,0,1)

def cel(i,s,sombra=(.80,.58,.62),t=.66,linha=3,cor=(40,22,40),duro=.05,nor=0):
    a=ps('alb',i,s); l=ps('luz',i,s)[...,2]/np.maximum(ps('luz',i,s)[...,3],1); k=limiar(cv2.GaussianBlur(l,(0,0),1.5),t,duro)[...,None]
    o=a.copy(); o[...,:3]=a[...,:3]*(k+(1-k)*np.array(sombra,F32)); hi=limiar(cv2.GaussianBlur(l,(0,0),2),.93,.06)[...,None]*.16; o[...,:3]+=(a[...,3:]-o[...,:3])*hi
    return sobre(o,tinta(bordas(i,s,linha,nor),cor))

# ============ 1 anime
def s1():
    s=1.12; nuv=pincel(cam('a_nuvem'),(16,),1,True,var=2); nuv=cv2.addWeighted(nuv,.55,cam('a_nuvem'),.45,0); campo=pincel(cam('a_campo'),(12,6),2,True,var=4); campo=cv2.addWeighted(campo,.7,cam('a_campo'),.3,0); fr=cv2.GaussianBlur(cam('a_frente'),(0,0),1.6)
    ch=borra_h(cam('a_chao'),9); fr=borra_h(fr,13); x,y=onde(s,545,1530)
    raio=np.zeros((H,W),F32); [cv2.fillPoly(raio,[np.array([[900+k*70,-50],[960+k*70,-50],[330+k*150,1500],[180+k*150,1500]])],70+k%2*60.) for k in range(5)]; raio=cv2.GaussianBlur(raio,(0,0),40)*np.linspace(.9,0,H,dtype=F32)[:,None]
    def q(f):
        d=cam('a_ceu')[...,:3].copy(); rola(d,nuv,f*VEL*2.2+250,40); rola(d,campo,f*VEL*27.5,60); rola(d,ch,f*VEL*55,60); i=f//2*2%NC; hh=altura(i); sombra_chao(d,545,1534,230+hh*.5,24,(110,60,70),.55)
        p=cel(i,s); por(d,p,x,y); d+=raio[...,None]*np.array([.5,.8,1.],F32)*.55
        for k in range(16): # pétalas/folhinhas
            px=(k*271-f*(26+k%5*5))%1300-100; py=420+k*73%1050+np.sin(f*.2+k)*26; cv2.ellipse(d,(int(px),int(py)),(9,4),f*13+k*40,0,360,(245,250,255) if k%2 else (120,220,170),-1,cv2.LINE_AA)
        rola(d,fr,f*VEL*82.5,20); b=cv2.GaussianBlur(cv2.resize(d,(270,480)),(0,0),9); d=d*.86+cv2.resize(b,(W,H))*.2; return grao(d,f,2)
    return q
# ============ 2 jornal
def s2():
    s=.92; x,y=onde(s,560,1510); fu=cam('j_fundo')[...,:3]; ys,xs=np.mgrid[0:int(HP*s),0:int(1500*s)].astype(F32); a=.785; pt=(np.cos((xs*np.cos(a)+ys*np.sin(a))*.95)+np.cos((-xs*np.sin(a)+ys*np.cos(a))*.95))/4+.5
    tit=cv2.resize(cam('j_titulo'),None,fx=.82,fy=.82,interpolation=cv2.INTER_AREA); fita=caixa(150,46,3,(170,215,232),190)
    @lru_cache(None)
    def boneco(i):
        b=ps('beleza',i,s); al=b[...,3]; c=b[...,:3]/np.maximum(al[...,None],1)*255; g=c@np.array([.12,.55,.33],F32); g=np.clip((g-28)*1.35,0,255); ht=255*limiar(g/255,1-pt*.9-.02,.35); pb=np.repeat((g*.5+ht*.5)[...,None],3,2)
        alb=ps('alb',i,s)[...,:3]; am=perto(alb,'camisa'); am=cv2.GaussianBlur(am.astype(F32),(0,0),1)[...,None]; pb=pb*(1-am)+am*(pb/255)**.7*np.clip(CB['camisa']*1.08,0,255)
        ver=perto(alb,'cachecol'); ver=cv2.GaussianBlur(ver.astype(F32),(0,0),1)[...,None]; pb=pb*(1-ver)+ver*(pb/255)**.6*np.clip(CB['cachecol']*1.05,0,255)
        o=np.dstack([pb*al[...,None]/255,al]); m=(al>90).astype(np.uint8)*255; r=np.random.default_rng(i); m=cv2.dilate(m,cv2.getStructuringElement(2,(29,29))); m=treme(m.astype(F32),i,3.5,18); m=limiar(cv2.GaussianBlur(m,(0,0),2)/255,.5,.3)*255
        sh=np.roll(cv2.GaussianBlur(m,(0,0),11),(16,10),(0,1))*.5; return sobre(sobre(tinta(sh,(20,20,25)),tinta(m,(240,247,250))),o)
    def q(f):
        g=f//3; j=np.random.default_rng(g); d=fu.copy(); rola(d,cam('j_pista'),g*VEL*165,20); jx,jy=j.integers(-3,4,2); i=(f//3*3)%NC; por(d,boneco(i),x+jx,y+jy)
        por(d,tit,jx*.6+110,60+jy*.6); por(d,fita,90,52); por(d,fita,800,500)
        et_=TX.get('etiqueta','visto às 18h42'); e=caixa(int(txt(et_,'CourierPrime-Bold',44,(0,0,0)).shape[1]+12),66,4,(236,243,246)); d2=por(d,e,50,600); por(d,txt(TX.get('etiqueta','visto às 18h42'),'CourierPrime-Bold',44,(25,25,30)),54,594)
        k=min(1,(g+1)/6); T=np.linspace(0,1,60)[:max(2,int(60*k))]; P=np.stack([632+np.cos(T*7-1.2)*(150+T*12)+j.normal(0,1.2,len(T)),722+np.sin(T*7-1.2)*(158+T*8)+j.normal(0,1.2,len(T))],1).astype(np.int32); [cv2.polylines(d,[P+o],False,(38,30,222),9,cv2.LINE_AA) for o in ([0,0],[2,1])]
        if g>4: A=np.array([[200,685],[205,760],[270,800],[420,770]]); T=np.linspace(0,1,20)[:,None]; B=((1-T)**3*A[0]+3*(1-T)**2*T*A[1]+3*(1-T)*T*T*A[2]+T**3*A[3]).astype(np.int32); cv2.polylines(d,[B],False,(38,30,222),10,cv2.LINE_AA); cv2.polylines(d,[np.array([[378,745],[424,769],[392,808]])],False,(38,30,222),10,cv2.LINE_AA)
        return grao(d,g,7)
    return q
# ============ 3 um contra todos
def s3():
    s=1.12; x,y=onde(s,545,1500); r=np.random.default_rng(3); fu=np.zeros((H,W,3),F32); fu[...,2]=np.interp(np.arange(H),[0,250,900,1400],[30,120,70,6])[:,None]; fu[...,0]=fu[...,1]=fu[...,2]*.1
    LX=1500; T=[cv2.imread(f'passes/torc_{i}.png',-1).astype(F32) for i in range(10)]
    def fila(yb,sc,luz,n,seed):
        r=np.random.default_rng(seed); a=np.zeros((560,LX,4),F32); info=[]
        for k in range(n): t=T[r.integers(10)]; al=cv2.resize(t[...,3],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); g=cv2.resize(t[...,:3].mean(2),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)/255; info.append((al,g,k*LX/n+r.uniform(-12,12),r.uniform(0,18),r.integers(4)))
        fr=[]
        for fase in range(9):
            a=np.zeros((560,LX,4),F32)
            for al,g,px,oy,fz in info:
                b=12*abs(np.sin((fase/9+fz/4)*np.pi)); c=np.zeros(al.shape+(4,),F32); c[...,3]=al; c[...,2]=al*(g*luz+.05); c[...,0]=al*(g*luz*.10+.015); c[...,1]=c[...,0]; por4(a,c,px-PX*sc,250-sc*760+b+oy)
            fr.append(a)
        return yb,fr
    def por4(d,a,x,y):
        x,y=int(x),int(y); h,w=a.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,d.shape[1]),min(y+h,d.shape[0])
        if x1>x0 and y1>y0: q=a[y0-y:y1-y,x0-x:x1-x]; d[y0:y1,x0:x1]=q+d[y0:y1,x0:x1]*(1-q[...,3:]/255)
    fl=[fila(560+k*82,.16+k*.032,.85-k*.075,34-k*3,k) for k in range(9)]
    ft=[]; 
    for k in range(6): t=T[[0,1,2,4,5,8][k]][...,3]; ft.append((cv2.GaussianBlur(cv2.resize(t,None,fx=1.25,fy=1.25),(0,0),7),k*215-60))
    fe=np.zeros((H,W),F32); cv2.fillPoly(fe,[np.array([[500,-40],[620,-40],[960,1520],[130,1520]])],255.); fe=cv2.GaussianBlur(fe,(0,0),46)*np.linspace(1,.25,H,dtype=F32)[:,None]
    def q(f):
        d=fu.copy()
        for k,(yb,fr) in enumerate(fl): a=fr[(f//2+k*2)%9]; por(d,a[:,int(150+f*(1+k*.25)):][:,:W],0,yb-250); d[max(0,yb-150):yb+60]*=1; d[...,2]+=.9
        chao=np.zeros((H-1385,W,3),F32); chao[:]=(7,6,12); d[1385:]=chao; d[1383:1388]+=np.array([18,18,70],F32)
        i=f%NC; p=ps('palco',i,s).copy(); g=p[...,:3]@np.array([.15,.5,.35],F32); verm=np.clip(p[...,2]-p[...,1]*1.3,0,255)[...,None]; pb=np.repeat(g[...,None],3,2)*1.35; alb=ps('alb',i,s); sc=perto(alb[...,:3],'cachecol').astype(F32); sc=cv2.GaussianBlur(sc,(0,0),1)[...,None]; pb=pb*(1-sc)+p[...,:3]*np.array([.6,.6,1.7],F32)*sc; pb[...,2]+=verm[...,0]*.75; p[...,:3]=np.minimum(pb,p[...,3:])
        hh=altura(i); rf=p[::-1].copy(); rf=cv2.GaussianBlur(rf,(0,0),3); rf*=np.linspace(.5,0,rf.shape[0],dtype=F32)[:,None,None]**1.3; por(d,rf,x,1512-(rf.shape[0]-PY*s)); d+=fe[...,None]*np.array([.16,.17,.42],F32)*(1+.06*np.sin(f*.9)); el=np.zeros((H,W),F32); cv2.ellipse(el,(545,1512),(430,62),0,0,360,255.,-1); d+=cv2.GaussianBlur(el,(0,0),26)[...,None]*np.array([.12,.12,.26],F32); sombra_chao(d,545,1508,190,18,(0,0,0),.8)
        por(d,p,x,y); r=np.random.default_rng(5); 
        for k in range(70): px,py,v=r.uniform(0,W),r.uniform(200,1500),r.uniform(.5,2); cv2.circle(d,(int((px-f*v*3)%W),int((py-f*v)%1500)),int(r.integers(1,4)),(90,90,230),-1,cv2.LINE_AA)
        for k,(m,px) in enumerate(ft): por(d,tinta(m,(4,3,10)),px-560-f*2,1140+16*np.sin((f/18+k/6)*2*np.pi))
        return grao(d,f,7)
    return q
# ============ 4 desenho dia 1
def s4():
    s=1.10; x,y=onde(s,520,1560); O=(46,23,35); r=np.random.default_rng(4); lar=[(r.uniform(0,1980),1470+k*52,r.uniform(.75,1.15),r.uniform(0,6),r.uniform(26,70)) for k in range(8)]
    @lru_cache(None)
    def lj(sc,a): t=cam('c_laranja'); M=cv2.getRotationMatrix2D((65,65),a,sc); return cv2.warpAffine(t,M,(130,130),flags=cv2.INTER_AREA)
    poe=[(k,0) for k in range(5)]
    def fr(d,f,sel):
        for (a,b,c,e,h) in sel:
            px=(a-f*55*VEL)%1980-300; u=(f/12+e)%1 if VEL else 0; pulo=h*4*u*(1-u); sombra_chao(d,px,b+50*c,46*c,9,(110,120,60),.35); por(d,lj(round(c,2),int(-f*20*VEL/10)*10%360),px-65,b-65-pulo)
    def q(f):
        d=np.zeros((H,W,3),F32); rola(d,cam('c_fundo'),f*VEL*27.5+200,60); rola(d,cam('c_chao'),f*VEL*55,60); fr(d,f,[l for l in lar if l[1]<1560]); g=f//2*2; i=g%NC; sombra_chao(d,520,1566,210,22,(120,140,60),.5)
        a=ps('alb',i,s); l=ps('luz',i,s); k=limiar(cv2.GaussianBlur(l[...,2]/np.maximum(l[...,3],1),(0,0),2.5),.60,.03)[...,None]; o=a.copy(); o[...,:3]*=k+(1-k)*np.array([.82,.72,.80],F32); m=cv2.dilate((a[...,3]>128).astype(np.uint8)*255,cv2.getStructuringElement(2,(19,19))); m=cv2.GaussianBlur(m.astype(F32),(0,0),1); p=sobre(sobre(tinta(m,O),o),tinta(bordas(i,s,6),O)); 
        for k in range(4 if CORRE else 0): # poeira
            u=((g/18+k/4)%1); px=330-u*260-k*8; rr=int(14+36*u*(1-u)*2); cv2.circle(d,(int(px),1548-int(u*34)),rr+6,O,-1,cv2.LINE_AA); cv2.circle(d,(int(px),1548-int(u*34)),rr,(255,255,255),-1,cv2.LINE_AA)
        por(d,p,x,y); fr(d,f,[l for l in lar if l[1]>=1560])
        for k in range(3 if CORRE else 0): # suor
            u=((g/18*2+k/3)%1); cv2.ellipse(d,(int(470-u*150-k*20),int(480-60*np.sin(u*3)+k*46)),(17,9),-15,0,360,O,-1,cv2.LINE_AA); cv2.ellipse(d,(int(470-u*150-k*20),int(480-60*np.sin(u*3)+k*46)),(11,5),-15,0,360,(255,220,120),-1,cv2.LINE_AA)
        por(d,cam('c_hud'),0,20); por(d,cam('c_placa'),610,275+8*np.sin(f*.35)); return d
    return q
# ============ 5 cidade
def s5():
    ys=np.arange(H,dtype=F32)[:,None,None]; w=np.clip(np.maximum((640-ys)/420,(ys-1560)/260),0,1); 
    @lru_cache(None)
    def pila(t): a=txt(t,'Inter-700',54 if len(t)<18 else 40,(62,44,38)); w=a.shape[1]+(70 if CORRE and 'balao' not in TX else 46); return a,caixa(w,104,52,(255,255,255)),cv2.GaussianBlur(np.pad(caixa(w,104,52,(90,60,50)),((30,30),(30,30),(0,0))),(0,0),10)*.4
    def pl(d,t,yy):
        if not t: return
        a,p,b=pila(t); X=540-p.shape[1]/2; por(d,b,X-30,yy-18); por(d,p,X,yy); bola=CORRE and 'balao' not in TX; bola and cv2.circle(d,(int(X)+49,int(yy)+52),12,(60,70,240),-1,cv2.LINE_AA); por(d,a,X+(57 if bola else 23),yy+(0 if len(t)<18 else 9))
    def q(f):
        d=cv2.imread(f'cidade/{ACAO}/{f%72:02d}.png').astype(F32); b=cv2.GaussianBlur(cv2.resize(d,(540,960),interpolation=cv2.INTER_AREA),(0,0),5.5); d=d*(1-w)+cv2.resize(b,(W,H))*w; v=27+int((np.sin(f*.3)+1)*.9+.3); yy=250+7*np.sin(f/36*np.pi*2); pl(d,TX.get('balao',f'{v} km/h' if CORRE else ''),yy); return d*1.02+2
    return q
# ============ 6 quadrinho
def s6():
    s=.90; O=hexa('#0a0420'); C,M_=hexa('#19d8ff'),hexa('#ff2f9a'); ys,xs=np.mgrid[0:H,0:W].astype(F32); pt=(np.cos((xs+ys)*.42)+np.cos((xs-ys)*.42))/4+.5
    def tri(a,l,alb,sh):       # cores chapadas + retícula
        k1=limiar(l,.30,.04)[...,None]; k2=limiar(l,.30+.42*pt[:sh[0],:sh[1]],.08)[...,None]; al=a[...,None]/255; A=alb[...,:3]/np.maximum(alb[...,3:],1)*255
        am=perto(A,'camisa')[...,None]; vm=perto(A,'cachecol')[...,None]; pe=perto(A,'pele')[...,None]; az=perto(A,'calca')[...,None]; Y=hexa('#ffe03a') if COR['camisa']=='ffc21a' else np.clip(CB['camisa']*1.25+20,0,255); VM=M_ if COR['cachecol']=='e23a2e' else np.clip(CB['cachecol']*1.1,0,255); br=(A.min(2)>200)[...,None]
        claro=np.where(am,Y,np.where(vm,VM,np.where(pe,hexa('#ff9f7a'),np.where(az,C,np.where(br,hexa('#ffffff'),hexa('#3a1a6e')))))); meio=np.where(am,hexa('#ff5a4a'),np.where(vm,hexa('#a00a6a'),np.where(pe,hexa('#c0307a'),np.where(az,hexa('#4a2ad0'),np.where(br,C,O))))); esc=np.where(am,hexa('#7a0f6a'),np.where(pe,hexa('#4a0f5e'),O)); c=(esc*(1-k1)+k1*(meio*(1-k2)+k2*claro)).astype(F32); return np.dstack([c*al,a])
    @lru_cache(None)
    def bon(i):
        l=ps('luz',i,s); a=l[...,3]; L=cv2.GaussianBlur(l[...,2]/np.maximum(a,1),(0,0),1.6); m=cv2.GaussianBlur(cv2.dilate((a>128).astype(np.uint8)*255,cv2.getStructuringElement(2,(23,23))).astype(F32),(0,0),1); m2=cv2.dilate(m,cv2.getStructuringElement(2,(11,11)))
        h,w=a.shape; global_pt=None; pp=np.pad(L,((0,0),(0,0))); full=np.zeros((H,w),F32)
        return sobre(sobre(sobre(tinta(m2,(255,255,255)),tinta(m,O)),tri2(a,L,ps('alb',i,s))),tinta(bordas(i,s,5),O))
    ys2,xs2=np.mgrid[0:HP,0:1500].astype(F32); pt2=(np.cos((xs2+ys2)*.42)+np.cos((xs2-ys2)*.42))/4+.5
    def tri2(a,L,alb):
        nonlocal pt; g=pt; pt=pt2; r=tri(a,L,alb,a.shape); pt=g; return r
    ca=cv2.imread('passes/close_alb.png',-1).astype(F32); cl=cv2.imread('passes/close_luz.png',-1).astype(F32); 
    face=tri2(ca[...,3],cv2.GaussianBlur(cl[...,2]/255,(0,0),2),np.dstack([ca[...,:3]*ca[...,3:]/255,ca[...,3]])); 
    A=ca[...,:3]; e=np.zeros(A.shape[:2],np.uint8); [e.__ior__((np.abs(A-np.roll(A,k,ax)).max(2)>26).astype(np.uint8)*255) for ax in (0,1) for k in (2,)]; face=sobre(face,tinta(cv2.GaussianBlur(cv2.dilate(e,np.ones((3,3),np.uint8)).astype(F32),(0,0),1),O)); face=cv2.resize(face,None,fx=1.75,fy=1.75)
    def mascara(p): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(p)],255,cv2.LINE_AA); return (m.astype(F32)/255)[...,None]
    P1=[[34,34],[1046,34],[1046,268],[34,330]]; P2=[[34,372],[1046,310],[1046,1530],[34,1470]]; P3=[[34,1512],[1046,1572],[1046,1886],[34,1886]]; m1,m2,m3=map(mascara,(P1,P2,P3))
    rr=np.random.default_rng(1); ch=[(rr.uniform(0,W),rr.uniform(0,H),rr.uniform(40,130),rr.choice(3)) for _ in range(130)]
    def chuva(d,g):
        for a,b,l,c in ch: X=(a-g*38)%1200-60; Y=(b+g*150)%2000-60; cv2.line(d,(int(X),int(Y)),(int(X-l*.22),int(Y+l)),[tuple(map(float,C)),(255.,235.,255.),tuple(map(float,M_))][c],2,cv2.LINE_AA)
    def q(f):
        g=f//2; d=np.zeros((H,W,3),F32)+O*.9; z=1+.0
        a=np.zeros((H,W,3),F32); rola(a,cam('q_cidade'),g*VEL*12+900,-430); lt=np.zeros_like(a); 
        for k in range(10): cv2.line(a,(0,40+k*30),(W,20+k*28),(255,60,190) if k%2 else (255,216,25),1,cv2.LINE_AA)
        chuva(a,g); d=d*(1-m1)+a*m1
        b=np.zeros((H,W,3),F32); rola(b,cam('q_cidade'),g*VEL*55,30); rola(b,cam('q_chao'),g*VEL*110,30); chuva(b,g); i=g*2%NC; x,y=onde(s,560,1425)
        rf=cv2.GaussianBlur(bon(i)[::-1],(0,0),4)*.45; por(b,rf,x,1437-(bon(i).shape[0]-PY*s)); por(b,bon(i),x,y)
        r=np.random.default_rng(g)
        for k in range(12 if CORRE else 0): Y_=r.uniform(560,1330); L=r.uniform(100,330); X=r.uniform(-60,260); cv2.line(b,(int(X),int(Y_)),(int(X+L),int(Y_)),(255,255,255),int(r.integers(3,8)),cv2.LINE_AA)
        d=d*(1-m2)+b*m2
        c=np.zeros((H,W,3),F32)+(M_*.75 if g%6<5 else C); 
        for k in range(26): an=k*np.pi*2/26+g*.05; cv2.line(c,(540,1730),(int(540+np.cos(an)*1300),int(1730+np.sin(an)*1300)),tuple(map(float,hexa('#5a0a9e'))),26,cv2.LINE_AA)
        por(c,face,-800-g*1.2+20,593); d=d*(1-m3)+c*m3
        for p in (P1,P2,P3): cv2.polylines(d,[np.array(p)],True,(255,255,255),9,cv2.LINE_AA)
        u=min(1,(g+1)/5); sc=[.5,1.12,1.18,.97,1.0][min(4,g)]+.012*np.sin(g*1.3); t=cam('q_grito'); t=cv2.resize(t,None,fx=sc*.86,fy=sc*.86); por(d,t,545-t.shape[1]/2,462-t.shape[0]/2)
        e=d.copy(); e[:,4:,2]=d[:,:-4,2]; e[:,:-4,0]=d[:,4:,0]; return grao(e,g,5)
    return q
# ============ 7 rabisco
def s7():
    J=json.load(open(f'passes/{ACAO}/juntas.json')); 
    def q(f):
        g=f//3; r=np.random.default_rng(g%8+1); d=np.full((H,W,3),255,np.uint8)
        def lin(P,c,e,am=6,fech=False,n=9):
            P=[np.array(p,float) for p in P]; P=P+[P[0]] if fech else P; o=[]
            for a,b in zip(P[:-1],P[1:]): 
                for u in np.linspace(0,1,n,endpoint=False): o.append(a+(b-a)*u+r.normal(0,am*.45,2))
            o.append(P[-1]); cv2.polylines(d,[np.array(o).astype(np.int32)],False,c,e,cv2.LINE_8)
        def rab(cx,cy,a,b,c,e,n=26):   # preenche rabiscando
            T=np.linspace(-1,1,n); o=[(cx+(1 if k%2 else -1)*a*np.sqrt(max(.05,1-t*t))+r.normal(0,5),cy+t*b+r.normal(0,4)) for k,t in enumerate(T)]; cv2.polylines(d,[np.array(o).astype(np.int32)],False,c,e,cv2.LINE_8)
        cir=lambda cx,cy,a,b,c,e,am=6: lin([(cx+np.cos(t)*a,cy+np.sin(t)*b) for t in np.linspace(0,6.6,16)],c,e,am,n=3)
        K=(0,0,0); rab(890,250,88,88,(40,215,255),13,30); [lin([(890+np.cos(t)*125,250+np.sin(t)*125),(890+np.cos(t)*r.uniform(175,205),250+np.sin(t)*r.uniform(175,205))],(20,140,255),9,5,n=3) for t in np.linspace(0,5.7,10)]
        for px,py,e in ((250,300,1),(610-g*4,470,.6)): lin([(px+np.cos(t)*150*e*(1+.16*np.sin(t*6)),py+np.sin(t)*70*e*(1+.2*np.sin(t*5))) for t in np.linspace(0,6.28,20)],(240,180,60),10,5,n=2); rab(px,py,100*e,38*e,(255,225,150),12,12)
        G=1475; lin([(0,G),(1080,G+6)],(60,190,40),12,7,n=30)
        for k in range(30): X=(k*41-g*60*VEL)%1230-70; lin([(X,G),(X+14,G-34),(X+28,G)],(60,190,40),7,4,n=2)
        for k,c in enumerate([(60,60,235),(230,120,40),(200,60,200)]): X=(k*430+200-g*60*VEL)%1290-100; lin([(X,G),(X,G-90)],(60,190,40),9,4,n=4); rab(X,G-104,24,24,c,10,9)
        X=(700-g*60*VEL)%1700-300; lin([(X,G),(X,G-330),(X+230,G-330),(X+230,G)],(80,90,150),10,6); lin([(X-30,G-325),(X+115,G-450),(X+262,G-325)],(50,50,220),12,6); lin([(X+90,G),(X+90,G-110),(X+150,G-110),(X+150,G)],(80,90,150),8,4)
        j=J[g*3%NC//DIV]; s=1.06; ox,oy=onde(s,540,G-4); p={k:np.array([v[0]*s+ox,v[1]*s+oy]) for k,v in j.items()}; ne=p['neck']; hd=p['head']+[22,-108]
        esq=lambda a,c,e: lin(a,c,e,7)
        for L in 'rl':
            if L=='l': # corpo por cima do lado de trás
                pe=p['pelvis']; rab(*((ne+pe)/2),78,(pe[1]-ne[1])/2+24,CT['camisa'],22,20); lin([ne+[-66,10],pe+[-62,34],pe+[62,34],ne+[70,14]],K,13,7,True)
            c=tuple(min(255,v*1.35) for v in CT['calca']); esq([p[L+'Hip'],p[L+'Kn'],p[L+'An']],K,50); esq([p[L+'Hip'],p[L+'Kn'],p[L+'An']],c,28); a=p[L+'An']; v=p[L+'An']-p[L+'Kn']; v=v/np.linalg.norm(v); t=np.array([v[1],-v[0]]); t=t if t[0]>-.3 else -t; cv2.line(d,tuple((a-t*10).astype(int)),tuple((a+t*74).astype(int)),K,52); cv2.line(d,tuple((a-t*6).astype(int)),tuple((a+t*70).astype(int)),(50,50,230),30)
            esq([p[L+'Sh'],p[L+'El'],p[L+'Wr']],K,44); esq([p[L+'Sh'],p[L+'El'],p[L+'Wr']],CT['camisa'],24); w=p[L+'Wr']; cv2.circle(d,tuple(w.astype(int)),30,K,-1); cv2.circle(d,tuple(w.astype(int)),18,tuple(v*1.2 for v in CT['pele']),-1)
        B=ne+[-20,-10]
        for k in (0,1): P=[B+([-u*330,-20*u+k*46*u+30*np.sin(u*7-g*1.6+k)] if CORRE else [-u*(110 if VEL else 46)-34*min(1,u*4)-k*22,u*250+8*np.sin(u*5-g*.5+k)]) for u in np.linspace(0,1,9)]; lin(P,K,42,3,n=3); lin(P,CT['cachecol'],24,3,n=3)
        cv2.ellipse(d,tuple(hd.astype(int)),(98,112),0,0,360,tuple(v*1.2 for v in CT['pele']),-1); cir(*hd,98,112,K,13,5); rab(hd[0]-14,hd[1]-92,96,34,(20,30,50),22,12); [lin([hd+[a,-104],hd+[a-24,-160+abs(a)*.4]],(20,30,50),15,5,n=3) for a in (-70,-35,0,35,66)]
        for a,R_ in ((18,27),(72,22)): cv2.circle(d,tuple((hd+[a,-12]).astype(int)),R_,(255,255,255),-1); cv2.circle(d,tuple((hd+[a,-12]).astype(int)),R_,K,8); cv2.circle(d,tuple((hd+[a+7+r.integers(-3,4),-12]).astype(int)),8,K,-1)
        m=hd+[46,54]; cv2.ellipse(d,tuple(m.astype(int)),(31,24),0,0,180,K,-1); cv2.ellipse(d,tuple(m.astype(int)),(31,24),0,0,180,K,8); lin([ne+[-52,-8],ne+[62,0]],CT['cachecol'],42,3)
        for k in range(3 if CORRE else 0): lin([(150-k*26,900+k*120),(50-k*20,900+k*120+8)],K,10,5,n=4)
        o=d.astype(F32); 
        for t,yy in zip(TX.get('rabisco',['ele só queria','chegar na hora']),(1530,1680)):
            a=treme(txt(t,'PatrickHand-400',min(156,int(156*15/max(15,len(t)))),K,False),g%3,2.2,30); a[...,3]=(a[...,3]>127)*255; a=sobre(a,np.roll(a,3,1)); a=sobre(a,np.roll(a,3,0)); por(o,a,540-a.shape[1]/2,yy)
        return o
    return q
# ============ 8 corrida neon
def s8():
    s=1.08; x,y=onde(s,560,1560); led=borra_h(cam('v_led'),26); pis=borra_h(cam('v_pista'),40); fun=borra_h(cam('v_fundo'),7); gl=lambda a,n:cv2.GaussianBlur(a,(0,0),n)
    @lru_cache(None)
    def riv(i,q,sc): a=cv2.imread(f'passes/{"correr/" if q=="beleza" else ""}{q}_{i:02d}.png',-1).astype(F32); a[...,:3]*=a[...,3:]/255; a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); 
    @lru_cache(None)
    def riv(i,q,sc):
        a=cv2.imread(f'passes/{"correr/" if q=="beleza" else ""}{q}_{i:02d}.png',-1).astype(F32); a[...,:3]*=a[...,3:]/255; a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); g=a[...,:3].mean(2,keepdims=True); a[...,:3]=(a[...,:3]*.45+g*np.array([.75,.45,.3],F32))*.75; return cv2.GaussianBlur(a,(0,0),1.1)
    def rot(d,t1,t2,X,Y,big,c2):
        a=txt(t1,'Inter-700',46 if big else 30,(60,25,10) if big else (255,255,255)); b=txt(t2,'Inter-700',46 if big else 30,c2); w=a.shape[1]+b.shape[1]-14; h=96 if big else 62; por(d,caixa(w,h,16,(255,255,255) if big else (50,22,8),255 if big else 215),X,Y); q=(h-a.shape[0])/2-(3 if big else 2); por(d,a,X+2,Y+q); por(d,b,X+a.shape[1]-28,Y+q); return w
    ETQ=TX.get('corredor','JOVEM') if CORRE or 'corredor' in TX else ''
    def q(f):
        d=np.zeros((H,W,3),F32); rola(d,fun,f*VEL*13.75,70); rola(d,led,f*VEL*27.5,70); rola(d,pis,f*VEL*55,70); u=f/72; et=[]
        for (nm,sc,cx,ch,txa,txb,ty) in () if not CORRE else (('beleza',.5,170-u*90,1410,TX.get('rival1',['VIZINHO','19 km/h'])[0]+' ',TX.get('rival1',['VIZINHO','19 km/h'])[1],872),('bike',.6,400-u*110,1450,TX.get('rival2',['BIKE','25 km/h'])[0]+' ',TX.get('rival2',['BIKE','25 km/h'])[1],792)):
            a=riv((f+7)%18 if nm=='beleza' else (f//1)%24,nm,sc); X,Y=onde(sc,cx,ch); rf=a[::-1]*.3; por(d,gl(rf,3),X,ch+6-(a.shape[0]-PY*sc)); por(d,a,X,Y); top=ch-1.93*520*sc if nm=='beleza' else ch-1.72*520*sc
            cv2.line(d,(int(cx+20),ty+60),(int(cx+20),int(top)),(255,220,170),2,cv2.LINE_AA); et.append((txa,txb,cx-(290 if nm=='bike' else 130),ty))
        i=f%NC; p=ps('pista',i,s); al=p[...,3:]; 
        t=np.zeros((p.shape[0],p.shape[1],3),F32); src=p[...,:3]*.55; k=161; t=cv2.filter2D(np.pad(src,((0,0),(0,0),(0,0))),-1,(np.linspace(0,1,k,dtype=F32)[None]/(k/2)*(1 if CORRE else 0)),anchor=(0,0)); T=np.dstack([t,np.zeros(t.shape[:2],F32)]); 
        rf=gl(p[::-1]*np.linspace(.55,0,p.shape[0],dtype=F32)[:,None,None],3.5); por(d,rf,x,1572-(p.shape[0]-PY*s)); sombra_chao(d,560,1566,190,14,(30,8,0),.7)
        h_,w_=t.shape[:2]; X,Y=int(x),int(y); x0=max(0,-X); y0=max(0,-Y); w1=min(w_,W-X); h1=min(h_,H-Y); d[Y+y0:Y+h1,X+x0:X+w1]+=t[y0:h1,x0:w1]*1.1
        r=np.random.default_rng(f//2)
        for k in range(16 if CORRE else 0): yy=r.uniform(500,1500); X_=r.uniform(-200,500); cv2.line(d,(int(X_),int(yy)),(int(X_+r.uniform(120,420)),int(yy)),(255,215,120) if k%3 else (60,150,255),int(r.integers(2,5)),cv2.LINE_AA)
        [rot(d,a_,b_,max(24,X_),Y_,False,(255,216,90)) for a_,b_,X_,Y_ in et]
        por(d,p,x,y); 0 if not ETQ else cv2.line(d,(640,412),(640,470),(255,255,255),3,cv2.LINE_AA); v=min(28,int(19+f*.6)); ETQ and rot(d,TX.get('corredor','JOVEM')+' ',TX.get('marca',f'{v} km/h'),480,318,True,(20,100,255))
        b=cv2.GaussianBlur(cv2.resize(np.clip(d-150,0,255),(270,480)),(0,0),7); d+=cv2.resize(b,(W,H))*.75; return grao(d,f,3)
    return q
# ============ 9 caderno
def s9():
    s=1.08; x,y=onde(s,565,1470); az=np.array([160,52,34],F32); ys,xs=np.mgrid[0:int(HP*s),0:int(1500*s)].astype(F32); pap=cam('n_papel')[...,:3]
    def hach(an,esp,g,seed):
        r=np.random.default_rng(seed); n=cv2.resize(r.standard_normal((40,50)).astype(F32),(xs.shape[1],xs.shape[0]),interpolation=cv2.INTER_CUBIC)*2.0; u=xs*np.cos(an)+ys*np.sin(an)+n; v=np.abs(((u/esp)%1)-.5)*esp; fal=cv2.resize(r.uniform(.35,1.15,(90,110)).astype(F32),(xs.shape[1],xs.shape[0])); return np.clip((g-v)/1.0+.5,0,1)*fal
    hs=[[hach(.62,11,1.7,k),hach(-.75,12,1.6,k+20),hach(.15,8,1.9,k+40)] for k in range(3)]
    @lru_cache(None)
    def bon(i,k):
        a=ps('alb',i,s); l=ps('luz',i,s)[...,2]/255; al=a[...,3]/255; tom=(a[...,:3]@np.array([.15,.5,.35],F32))/255; v=tom*.62+cv2.GaussianBlur(l,(0,0),3)*.42; h=hs[k]; t=np.zeros_like(v)
        for q,(lim,e) in enumerate(((.62,h[0]),(.40,h[1]),(.24,h[2]))): t=np.maximum(t,limiar(lim-v+.5,.5,.10)*e)
        t=np.maximum(t*(al>.5),0)*225; e=np.maximum(bordas(i,s,3,0,k,2.),bordas(i,s,3,0,k+9,2.6)*.7); m=np.maximum(t*.85,e); o=tinta(np.clip(m,0,245),az); fundo=tinta(al*215,(236,242,246)); return sobre(fundo,o)
    def pag(f):
        g=f//3; d=pap.copy(); n=treme(cam('n_rabisco'),g%3,1.6,40) if False else cam('n_rabisco'); rola(d,n,g*VEL*82.5,70,.8); por(d,bon(g*3%NC,g%3),x+(g%3-1),y); por(d,cam('n_texto'),0,1590); 
        r=np.random.default_rng(g)
        for k in range(6 if CORRE else 0): yy=int(700+k*120+r.integers(-20,20)); X=int(r.integers(20,170)); cv2.line(d,(X,yy),(X+int(r.integers(70,170)),yy+int(r.integers(-3,4))),tuple(map(float,az)),3,cv2.LINE_AA)
        return d
    def q(f):   # a cada 6 desenhos a folha vira
        d=pag(f); c=f%36
        if c<6 and f>5:
            u=suave((c+1)/7); ant=pag(f-c-1); xc=int(W*(1-u)); 
            if xc>4: d[:,:xc]=ant[:,:xc]; k=min(260,int(W-xc)); 
            k=min(int(300*np.sin(u*np.pi)+20),W-xc) if xc>0 else 0
            if k>8: v=cv2.resize(pap[:,W-k*2:W][:,::-1],(k,H)); g=np.interp(np.linspace(0,1,k),[0,.35,1],[.72,1.0,.86])[None,:,None]; d[:,xc:xc+k]=v*g; sm=np.linspace(.62,1,70)[None,:,None]; z=d[:,xc+k:xc+k+70]; z*=sm[:,:z.shape[1]]
        else:
            t=150; tri=np.array([[W-t,H],[W,H-t],[W-t*.86,H-t*.86]]).astype(np.int32); cv2.fillPoly(d,[np.array([[W-t,H],[W,H-t],[W,H]],np.int32)],(120,128,134)); cv2.fillPoly(d,[tri],(214,224,230),cv2.LINE_AA); cv2.polylines(d,[tri],True,(150,160,168),3,cv2.LINE_AA)
        return grao(d,f//3,3)
    return q
# ============ 10 floresta
def s10():
    s=1.02; x,y=onde(s,545,1510); lo=pincel(cv2.GaussianBlur(cam('f_longe'),(0,0),3),(34,18),1,True,var=7); me=pincel(cam('f_meio'),(20,10),2,True,var=9); ch=pincel(cam('f_chao'),(20,11),3,True,var=8); fr=cv2.GaussianBlur(cam('f_frente'),(0,0),4)
    ys,xs=np.mgrid[0:H,0:W].astype(F32); u=(xs-ys*-.42); r=np.random.default_rng(8); tex=cv2.GaussianBlur(ruido(9,HP,1500,60),(0,0),9)
    raios=sum(np.exp(-((u-c)/w)**2)*o for c,w,o in ((560,34,.8),(760,70,1),(930,26,.6),(1130,88,1),(1350,40,.7)))*np.interp(np.arange(H),[0,300,1500,1700],[.3,.9,.5,0]).astype(F32)[:,None]
    part=[(r.uniform(0,W),r.uniform(200,1600),r.uniform(2,6),r.uniform(0,6)) for _ in range(60)]
    @lru_cache(None)
    def bon(i):
        b=ps('beleza',i,s); a=b[...,3:]; c=b[...,:3]*np.array([.62,.92,.95],F32); l=ps('luz',i,s)[...,2:3]/255; c=c*(.62+.55*l)+a*np.array([.05,.08,.02],F32); e=cv2.erode(a[...,0],np.ones((9,9))); rim=np.clip(a[...,0]-np.roll(np.roll(a[...,0],9,0),-7,1),0,255)[...,None]; c=c+rim*np.array([.35,.85,.95],F32)*.7; o=np.dstack([np.minimum(c,a),a[...,0]]); p=pincel(o,(13,7,4),i,dens=1.5,var=6); return p*.86+o*.14
    def q(f):
        d=np.zeros((H,W,3),F32); rola(d,lo,f*VEL*7+300,70); rola(d,me,f*VEL*27.5,70); d*=np.array([1.,1.,1.]); rola(d,ch,f*VEL*55,70); i=f//2*2%NC; sombra_chao(d,535,1516,220,26,(30,50,15),.6); p=bon(i); 
        t=np.roll(tex,-f*14,1)[:p.shape[0],:p.shape[1]]; t=cv2.resize(t,(p.shape[1],p.shape[0])); k=(1+.55*np.clip(t*2.2,-.7,.8))[...,None]; p=p.copy(); p[...,:3]=np.minimum(p[...,:3]*k,p[...,3:]); por(d,p,x,y); pu=1+.07*np.sin(f/72*4*np.pi); d+=raios[...,None]*np.array([95,190,205],F32)*.5*pu
        for a,b,rr,e in part: X=(a-f*rr*1.6)%W; Y=b+np.sin(f*.12+e)*24; cv2.circle(d,(int(X),int(Y)),int(rr),(150,245,255),-1,cv2.LINE_AA)
        rola(d,borra_h(fr,1),f*VEL*82.5,115); b=cv2.GaussianBlur(cv2.resize(d,(270,480)),(0,0),12); d=d*.84+cv2.resize(b,(W,H))*.24; v=1-.30*(((xs/W-.5)*1.5)**2+((ys/H-.45)*1.3)**2); return grao(d*v[...,None],f//2,3)
    return q
if __name__=='__main__':
    n=int(sys.argv[1]); q=globals()[f's{n}'](); c=lambda a:np.clip(a,0,255).astype(np.uint8)
    if len(sys.argv)>2:
        os.makedirs('prova',exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): cv2.imwrite(os.environ.get('PROVA',f'prova/{n:02d}_{f:02d}.jpg'),c(q(f)))
    else:
        os.makedirs('clipes',exist_ok=True); NF=int(os.environ.get('NF',NF)); saida=os.environ.get('SAIDA',f'clipes/{n:02d}.mp4'); p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 13 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {saida}'.split(),stdin=subprocess.PIPE)
        for f in range(NF): p.stdin.write(c(q(f)).tobytes())
        p.stdin.close(); p.wait()
