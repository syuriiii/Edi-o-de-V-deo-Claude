import cv2,numpy as np,json,sys,math,subprocess,os
from multiprocessing import Pool
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1440,24,22.0
P='../pecas/';LT='../letras/'
AS=1080/1086; AY=0
def rd(p): 
    a=cv2.imread(p,-1).astype(np.float32); a[...,:3]*=a[...,3:]/255; a[...,3]/=255; return a
def mips(a):
    m=[a]
    while min(m[-1].shape[:2])>24 and len(m)<6: m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return m
def tint(a,mul,add=(0,0,0)): 
    b=a.copy(); b[...,:3]=b[...,:3]*np.array(mul,np.float32)+np.array(add,np.float32)*b[...,3:]; return b
def shad(a,k,op):
    pad=int(k*3); s=np.pad(a[...,3],pad); s=cv2.GaussianBlur(s,(0,0),k)*op; o=np.zeros(s.shape+(4,),np.float32); o[...,3]=s; return o
class Im:
    def __init__(s,a,sh=None):
        s.w,s.h=a.shape[1],a.shape[0]; s.m=mips(a); s.s=None
        if sh: s.s=mips(shad(a,*sh)); s.sw,s.sh=s.s[0].shape[1],s.s[0].shape[0]
def blit(F,m,cx,cy,sc,rot=0,al=1.,ax=.5,ay=.5,add=False):
    if al<=.004 or sc<=.004: return
    k=0
    while k+1<len(m) and sc*2**k<.55: k+=1
    a=m[k]; h,w=a.shape[:2]; q=sc*m[0].shape[1]/w; r=math.radians(rot); c,s=math.cos(r)*q,math.sin(r)*q
    px,py=ax*w,ay*h
    co=[(c*(x-px)-s*(y-py)+cx,s*(x-px)+c*(y-py)+cy) for x,y in((0,0),(w,0),(0,h),(w,h))]
    x0=max(int(min(p[0] for p in co))-1,0);x1=min(int(max(p[0] for p in co))+2,W);y0=max(int(min(p[1] for p in co))-1,0);y1=min(int(max(p[1] for p in co))+2,H)
    if x0>=x1 or y0>=y1: return
    M=np.array([[c,-s,cx-c*px+s*py-x0+(c-s)/2-.5],[s,c,cy-s*px-c*py-y0+(s+c)/2-.5]],np.float64)
    b=cv2.warpAffine(a,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    R=F[y0:y1,x0:x1]
    if add: R+=b[...,:3]*al
    else: R*=1-b[...,3:]*al; R+=b[...,:3]*al
def cl(x): return 0. if x<0 else 1. if x>1 else x
def eo(x): return 1-(1-cl(x))**4          # assenta macio, sem quique
def ei(x): return cl(x)**3
def io(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def mix(a,b,k): return a+(b-a)*k
def rnd(i,k=0): return (math.sin(i*127.1+k*311.7+7.3)*43758.5453)%1*2-1
# ---- recursos
BG=np.load(LT+'fundo.npy').astype(np.float32)[240:1680]
Ls=json.load(open(LT+'letras.json'))
for o in Ls:
    o['im']=Im(rd(LT+o['n']+'.png'),(14,.55) if o['l']!='logo' else None)
by=lambda l,a=0,b=9999: sorted([o for o in Ls if o['l']==l and o['x0']>=a and o['x1']<=b],key=lambda o:o['x0'])

# desfoque de entrada de cada letra
for o in Ls:
    if o['l']!='logo':
        m=o['im'].m[2]; p=14; q=np.pad(m,((p,p),(p,p),(0,0))); o['bl']=mips(cv2.GaussianBlur(q,(0,0),4.5)); 
MARCA=mips(rd('../marca.png'))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def clipe(n,ini,dur,vel,tam=(W,H)):
    c=cv2.VideoCapture(f'../cine/{n}.mp4'); fr=[]
    while 1:
        ok,q=c.read()
        if not ok: break
        fr.append(q)
    return fr
CL={}
def pega(n,t):   # quadro no tempo t (s) do clipe, com mistura
    if n not in CL: CL[n]=clipe(n,0,0,1); 
    fr=CL[n]; x=min(max(t*24,0),len(fr)-1.001); i=int(x); w=x-i; a=fr[i].astype(np.float32)
    if w>.02: a=a*(1-w)+fr[i+1].astype(np.float32)*w
    return a
ox,oy=1330.,-430.; an=np.arctan2(yy-oy,ox-xx); ds=np.hypot(yy-oy,ox-xx)
def raio(c,w): return np.exp(-((an-c)/w)**2)
fall=np.exp(-ds/1500)*np.clip((ds-150)/500,0,1)
RAY=[(raio(.93,.10)+.55*raio(1.10,.05))*fall,(raio(1.02,.05)+.5*raio(.80,.05))*fall]
OURO=np.array([120,190,232],np.float32)/255
rg=np.random.default_rng(5); GR=[cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),.7)*3.2 for _ in range(4)]
# ---- layout das cenas: (letras, escala, x central, y central)
def lay(g,s,cx,cy,wx=0,wy=0):
    gx=(g[0]['x0']+g[-1]['x1'])/2; gy=cy_ref[g[0]['l']]
    return [(o,cx+(o['cx']-gx)*s+wx,cy+(o['cy']-gy)*s+wy,s) for o in g]
