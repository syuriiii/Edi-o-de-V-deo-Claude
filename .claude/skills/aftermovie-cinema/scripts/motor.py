import cv2,numpy as np,subprocess,os,sys,hashlib,math
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
sys.path.insert(0,os.environ.get('PROJETO',os.getcwd())); import plano as p   # plano.py mora na pasta do projeto
Image.MAX_IMAGE_PIXELS=None; cv2.setNumThreads(1)
W,HT,FPS=1920,1080,30; P=p.P; CA=P+'cacheh/'; os.makedirs(CA,exist_ok=True); OW,OH=2034,1144
# ---------- takes
def info(a):
    import json
    s=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:stream_side_data=rotation:format=duration','-of','json',a],capture_output=True,text=True).stdout)
    st=s['streams'][0]; w,h=st['width'],st['height']; r=[x.get('rotation',0) for x in st.get('side_data_list',[])]
    if r and abs(r[0])%180==90: w,h=h,w
    return w,h
def cache(s,tw=OW,th=OH):
    d=s['t1']-s['t0']; sp=s.get('sp',1); n=int(math.ceil(d*FPS))+3
    k=hashlib.md5(repr((s['a'],s['i'],round(d,3),sp,s.get('z',1),s.get('fx',.5),s.get('fy',.5),tw,th)).encode()).hexdigest()[:12]; f=CA+k+'.mp4'
    if os.path.exists(f): return f,n
    w,h=info(s['a']); y0=0
    if s['a']==p.H: y0,h=62,h-124      # tarja preta do trailer
    z=s.get('z',1); e=max(tw/w,th/h)*z; cw,ch=tw/e,th/e; x=min(max(s.get('fx',.5)*w-cw/2,0),w-cw); y=y0+min(max(s.get('fy',.5)*h-ch/2,0),h-ch)
    vf=f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)},scale={tw}:{th}:flags=lanczos,setpts=(PTS-STARTPTS)/{sp},fps={FPS},tpad=stop_mode=clone:stop_duration=1,format=yuv420p"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['i']),'-t',str(d*sp+.3),'-i',s['a'],'-an','-vf',vf,'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','13','-threads','2',f+'.t.mp4'],check=True); os.rename(f+'.t.mp4',f); return f,n
class Ler:
    def __init__(s,f): s.c=cv2.VideoCapture(f); s.i=-1; s.q=None
    def em(s,i):
        if i<s.i: s.c.set(cv2.CAP_PROP_POS_FRAMES,i); s.i=i-1
        while s.i<i:
            o,q=s.c.read(); s.i+=1
            if not o: break
            s.q=q
        return s.q
AB={}
def ler(s,tw=OW,th=OH):
    k=(id(s),tw)
    if k not in AB:
        if len(AB)>14: AB.pop(next(iter(AB)))
        AB[k]=Ler(cache(s,tw,th)[0])
    return AB[k]
# ---------- cor
def curva(pts): x,y=zip(*pts); return np.interp(np.arange(256),x,y)
def lut(b,g,r): return np.stack([np.clip(curva(c),0,255) for c in (b,g,r)],1).astype(np.uint8)[None]
LUTS=dict(
 virada=(lut([(0,18),(60,42),(140,96),(205,150),(255,212)],[(0,6),(60,36),(140,104),(205,170),(255,236)],[(0,2),(60,37),(140,120),(205,190),(255,252)]),.96),
 claro=(lut([(0,16),(60,44),(150,128),(255,216)],[(0,7),(60,40),(150,138),(255,238)],[(0,4),(60,42),(150,150),(255,252)]),.8),
 noite=(lut([(0,20),(70,42),(160,104),(255,176)],[(0,6),(70,28),(160,86),(255,170)],[(0,2),(70,24),(160,84),(255,184)]),.6),
 historia=(lut([(0,10),(60,48),(150,126),(255,214)],[(0,5),(60,50),(150,144),(255,236)],[(0,4),(60,56),(150,164),(255,255)]),.92))