cy_ref=dict(l1=270,l2=430,l3=620,l4=755,l5=830,l6=938)
S1=lay(by('l1',0,381),2.35,540,235)+lay(by('l1',385,630),2.75,540,425)
S2a=lay(by('l1',650),2.0,540,140); S2b=lay(by('l2'),1.2,540,325); S2c=lay(by('l3'),1.2,480,553)
S3a=lay(by('l4',0,590),1.62,540,215); S3b=lay(by('l4',600),2.15,540,375); S3c=lay(by('l5'),2.3,540,540)
S4a=lay(by('l6',0,410),1.5,540,135); S4b=lay(by('l6',415,730),2.25,540,390); S4c=lay(by('l6',735),2.0,540,600)
def arte(o): return o['cx']*AS,o['cy']*AS+AY,AS

T3,T4,T5=7.25,10.85,14.4
def mostra(L,G,t,t0,st,sai=99.,dsai=.7,sobe=26,dx=0):
    """cada letra: foco suave + leve subida; saida em fusao"""
    k=1-io((t-sai)/dsai)
    if k<=0: return
    for i,(o,x,y,s) in enumerate(G):
        e=eo((t-t0-i*st)/1.15); al=io((t-t0-i*st)/.75)
        if al<=0: continue
        L.append((o,x,y+(1-e)*sobe-(1-k)*18,s,al*k,io((t-t0-i*st-.05)/.7)))
def pinta(F,L):
    for o,x,y,s,a,n in L: blit(F,o['im'].s,x+3*s,y+6*s,s/4,0,a*.9)
    for o,x,y,s,a,n in L:
        if n<1: blit(F,o['bl'],x,y,s,0,a*(1-n))
        blit(F,o['im'].m,x,y,s/4,0,a*n)
def cam2(F,t,z0,z1,t0,t1,cy=.7):
    z=mix(z0,z1,(t-t0)/(t1-t0)); M=np.array([[z*W/F.shape[1],0,W/2*(1-z)],[0,z*1920/F.shape[0],1920*cy*(1-z)-450]],np.float32)
    return cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def cor(F):   # so o navy e o dourado da arte
    h=cv2.cvtColor((np.clip(F,0,255)/255).astype(np.float32),cv2.COLOR_BGR2HSV); H_,S_,V_=h[...,0],h[...,1],h[...,2]
    q=np.clip((140-H_)/25,0,1)*np.clip((S_-.08)/.15,0,1); H2=np.where(H_<140,37+(H_-37)*.18,H_); H2=np.where((H_>=140),216+(H_-216)*.3,H2); rx=np.clip((H_-228)/25,0,1); S_=S_*(1-.7*rx)
    h=np.dstack([H2,S_*(1-.36*q),V_]).astype(np.float32); return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255
FOTO=cv2.resize(cv2.imread('../cine/pessoa.png'),(1080,1912),interpolation=cv2.INTER_AREA).astype(np.float32)
du=np.exp(-((np.hypot(*np.mgrid[-16:17,-16:17]))/4.5)**2).astype(np.float32); DU=[np.dstack([du*110,du*175,du*215,du])]
def poeira(F,t,f):
    for i in range(38):
        u=(rnd(i,11)*.5+.5+t*.006*(1+rnd(i,12)*.5))%1; v=(rnd(i,13)*.5+.5+t*.012*(1+rnd(i,15)*.5))%1
        x=960-u*430-v*330+rnd(i,17)*30; y=v*1150; blit(F,DU,x,y,.22+.3*abs(rnd(i,16)),0,f*(.35+.3*math.sin(t*.9+i*2)),add=True)
TOPO=(1-.42*np.clip(1-(yy-100)/800,0,1))[...,None]
BASE=(1-.45*np.clip((yy-1230)/210,0,1))[...,None]
def cena(n,t):
    if n=='pessoa':
        F=cor(cam2(FOTO,t,1.0,1.07,0,8)); l=mix(.6,1.08,io((t-1.0)/3.4)); F=F*l; poeira(F,t,io((t-1)/3)*.8)
    elif n=='broto': F=cor(cam2(pega('broto',(t-T3+.5)*1.08),t,1.07,1.0,T3-.5,T4+.6))
    else: F=cor(cam2(pega('caminho',(t-T4+.4)*.98),t,1.0,1.07,T4-.4,T5+1))*.96
    return F*TOPO*BASE
def quadro(t):
    pesos=[]; f1=io((t-T3+.45)/.95); f2=io((t-T4+.45)/.95); f3=io((t-T5+.1)/1.5)
    F=np.zeros((H,W,3),np.float32)
    if f1<1: F+=cena('pessoa',t)*(1-f1)
    if f1>0 and f2<1: F+=cena('broto',t)*(f1*(1-f2))
    if f2>0 and f3<1: F+=cena('caminho',t)*(f2*(1-f3))
    if f3>0: F+=BG*f3
    # pomba: desce devagar pela luz
    if 2.3<t<T3+.6:
        a=pega('pomba',(t-2.3)*.92); mx=cv2.GaussianBlur(a.max(2),(0,0),1.2); al=np.clip((mx-16)/46,0,1); al=al*al*(3-2*al)
        ed=np.minimum(np.minimum(np.arange(a.shape[1]),np.arange(a.shape[1])[::-1])[None,:],np.minimum(np.arange(a.shape[0]),np.arange(a.shape[0])[::-1])[:,None]); al=al*np.clip(ed/40,0,1)
        g=a.mean(2,keepdims=True); a=(g+(a-g)*.8)*.92; im=mips(np.dstack([a*al[...,None],al]).astype(np.float32))
        k=1-(1-cl((t-2.3)/4.2))**2.2; x=mix(930,815,k); y=mix(590,820,k); blit(F,im,x,y,mix(520,440,k)/a.shape[1],0,io((t-2.35)/1.5)*(1-f1))
    L=[]
    mostra(L,S1[:5],t,.25,.07,2.75); mostra(L,S1[5:],t,.65,.07,2.85)
    mostra(L,S2a,t,3.45,.055,T3-.35); mostra(L,S2b,t,3.95,.07,T3-.3); mostra(L,S2c,t,4.6,.075,T3-.25)
    mostra(L,S3a,t,7.6,.055,T4-.4); mostra(L,S3b,t,8.45,.055,T4-.35); mostra(L,S3c,t,9.05,.06,T4-.3)
    mostra(L,S4a,t,11.15,.065,T5-.35); mostra(L,S4b,t,11.7,.085,T5-.3); mostra(L,S4c,t,12.4,.085,T5-.25)
    if t>T5:
        for ln,t0,st in(('l1',14.75,.03),('l2',15.15,.05),('l3',15.55,.055),('l4',15.95,.028),('l5',16.4,.035),('l6',16.75,.07)):
            mostra(L,[(o,)+arte(o) for o in by(ln)],t,t0,st,sobe=16)
    pinta(F,L)
    # marca d'agua: discreta nas cenas, assume o lugar da assinatura no final
    k=io((t-15.0)/1.9); lw=mix(250,480,k); m=MARCA; a=mix(.72*io((t-.2)/1.0),1,k); y=mix(1372,1280*AS+AY,k)
    blit(F,m,540,y,lw/2125,0,a)
    if t>18.6:   # um unico brilho lento no dourado da marca
        p=(t-18.6)/1.5; x0=540-480/2+480*(.40+.75*p); r=np.exp(-(((xx[1200:1350]-x0)+(yy[1200:1350]-1273)*.5)/26)**2)[...,None]; R=F[1200:1350]; bri=np.clip((R[...,2:3]-90)/90,0,1)*np.clip((R[...,1:2]-55)/50,0,1); 
        if 0<p<1: R+=R*r*bri*.55*math.sin(math.pi*p)
    if t>16: F+=(RAY[0]*(13*(.5-.5*math.cos((t-16)*1.25))))[...,None]*OURO*np.clip(1-F.max(2,keepdims=True)/140,0,1)
    return F
def frame(i,sub=1):
    t=i/FPS; A=quadro(t); A=A*io((t+.8)/1.1)
    if t>DUR-.01: pass
    A=A+GR[i%4][...,None]*.45; return np.clip(A,0,255).astype(np.uint8)
def lote(a):
    i0,i1,f=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); return f
if __name__=='__main__':
    if sys.argv[1]=='folha':
        ts=[float(x) for x in sys.argv[3].split(',')]; 
        with Pool(4) as p: fs=p.starmap(frame,[(int(t*FPS),) for t in ts])
        n=int(sys.argv[4]) if len(sys.argv)>4 else 6; fs=[cv2.resize(f,(360,480),interpolation=cv2.INTER_AREA) for f in fs]
        for f,t in zip(fs,ts): cv2.putText(f,f'{t}',(8,24),0,.6,(80,255,80),2)
        while len(fs)%n: fs.append(fs[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(fs[i:i+n]) for i in range(0,len(fs),n)]))
    else:
        N=int(DUR*FPS); b=[(i,min(i+42,N),f'p{i:04d}.mp4') for i in range(0,N,42)]
        with Pool(4) as p: r=p.map(lote,b,chunksize=1)
        open('l.txt','w').write(''.join(f"file '{f}'\n" for f in r)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','l.txt','-c','copy','../mudo.mp4'],check=True)