yy,xx=np.mgrid[0:HT,0:W].astype(np.float32); rr=np.sqrt(((xx-W/2)/(W*.66))**2+((yy-HT*.48)/(HT*.80))**2)
VIN=np.clip(1.06-.62*np.clip(rr-.35,0,2)**1.5,0.15,1); VIN3=cv2.merge([VIN]*3)
rng=np.random.default_rng(7); GR=[cv2.GaussianBlur(rng.normal(0,1,(HT,W)).astype(np.float32),(0,0),.8)*9 for _ in range(6)]
def grade(q,look):
    l,s=LUTS[look]; q=cv2.LUT(q,l); g=cv2.cvtColor(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(q,s,g,1-s,0)
def acaba(f,i,gr=1.):
    f=f.astype(np.float32); f*=VIN3; f+=(GR[i%6]*gr)[...,None]; return np.clip(f,0,255)
def bloom(q,k=.28):
    m=cv2.resize(q,(W//6,HT//6),interpolation=cv2.INTER_AREA); m=cv2.subtract(m,(150,150,150)); m=cv2.GaussianBlur(m,(0,0),9); return cv2.addWeighted(q,1,cv2.resize(m,(q.shape[1],q.shape[0])),k*2.2,0)
# ---------- texto e pecas
FO=P+'fontes/'
@lru_cache(None)
def fonte(n,t,w):
    f=ImageFont.truetype(FO+n+'.ttf',t)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def larg(t,f,tr): return sum(f.getlength(c)+tr for c in t)-tr
OURO=[(0,(255,240,205)),(.45,(236,190,120)),(.55,(214,150,78)),(1,(250,222,170))]
def grad(h):
    x=np.linspace(0,1,h); return np.stack([np.interp(x,[a for a,_ in OURO],[c[k] for _,c in OURO]) for k in range(3)],1)
@lru_cache(None)
def texto(t,n,tam,w,cor='branco',tr=0,sombra=1):
    f=fonte(n,tam,w); L=int(larg(t,f,tr))+80; A=int(tam*1.9); m=Image.new('L',(L,A),0); d=ImageDraw.Draw(m); x=40.
    for c in t: d.text((x,tam*.35),c,font=f,fill=255); x+=f.getlength(c)+tr
    m=np.asarray(m).astype(np.float32)/255; rgb=np.ones((A,L,3),np.float32)*np.array([245,250,255],np.float32)
    if cor=='ouro': rgb=np.repeat(np.interp(np.arange(A),np.arange(int(tam*1.0))+int(tam*.45),np.arange(int(tam*1.0))).astype(int)[:,None],L,1); rgb=grad(int(tam*1.0))[rgb][...,::-1].astype(np.float32)
    s=cv2.GaussianBlur(m,(0,0),tam*.14+3)*.62*sombra; s=np.roll(s,3,0); return rgb,m,s
def cola(f,peca,cx,cy,esc=1.,al=1.,mask=None):
    rgb,m,s=peca
    if al<=0: return
    if abs(esc-1)>.002: z=lambda q:cv2.resize(q,None,fx=esc,fy=esc,interpolation=cv2.INTER_LINEAR); rgb,m,s=z(rgb),z(m),z(s)
    h,w=m.shape; x,y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,HT)
    if x1<=x0 or y1<=y0: return
    c=(slice(y0-y,y1-y),slice(x0-x,x1-x)); r=f[y0:y1,x0:x1]; mm=m[c]; ss=s[c]
    if mask is not None: q=mask[y0:y1,x0:x1]; mm=mm*q; ss=ss*q*.4
    r*=np.clip(1-ss*al,0,1)[...,None]; a=(mm*al)[...,None]; r*=1-a; r+=rgb[c]*a
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def suave(x): x=min(max(x,0),1); return x*x*(3-2*x)
def frase(f,t,t0,t1,tx,y=900):
    a=min(ease((t-t0)/.16),max(0,(t1-t)/.10) if t1-t<.10 else 1); pt=[]
    for k,q in enumerate(tx.split('*')):
        if q: pt.append((q,k%2))
    f1,f2=fonte('Montserrat',50,600),fonte('Cinzel',62,700); ls=[larg(q.strip(),f2 if g else f1,1.5 if g else 0) for q,g in pt]; esp=16; tot=sum(ls)+sum(esp for k in range(len(pt)-1) if not pt[k+1][0][0] in ',.”')
    ex=min(1,1500/tot); x=W/2-tot*ex/2
    for k,((q,g),l) in enumerate(zip(pt,ls)):
        pc=texto(q.strip(),'Cinzel' if g else 'Montserrat',62 if g else 50,700 if g else 600,'ouro' if g else 'branco',1.5 if g else 0,1.45 if g else 1.15); at=a*ease((t-t0-.07*k)/.16)
        cola(f,pc,x+l*ex/2,y+(1-ease((t-t0-.07*k)/.22))*14-(2 if g else 0),ex,at); x+=l*ex+(esp*ex if k+1<len(pt) and not pt[k+1][0][0] in ',.”' else 0)
def png(a,tw=None):
    q=np.asarray(Image.open(a).convert('RGBA')).astype(np.float32)
    if tw: q=cv2.resize(q,(tw,int(q.shape[0]*tw/q.shape[1])),interpolation=cv2.INTER_AREA)
    return q[...,2::-1].copy(),q[...,3]/255
import glob
@lru_cache(None)
def el(n):   # borda sempre dissolvida: elemento cortado reto denuncia a montagem
    rgb,m=png(P+f'identidade/Elementos carrosel/{n}.png'); y=np.where(m.max(1)>.02)[0]; x=np.where(m.max(0)>.02)[0]; h,w=m.shape; g=170.
    fy=np.clip(np.minimum(np.arange(h)-y[0],y[-1]-np.arange(h))/g,0,1); fx=np.clip(np.minimum(np.arange(w)-x[0],x[-1]-np.arange(w))/g,0,1); q=lambda v:v*v*(3-2*v); return rgb,m*q(fy)[:,None]*q(fx)[None]
def luz(f,n,cx,cy,esc=1.,al=1.,ang=0,sx=1.):   # elemento de luz da identidade, em soma
    rgb,m=el(n); h,w=m.shape; M=cv2.getRotationMatrix2D((w/2,h/2),ang,esc); M[0]*=sx; M[0,2]+=cx-w/2*sx; M[1,2]+=cy-h/2
    q=cv2.warpAffine(rgb*m[...,None],M,(W,HT),flags=cv2.INTER_LINEAR); f+=q*al*(1-f/255*.7)
@lru_cache(None)
def rel():
    rgb,m=png(glob.glob(P+'kit/l_13tdq8d6*')[0],2160); pt=m.copy(); pt[:,:1030]=0; pt[:,1132:]=0; pt[:1224]=0; pt[2432:]=0; ar=m.copy(); ar[1224:2432,1030:1132]=0; return rgb,ar,pt
@lru_cache(None)
def fundo():
    q=np.zeros((HT,W,3),np.float32); d=np.exp(-(((xx-960)/1000)**2+((yy-430)/560)**2)); 
    for k,c in enumerate((58,24,8)): q[...,k]=6*(k==0)+3+c*d
    return q
RNG=np.random.default_rng(3); PO=RNG.uniform(0,1,(90,5))
def poeira(f,t,al=1.):
    c=np.zeros((HT//2,W//2,3),np.float32)
    for x,y,z,v,fa in PO:
        px=(x+math.sin(t*.4+fa*6)*.03)*W/2; py=((y-t*(.02+.05*v))%1)*HT/2; b=.35+.65*math.sin(t*(1+2*v)+fa*9)**2; cv2.circle(c,(int(px),int(py)),1+int(z*2.6),(90*b,165*b,225*b),-1,cv2.LINE_AA)
    c=cv2.resize(cv2.GaussianBlur(c,(0,0),1.6),(W,HT)); f+=c*al
def relogio(t,ang,esc=1.8,cy=690,brilho=0.):   # esc >= 1,78 para o aro passar dos dois lados; cy = altura da arte no meio da tela
    f=fundo().copy(); rgb,ar,pt=rel(); luz(f,'Untitled design - 2',960,900,1.,.12+.25*brilho,sx=1.9); poeira(f,t,.8); e=esc/2
    M=np.float32([[e,0,960-1080*e],[0,e,540-2*cy*e]]); I=dict(flags=cv2.INTER_AREA if e<1 else cv2.INTER_LINEAR)
    a=cv2.warpAffine(ar,M,(W,HT),flags=cv2.INTER_LINEAR); q=cv2.warpAffine(rgb,M,(W,HT),flags=cv2.INTER_LINEAR); f*=1-a[...,None]; f+=q*a[...,None]*(1+.35*brilho)
    r=np.vstack([cv2.getRotationMatrix2D((1080,2424),-ang,1),[0,0,1]]); MM=(np.vstack([M,[0,0,1]])@r)[:2]; a=cv2.warpAffine(pt,MM,(W,HT)); q=cv2.warpAffine(rgb,MM,(W,HT))
    s=cv2.GaussianBlur(a,(0,0),14); f+=np.dstack([s*20,s*55,s*90]); f*=1-a[...,None]; f+=q*a[...,None]*1.25
    return f
def passo(t,bat,angs,g):   # ponteiro anda na batida, com um tranco pequeno
    k=int(np.searchsorted(bat,t,'right')-1); 
    if k<0: return angs[0]
    a0=angs[max(k,0)]; a1=angs[min(k+1,len(angs)-1)]; u=(t-bat[k])/.16; u=1 if u>1 else 1-math.exp(-6*u)*math.cos(9*u); return a0+(a1-a0)*u
BASE=(1-.34*np.exp(-((yy-905)/75)**2)*np.exp(-((xx-960)/620)**2))[...,None]
LED=np.ones((HT,W),np.float32); LED[::4]*=.62; LED[:,::4]*=.72; LED3=cv2.merge([LED]*3)*1.18
def take(s,t):
    if s.get('tri'): return tripla(s,t)
    d=s['t1']-s['t0']; u=(t-s['t0'])/d; q=ler(s).em(int(round((t-s['t0'])*FPS))); m=s.get('mov'); e=.955;dx=0
    if m=='in': e=.950+.045*u
    elif m=='out': e=.998-.045*u
    elif m=='dir': dx=-14+28*u
    M=np.float32([[e,0,W/2-OW/2*e+dx],[0,e,HT/2-OH/2*e]]); q=cv2.warpAffine(q,M,(W,HT),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if s.get('borra'): q=borrar(q,s['borra'],t-s['t0'])
    return bloom(grade(q,s.get('look','virada')))
def borrar(q,pts,u):   # rosto de crianca: pts=[(seg no take, x 0-1, y 0-1, raio 0-1 da largura)], a mancha acompanha o rosto entre os pontos
    ts=[a[0] for a in pts]; x,y,r=[np.interp(u,ts,[a[k] for a in pts]) for k in (1,2,3)]; m=np.zeros((HT,W),np.float32); cv2.ellipse(m,(int(x*W),int(y*HT)),(int(r*W),int(r*W*1.25)),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),r*W*.18)[...,None]
    z=cv2.resize(cv2.resize(q,(W//40,HT//40),interpolation=cv2.INTER_AREA),(W,HT)); return (q*(1-m)+z*m).astype(np.uint8)
TR={}
def tripla(s,t):   # takes em pe viram tres paineis que entram um a um
    f=np.zeros((HT,W,3),np.uint8); u=t-s['t0']; d=s['t1']-s['t0']; w=636
    for k,(a,i) in enumerate(s['tri']):
        v=u-k*.13
        if v<0: continue
        x=TR.setdefault((id(s),k),dict(a=a,i=i,t0=0,t1=d,fy=.45)); q=ler(x,w,HT).em(int(u*FPS)); q=bloom(grade(q,'virada'),.2); g=1+.8*math.exp(-v*11); dy=int((1-ease(v/.22))*60*(-1)**k); q=cv2.warpAffine(q,np.float32([[1,0,0],[0,1,dy]]),(w,HT),borderMode=cv2.BORDER_REFLECT); f[:,k*(w+6):k*(w+6)+w]=cv2.convertScaleAbs(q,alpha=g)
    return f
def moldura(t,s):   # janela de TV antiga com a fala, sobre a identidade
    f=fundo().copy(); u=t-s['t0']; luz(f,'Untitled design - 1',960,540,1.,.34,sx=1.85); poeira(f,t,.7)
    w,h=1360,766; e=ease(u/.35); q=ler(s,w,h).em(int(round(u*FPS))); q=bloom(grade(q,'claro')).astype(np.float32); z=1+.03*u
    q=cv2.warpAffine(q,np.float32([[z,0,w/2*(1-z)],[0,z,h/2*(1-z)]]),(w,h)); q*=LED3[:h,:w]*.5+.5
    m=np.zeros((h,w),np.float32); cv2.rectangle(m,(60,0),(w-60,h),1,-1); cv2.rectangle(m,(0,60),(w,h-60),1,-1)
    for a,b in ((60,60),(w-60,60),(60,h-60),(w-60,h-60)): cv2.circle(m,(a,b),60,1,-1,cv2.LINE_AA)
    x,y=280,int(128+(1-e)*40); g=cv2.GaussianBlur(cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_CONSTANT),(0,0),16)[...,None]*np.array([30,85,140],np.float32)*.9*e; f[y-40:y+h+40,x-40:x+w+40]+=g
    m=(m*e)[...,None]; r=f[y:y+h,x:x+w]; r*=1-m; r+=q*m; return f
@lru_cache(None)
def logo(): 
    q=np.asarray(Image.open(glob.glob(P+'kit/l_1GIqU5T*')[0]).convert('RGBA')).astype(np.float32); return q[...,2::-1].copy(),q[...,3]/255
@lru_cache(None)
def pagina():   # pagina da Biblia: texto NAA conferido
    w,h=2500,1600; q=np.ones((h,w,3),np.float32)*np.array([196,222,238],np.float32); n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(h,w)).astype(np.float32),(0,0),2.2)*7+cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(h,w)).astype(np.float32),(0,0),60)*160; q+=n[...,None]
    im=Image.fromarray(np.clip(q,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); f=fonte('CormorantGaramond',108,600); c=(22,26,38); X=560
    d.text((w/2,430),'1 SAMUEL 2',font=fonte('Cinzel',72,600),fill=(40,70,120),anchor='mm'); ps=[]
    for k,l in enumerate(['… Mas agora o SENHOR diz:','Longe de mim tal coisa, porque','honrarei aqueles que me honram,','porém desprezarei os que me desprezam.']):
        y=590+k*150; x=X
        if k==0: d.text((x,y+6),'30',font=fonte('CormorantGaramond',56,700),fill=(40,70,120)); x+=56
        d.text((x,y),l,font=f,fill=c); ps.append((x,y,f.getlength(l)))
    return np.asarray(im).astype(np.float32),[(X,ps[2][1],ps[2][2])]
def verso(t,t0,t1):
    q,mk=pagina(); q=q.copy(); u=t-t0; G=p.G
    for k,(x,y,w) in enumerate(mk):
        e=suave((u-1.5*G)/(1.9*G))
        if e>0: x0,x1=int(x-16),int(x-16+(w+32)*e); r=q[int(y+20):int(y+142),x0:x1]; r*=np.array([.34,.78,1.02],np.float32)
    v=u/(t1-t0); e=.84+.07*suave(v); a=-3+2.5*v; M=cv2.getRotationMatrix2D((1250,820),a,e); M[0,2]+=960-1250-70; M[1,2]+=520-820
    f=cv2.warpAffine(np.clip(q,0,255),M,(W,HT),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); d=np.exp(-(((xx-930)/1000)**2+((yy-520)/470)**2)); f*=(.10+.92*d)[...,None]*np.array([.80,.95,1.10],np.float32)
    luz(f,'Design sem nome - 4',1300,300,1.6,.2,sx=1.4); poeira(f,t,.6); return f
def mosaico(t,t0,t1):
    u=t-t0; f=fundo().copy(); g=(t1-t0)/11; w,h=632,352
    for k,(a,i,fy) in enumerate(p.MOS):
        o=[4,0,8,2,6,1,7,3,5][k]; v=u-k*g
        if v<0: continue
        s=MS.setdefault(k,dict(a=a,i=i,t0=0,t1=t1-t0,fy=fy)); q=bloom(grade(ler(s,w,h).em(int(v*FPS)),'virada'),.2).astype(np.float32)*(1+1.1*math.exp(-v*9)); c,l=o%3,o//3; x,y=4+c*(w+8),4+l*(h+8); f[y:y+h,x:x+w]=q
    f*=LED3*.45+.55; return f
MS={}
def card(f,t,s):
    u=t-s['t0']; d=s['t1']-t; a=min(ease((u-.15)/.5),ease(d/.25)); f*=.42; luz(f,'Untitled design - 2',960,880,1.,.16*a,sx=1.9); poeira(f,t,.9)
    cola(f,texto(s['card'][0],'Cinzel',230,600,'ouro',int(30+14*u)),960,480,.95+.02*u,a); cola(f,texto(s['card'][1],'Montserrat',46,500,'branco',10),960,665,1,min(ease((u-.55)/.4),ease(d/.25)))
def giga(f,q,t,s):   # palavra gigante ATRAS da pessoa: so aparece onde a parede e clara
    u=t-s['t0']; tras='072119' in s['a']; g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32); m=np.clip((cv2.GaussianBlur(g,(0,0),1.8)-96)/34,0,1); a,b=s['giga']; f*=.80
    for k,(x,t0) in enumerate(((a,0),(b,s.get('ate',.42)))):
        T=(300 if tras else 190); ft=fonte('Cinzel',T,800); e=min(1.0,1780/larg(x,ft,6)); al=ease((u-t0)/.22); cola(f,texto(x,'Cinzel',T,800,'ouro',6,.8),960,([200,510] if tras else [690,865])[k]+(1-al)*26,e*(1+.012*u),al,m if tras else None)
def contador(f,t,t0,t1):
    v=min(max((t-t0)/(t1-t0),0),1); v=v**2.2; x=-1100+3126*v; n=int(round(x)); n=1 if n==0 else n; tx=f'{abs(n)} a.C.' if n<0 else f'{n}'; f*=.62
    cola(f,texto(tx,'Cinzel',190 if n<0 else 260,700,'ouro',4),960,470,1,ease((t-t0)/.2))
# ---------- quadro
TB=[(6+k)*p.B for k in range(6)]; AN=[-30,-26.6,-21,-16,-11,-6.5,-3]
c3=lambda n:p.D+n*p.G
def quadro(i):
    t=i/FPS+1e-6; s=next((x for x in p.T if x['t0']<=t<x['t1']),None); f=None; gr=1.
    if s:
        if s.get('tv'): f=moldura(t,s)
        else:
            q=take(s,t); f=q.astype(np.float32)
            if 'giga' in s: giga(f,q,t,s)
            if 'card' in s: card(f,t,s)
            if not (s['a'] or '').startswith((p.H,p.E)) and s.get('look','virada')=='virada':   # luz da identidade respira por cima dos takes
                k=int(s['t0']*10)%3; luz(f,['Design sem nome - 4','Untitled design - 10','Design sem nome - 1'][k],960,540,1.35,.15+.04*math.sin(t*2),sx=1.75)
        u=t-s['t0']
        if s.get('clarao'): f+=(255-f)*.85*math.exp(-u*7)*np.array([.75,.92,1.],np.float32)
    elif 6*p.B<=t<12*p.B:
        u=(t-6*p.B)/(6*p.B); f=relogio(t,passo(t,TB,AN,p.B),1.8+.55*suave(u),700-45*suave(u)); se=54+min(5,int((t-6*p.B)/p.B))
        a=ease((t-6*p.B)/.4); cola(f,texto('31 DE DEZEMBRO DE 2026','Montserrat',34,600,'branco',7),960,812,1,a*.9); cola(f,texto(f'23:59:{se}','Cinzel',150,600,'ouro',4),960,920,1,a)
        f*=ease((t-6*p.B)/.25)
    elif c3(21)<=t<c3(24):
        f=mosaico(t,c3(21),c3(24)); e=suave((t-c3(23.1))/(.9*p.G)); luz(f,'Untitled design - 2',960,900-450*e,1.+1.4*e,1.6*e,sx=1.8); f+=(255-f)*e**3*.9*np.array([.7,.9,1.],np.float32)
    elif c3(24)<=t<c3(30):
        f=verso(t,c3(24),c3(30)); u=t-c3(24); f+=(255-f)*.9*math.exp(-u*5)*np.array([.7,.9,1.],np.float32); al=ease((u-2.6*p.G)/.4)
        cola(f,texto('1 Samuel 2:30 (NAA)','Montserrat',38,600,'branco',3),960,965,1,al)
        e=(t-c3(29.0))/p.G
        if e>0: luz(f,'Untitled design - 6',960-2400+2700*e,500,1.5,1.3,sx=1.7); f*=1-.9*suave(e*1.3-.3)
    elif c3(30)<=t<c3(35):
        n=(t-p.D)/p.G; e=[2.1,2.7,3.4][0 if n<32 else 1 if n<33.5 else 2]; an=[-3,-2.2,-1.5][0 if n<32 else 1 if n<33.5 else 2]; f=relogio(t,an-.8*math.exp(-((n%1)*p.G)*14)*math.cos(n*40),e+.1*(n-30),640-20*(n-30)/5,.1*(n-30)/5)
    elif c3(35)<=t<c3(36): f=relogio(t,-1.5+.25*math.sin(t*60),4.0,610,.1)*max(0,1-(t-c3(35))/.55)
    elif t>=c3(36):
        u=t-c3(36); f=relogio(t,-1.5*math.exp(-u*18)*math.cos(u*30),3.3-1.5*suave(u/1.3),615+75*suave(u/1.3),1.*math.exp(-u*.6)); f+=(255-f)*.9*math.exp(-u*4.5)*np.array([.7,.9,1.],np.float32)
        a=suave((u-1.15)/.8)
        if a>0:
            f*=1-.95*a; f+=fundo()*a*.6; luz(f,'Untitled design - 2',960,900,1.,.42*a,sx=1.9); luz(f,'Untitled design - 6',960+1300*(1-ease((u-1.15)/1.6)),760,1.35,.5*a,sx=1.8); poeira(f,t,a)
            rgb,m=logo(); z=LX+.022*(u-1.15); M=np.float32([[z,0,960-LCX*z],[0,z,440-LY*z]]); mm=cv2.warpAffine(m,M,(W,HT))*a; q=cv2.warpAffine(rgb,M,(W,HT)); sh=1+.7*np.exp(-((xx+yy*.35-(-200+2100*(u-1.5)))/150)**2); f*=1-mm[...,None]; f+=q*mm[...,None]*sh[...,None]
            cola(f,texto('“… honrarei aqueles que me honram, …”','CormorantItalic',60,600,'branco',0),960,735,1,ease((u-2.4)/.7)); cola(f,texto('1 SAMUEL 2:30 (NAA)','Montserrat',30,600,'branco',5),960,810,1,ease((u-2.8)/.7)*.9)
        f*=min(1,max(0,(p.FIM-t)/.7))
    else: f=np.zeros((HT,W,3),np.float32); gr=.4
    if 52.55<=t<56.2: contador(f,t,53.0,55.7)
    # tarja de cinema so na historia: abre e fecha como cortina
    b=int(106*min(suave((t-28.6)/.9),suave((56.2-t)/.5))) if 28.6<=t<56.2 else 0
    if t<.5: f*=ease(t/.5)
    if t<28.6 and t>=28.08: f*=0
    f=acaba(f,i,gr*(1.25 if s and (s['a'] or '').startswith((p.H,p.E)) else .9))
    if b: f[:b]=0; f[HT-b:]=0
    for a,b,tx in p.C:
        if a<=t<b: f*=BASE
        if a<=t<b: frase(f,t,a,b,tx,985 if s and s.get('tv') else 900)
    return np.clip(f,0,255).astype(np.uint8)
_,_m=logo(); _y=np.where(_m.max(1)>.3)[0]; LY=(_y[0]+_y[-1])/2; _x=np.where(_m.max(0)>.3)[0]; LCX=(_x[0]+_x[-1])/2; LX=1050/(_x[-1]-_x[0])
def caixas():
    from concurrent.futures import ThreadPoolExecutor as X
    j=[(s,1360,766) if s.get('tv') else (s,OW,OH) for s in p.T if s['a']]+[(dict(a=a,i=i,t0=0,t1=c3(24)-c3(21),fy=fy),632,352) for a,i,fy in p.MOS]+[(dict(a=a,i=i,t0=0,t1=s['t1']-s['t0'],fy=.45),636,HT) for s in p.T if s.get('tri') for a,i in s['tri']]
    with X(3) as e: list(e.map(lambda k:cache(*k),j))
if __name__=='__main__':   # PROJETO=pasta python3 motor.py cache | foto SAIDA.jpg t t t | video
    if sys.argv[1]=='cache': caixas()
    elif sys.argv[1]=='foto':
        ts=list(map(float,sys.argv[3:])); q=[]
        for t in ts: g=cv2.resize(quadro(int(t*FPS)),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(g,f'{t:.1f}',(5,20),0,.6,(0,255,255),2); q.append(g)
        n=5; q+=[q[0]*0]*(-len(q)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(q[k:k+n]) for k in range(0,len(q),n)]))
    elif sys.argv[1]=='video':   # 8 pedacos, 4 de cada vez (~2 min para 90 s em 4 nucleos)
        from concurrent.futures import ThreadPoolExecutor as X
        caixas(); N=int(p.FIM*FPS); Q=8; os.makedirs(P+'partes',exist_ok=True)
        with X(4) as e: list(e.map(lambda k:subprocess.run([sys.executable,__file__,'render',str(N*k//Q),str(N*(k+1)//Q),f'{P}partes/{k}.mp4'],check=True),range(Q)))
        open(P+'partes/l.txt','w').write(''.join(f"file '{k}.mp4'\n" for k in range(Q))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P+'partes/l.txt','-c','copy',P+'mudo.mp4'],check=True); print(P+'mudo.mp4')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; r=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HT}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for i in range(a,b): r.stdin.write(quadro(i).tobytes())
        r.stdin.close(); r.wait()
