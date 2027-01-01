import cv2,numpy as np,subprocess,os,sys,hashlib,math
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import plano as p
Image.MAX_IMAGE_PIXELS=None; cv2.setNumThreads(1)
W,HT,FPS=1920,1080,30; P=p.P; CA=P+'cache8/'; os.makedirs(CA,exist_ok=True); OW,OH=2034,1144
def rosto(q):   # foto: o brilho da testa e do nariz recebe a cor da propria pele, senao noite() acha que e parede e pinta de azul
    c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_alt2.xml'); g=cv2.cvtColor(cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    f=q.astype(np.float32)/255; yy,xx=np.mgrid[0:q.shape[0],0:q.shape[1]].astype(np.float32); st=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
    for x,y,w,h in c.detectMultiScale(g,1.08,4,minSize=(28,28))*2 if g is not None else []:
        x0,x1,y0,y1=max(x-w//4,0),x+w+w//4,max(y-h//3,0),y+h+h//3; A=f[y0:y1,x0:x1]; X=A.max(2); S=(X-A.min(2))/(X+1e-3); L=A@np.array([.11,.59,.30],np.float32)
        d=np.hypot((xx[y0:y1,x0:x1]-x-w/2)/(w*.60),(yy[y0:y1,x0:x1]-y-h*.52)/(h*.74)); ok=(d<.7)&(S>.32)&(S<.62)&(X>.35)&(A[...,2]>A[...,0]*1.2)
        if ok.sum()<.08*w*h: continue
        cor=np.median(A[ok]/L[ok][:,None],0); k=((1-st(d,.72,1.))*(1-st(S,.36,.52))*st(S,.05,.13)*st(X,.40,.60)*(A[...,2]>=A[...,0]))[...,None]
        k=cv2.GaussianBlur(k,(0,0),max(w/90,1.))[...,None]; A[:]=A*(1-k)+np.minimum(L[...,None]*cor,1)*k
    return (np.clip(f,0,1)*255).astype(np.uint8)
# ---------- takes
def info(a):
    import json
    s=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:stream_side_data=rotation:format=duration','-of','json',a],capture_output=True,text=True).stdout)
    st=s['streams'][0]; w,h=st['width'],st['height']; r=[x.get('rotation',0) for x in st.get('side_data_list',[])]
    if r and abs(r[0])%180==90: w,h=h,w
    return w,h
def cache(s,tw=OW,th=OH):   # recorta, tira a tremida (vidstab suave), endireita (rot, em graus) e deixa 0,5 s de sobra para a fusao
    d=s['t1']-s['t0']; sp=s.get('sp',1); n=int(math.ceil(d*FPS))+15; est=s.get('est',1) and IGREJA(s['a']); rot=s.get('rot',0)
    k=hashlib.md5(repr(('v10',s['a'],s['i'],round(d,3),sp,s.get('z',1),s.get('fx',.5),s.get('fy',.5),tw,th,est,rot)+(('mci',) if sp!=1 else ())).encode()).hexdigest()[:12]; f=CA+k+'.mp4'
    if os.path.exists(f): return f,n
    w,h=info(s['a']); y0=0
    if s['a']==p.HO: y0,h=62,h-124      # tarja preta do trailer
    z=s.get('z',1); e=max(tw/w,th/h)*z; cw,ch=tw/e,th/e; x=min(max(s.get('fx',.5)*w-cw/2,0),w-cw); y=y0+min(max(s.get('fy',.5)*h-ch/2,0),h-ch)
    cr=f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)}"; ent=['-ss',str(s['i']),'-t',str(d*sp+1.0),'-i',s['a'],'-an']; v=[cr]
    if est:
        tf=f+'.trf'; pw=int(tw*1.08)//2*2; cr+=f",scale={pw}:-2:flags=lanczos"; v=[cr]
        subprocess.run(['ffmpeg','-v','error','-y',*ent,'-vf',f"{cr},vidstabdetect=shakiness=5:accuracy=10:stepsize=6:mincontrast=.2:result={tf}",'-f','null','-'],check=True)
        v.append(f"vidstabtransform=input={tf}:smoothing={s.get('sua',18)}:optzoom=1:maxshift={int(pw*.03)}:maxangle=.03:interpol=bicubic:crop=keep")
    if rot: r=math.radians(rot); q=math.cos(abs(r))+math.sin(abs(r))*max(tw/th,th/tw); v.append(f"scale=iw*{q:.5f}:-2:flags=lanczos,rotate={r:.5f}:ow=iw/{q:.5f}:oh=ih/{q:.5f}:bilinear=1")
    v+=[f"scale={tw}:{th}:flags=lanczos",f"setpts=(PTS-STARTPTS)/{sp}",f"fps={FPS}" if sp==1 else f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none","tpad=stop_mode=clone:stop_duration=1","format=yuv420p"]
    subprocess.run(['ffmpeg','-v','error','-y',*ent,'-vf',','.join(v),'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','12','-threads','2',f+'.t.mp4'],check=True); os.rename(f+'.t.mp4',f)
    if est: os.remove(f+'.trf')
    return f,n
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
class Foto:   # foto em alta como take: empurra devagar
    def __init__(s,x):
        q=cv2.imread(x['a']); h,w=q.shape[:2]; e=max(OW/w,OH/h)*x.get('z',1); cw,ch=OW/e,OH/e; a=min(max(x.get('fx',.5)*w-cw/2,0),w-cw); b=min(max(x.get('fy',.5)*h-ch/2,0),h-ch); s.q=cv2.resize(q[int(b):int(b+ch),int(a):int(a+cw)],(OW,OH),interpolation=cv2.INTER_CUBIC); pass
    def em(s,i): return s.q
def ler(s,tw=OW,th=OH):
    if s['a'].endswith('.jpg'):
        if id(s) not in AB: AB[id(s)]=Foto(s)
        return AB[id(s)]
    k=(id(s),tw)
    if k not in AB:
        if len(AB)>30: AB.pop(next(iter(AB)))
        AB[k]=Ler(cache(s,tw,th)[0])
    return AB[k]
# ---------- cor
def curva(pts): x,y=zip(*pts); return np.interp(np.arange(256),x,y)
def lut(b,g,r): return np.stack([np.clip(curva(c),0,255) for c in (b,g,r)],1).astype(np.uint8)[None]
LUTS=dict(
 virada=(lut([(0,17),(50,44),(128,114),(200,176),(255,226)],[(0,5),(50,34),(128,117),(200,188),(255,236)],[(0,1),(50,32),(128,124),(200,200),(255,246)]),1.0),
 foto=(lut([(0,16),(50,40),(128,106),(200,166),(255,216)],[(0,4),(50,30),(128,103),(200,166),(255,218)],[(0,1),(50,28),(128,107),(200,172),(255,226)]),.96),
 azul=(lut([(0,20),(60,62),(150,150),(255,250)],[(0,6),(60,38),(150,118),(255,236)],[(0,2),(60,24),(150,98),(255,226)]),.55),
 ouro=(lut([(0,16),(60,38),(150,96),(255,205)],[(0,5),(60,42),(150,140),(255,240)],[(0,3),(60,56),(150,176),(255,255)]),.95),
 arq=(lut([(0,18),(60,44),(150,128),(255,236)],[(0,5),(60,34),(150,128),(255,246)],[(0,2),(60,30),(150,134),(255,250)]),.42),
 palco=(lut([(0,14),(60,40),(150,92),(255,150)],[(0,5),(60,22),(150,60),(255,122)],[(0,2),(60,14),(150,46),(255,120)]),.8),
 noite2=(lut([(0,18),(60,40),(150,104),(255,190)],[(0,5),(60,26),(150,90),(255,190)],[(0,2),(60,24),(150,94),(255,206)]),.8),
 noite=(lut([(0,20),(70,44),(160,110),(255,190)],[(0,5),(70,27),(160,92),(255,186)],[(0,2),(70,24),(160,96),(255,206)]),.75),
 historia=(lut([(0,10),(60,48),(150,126),(255,214)],[(0,5),(60,50),(150,144),(255,236)],[(0,4),(60,56),(150,164),(255,255)]),.92))
yy,xx=np.mgrid[0:HT,0:W].astype(np.float32); rr=np.sqrt(((xx-W/2)/(W*.66))**2+((yy-HT*.48)/(HT*.80))**2)
VIN=np.clip(1.06-.62*np.clip(rr-.35,0,2)**1.5,0.15,1); VIN3=cv2.merge([VIN]*3)
rng=np.random.default_rng(7); GR=[cv2.GaussianBlur(rng.normal(0,1,(HT,W)).astype(np.float32),(0,0),.8)*9 for _ in range(6)]
def grade(q,look):
    l,s=LUTS[look]; q=cv2.LUT(q,l); g=cv2.cvtColor(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(q,s,g,1-s,0)
def noite(q,k=1.):   # dia vira noite pela curva: so a luz alta e sem cor desce e esfria; sem mascara, sem contorno
    f=q.astype(np.float32)/255; mx=f.max(2); S=(mx-f.min(2))/(mx+1e-3); st=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
    m=(st(mx,.40,.95)*(1-.80*st(S,.22,.46))*k)[...,None]; y=(f@np.array([.11,.59,.30],np.float32))[...,None]
    az=y*np.array([.70,.57,.49],np.float32)
    f=f*(1-m)+az*m
    f=np.where(f<.5,2*f*f*.62+f*.38,f*.38+.62*(1-2*(1-f)**2)); b=1-y; f+=np.array([.030,.008,-.004],np.float32)*b*b   # contraste em S + sombra azul
    y=f.mean(2,keepdims=True); f=y+(f-y)*.98; return np.clip(f*275,0,255).astype(np.uint8)
# cor natural: a imagem do take como ela e, so acertada. Exposicao pelo proprio take (uma vez, para nao piscar), luz alta com ombro, contraste leve, pele intocada
EXPO={}
def gf(y,g=None,r=24,e=.012):   # filtro guiado: separa a luz do ambiente (base) do detalhe, sem halo na borda da pessoa
    B=lambda x:cv2.blur(x,(r,r),borderType=cv2.BORDER_REFLECT); m=B(y); v=B(y*y)-m*m; a=v/(v+e); b=m-a*m; return B(a),B(b)
def natural(q,s,ex=1.):   # v10: a luz do lugar e comprimida (parede e lampada descem, rosto sobe) e o detalhe fica inteiro. Medido UMA vez por take, para nao piscar
    f=q.astype(np.float32)/255; w3=np.array([.11,.59,.30],np.float32); k=(s['a'],s['i'],s['t0']); Y=(f@w3).clip(1e-3,1); h,w=Y.shape
    p_=cv2.resize(np.log2(Y+.02),(480,int(480*h/w)),interpolation=cv2.INTER_AREA); A,B=gf(p_,r=max(8,int(480*.05))); base=cv2.resize(A,(w,h),interpolation=cv2.INTER_LINEAR)*np.log2(Y+.02)+cv2.resize(B,(w,h),interpolation=cv2.INTER_LINEAR)
    if k not in EXPO:
        b2=A*p_+B; lo,mi,hi=[float(np.percentile(b2,z)) for z in (12,50,92)]; noite_=mi<-3.2
        v=cv2.resize(f,(320,180),interpolation=cv2.INTER_AREA).reshape(-1,3); L=v.max(1); c=v[(L>.45)&(L<.97)&((L-v.min(1))<.16)]; wb=np.ones(3,np.float32)
        if len(c)>1500: a=c.mean(0); wb=np.clip((a.mean()/a)**.45,.94,1.06).astype(np.float32)
        EXPO[k]=(lo,hi,noite_,wb)
    lo,hi,nt,wb=EXPO[k]; AL,BX=-.30,-2.75      # alvo: parede clara em ~75% (nunca branco puro); sombra de gente em ~15%
    if nt: g=np.where(base>-.6,-.6+(base+.6)*.55,base)-base
    else:
        c=float(np.clip((AL-BX)/max(hi-lo,.8),.62,1.0)); g=(AL+(base-hi)*c)-base; g=np.clip(g,-.75,.85)
        g+=-.5*np.clip(base-AL,0,None)*0
    G=np.exp2(g*.92+np.log2(ex))[...,None]; o=f*wb*G
    y=(o@w3)[...,None]; y2=np.where(y>.74,.74+.23*(1-np.exp(-(y-.74)/.23)),y); y2=y2+.20*(y2-.42)*4*y2*(1-y2).clip(0,1); o=y2+(o-y)*(y2/np.maximum(y,1e-3)).clip(.5,1.2)*(1.14 if not nt else 1.)
    m=o.max(2,keepdims=True); o=np.where(m>.985,o*(.985/np.maximum(m,1e-3)),o); return np.clip(o*255,0,255).astype(np.uint8)
# desfoque de lente: nitido no assunto e caindo devagar para as bordas. E um degrade de distancia, sem recorte de pessoa. foco=(x,y,raio) em fracao da tela
_D=lambda r:(lambda k:k/k.sum())(cv2.GaussianBlur(cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)).astype(np.float32),(0,0),.8)); FM={}
def lente(q,fo):
    if fo not in FM:
        x,y,r=fo[:3]; X=(xx/W-x)*16/9; Y=(yy/HT-y); Y=np.where(Y>0,Y*.42,Y*.95); d=np.sqrt(X*X+Y*Y)/r; u=np.clip((d-1)/1.35,0,1); FM[fo]=(u*u*(3-2*u)).astype(np.float32)
    m=FM[fo]; l=np.power(cv2.resize(q,(W//2,HT//2),interpolation=cv2.INTER_AREA).astype(np.float32)/255,2.2); a,b=[cv2.resize(np.power(np.maximum(cv2.filter2D(l,-1,_D(r),borderType=cv2.BORDER_REFLECT),0),1/2.2),(W,HT))*255 for r in (3,8)]
    f=q.astype(np.float32); m1=np.clip(m*2.2,0,1)[...,None]; m2=np.clip(m*2-1,0,1)[...,None]; f=f*(1-m1)+a*m1; f=f*(1-m2)+b*m2; return np.clip(f,0,255).astype(np.uint8)
IGREJA=lambda a:a.startswith((p.HR,p.FT))
VLEVE=1-(1-VIN3)*.30
def acaba(f,i,gr=1.,v=None):
    f=f.astype(np.float32); f*=VIN3 if v is None else v; f+=(GR[i%6]*gr*.5)[...,None]; return np.clip(f,0,255)
def bloom(q,k=.28):
    m=cv2.resize(q,(W//6,HT//6),interpolation=cv2.INTER_AREA); m=cv2.subtract(m,(178,178,178)); m=cv2.GaussianBlur(m,(0,0),9); return cv2.addWeighted(q,1,cv2.resize(m,(q.shape[1],q.shape[0])),k*2.2,0)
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
def frase(f,t,t0,t1,tx,y=930):   # legenda limpa: uma fonte, uma cor
    a=min(ease((t-t0)/.14),1); cola(f,texto(tx,'Montserrat',46,600,'branco',0,1.1),W/2,y,1,a)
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
    if s['a'].endswith('.jpg'): k=int(s['t0']*7)%3; e=[.948+.05*u,.998-.05*u,.965][k]; dx=[0,0,-28+56*u][k]
    M=np.float32([[e,0,W/2-OW/2*e+dx],[0,e,HT/2-OH/2*e]]); q=cv2.warpAffine(q,M,(W,HT),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    l=s.get('look','foto' if s['a'].endswith('.jpg') else 'virada')
    if IGREJA(s['a']): q=natural(q,s,s.get('ex',1.)); q=lente(q,s['foco']) if s.get('foco') else q; return bloom(q,.10)
    q=grade(q,l); q=noite(q,s.get('nt',.95)) if l in ('foto','virada','noite','noite2','palco') else q; return bloom(q)
TR={}
def tripla(s,t):   # takes em pe viram tres paineis que sobem um a um; fio de cobre entre eles, como o aro do relogio
    u=t-s['t0']; an=next((x for x in p.T if abs(x['t1']-s['t0'])<.002),None); f=take(an,min(t,an['t1']-.02)).copy() if u<1. and an else np.zeros((HT,W,3),np.uint8); d=s['t1']-s['t0']; w=636
    for k,(a,i,fy) in enumerate(s['tri']):
        v=u-k*.10; e=ease(v/.42)
        if v<0: continue
        x=TR.setdefault((id(s),k),dict(a=a,i=i,t0=0,t1=d,fy=fy)); q=natural(ler(x,w,HT).em(int(u*FPS)),x); z=1.0+.035*u/d
        q=cv2.warpAffine(q,np.float32([[z,0,w/2*(1-z)],[0,z,HT*.45*(1-z)]]),(w,HT),flags=cv2.INTER_LINEAR); q=bloom(q,.10)
        y=int(round(HT*(1-e))); x0=k*(w+6); f[y:,x0:x0+w]=q[:HT-y]   # a janela abre de baixo para cima: a imagem nao anda
        if e<1: f[max(y-3,0):y+3,x0:x0+w]=(120,178,255)
        if k: f[y:,x0-6:x0]=(58,112,190)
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
PASSA=[(22.95,1)]
def quadro(i):
    t=i/FPS+1e-6; s=next((x for x in p.T if x['t0']<=t<x['t1']),None); f=None; gr=1.
    if s:
        if s.get('tv'): f=moldura(t,s)
        else:
            q=take(s,t); f=q.astype(np.float32)
        u=t-s['t0']
        fu=s.get('fus',0)
        if fu and u<fu:   # fusao de cinema, somada na luz (gama 2): o take novo acende por dentro do velho, sem corte e sem clarao
            an=next((x for x in p.T if abs(x['t1']-s['t0'])<.002),None)
            if an: m=suave((u+.5/FPS)/fu); A=take(an,t).astype(np.float32); f=np.sqrt(A*A*(1-m)+f*f*m)
        if s.get('luz'): f*=s['luz']
        if s.get('clarao') and not IGREJA(s['a']): e=s['clarao']*math.exp(-u*13)*(.4 if IGREJA(s['a']) else 1); f=f*(1+1.6*e)+(255-f)*.55*e*np.array([.72,.90,1.],np.float32)
        for tc,sg in PASSA:   # o ponteiro varre a tela e descobre o take seguinte
            v=(t-tc)/.6+.5
            if 0<v<1:
                a=next(x for x in p.T if abs(x['t1']-tc)<.03); b=next(x for x in p.T if abs(x['t0']-tc)<.03); A=take(a,min(t,a['t1']-.02)).astype(np.float32); C=take(b,max(t,b['t0'])).astype(np.float32); an=sg*np.degrees(np.arctan2(xx-960,1620-yy)); m=np.clip((-66+132*suave(v)-an)*2.2,0,1)[...,None]; f=A*(1-m)+C*m
    else: f=np.zeros((HT,W,3),np.float32); gr=.4
    if p.C0<=t<p.C0+6*p.G:
        u=(t-p.C0)/p.G; k=int(u); g=u-k; A=take(p.CONTA[k],t).astype(np.float32); f=A
        if k<5:
            B=take(p.CONTA[k+1],t).astype(np.float32); an=(np.arctan2(xx-960,540-yy)/(2*math.pi))%1; m=np.clip((g-an)*300,0,1)[...,None]; f=A*(1-m)*.80+B*m
        f=f*.62; gr=1.
    # tarja de cinema so na historia: abre e fecha como cortina
    b=int(106*min(1,suave((56.2+p.DL1+p.DS-t)/.5))) if p.TN<=t<56.2+p.DL1+p.DS else 0
    if t<.8: f*=ease(t/.8)
    if p.E1<=t<p.E1+.6: f*=0
    f=acaba(f,i,gr*(1.25 if s and s.get('look')=='historia' else .5 if s and (s.get('tri') or IGREJA(s['a'] or '')) else .9),VLEVE if s and (s.get('tri') or IGREJA(s['a'] or '')) else None)
    if b: f[:b]=0; f[HT-b:]=0
    return np.clip(f,0,255).astype(np.uint8)
_,_m=logo(); _y=np.where(_m.max(1)>.3)[0]; LY=(_y[0]+_y[-1])/2; _x=np.where(_m.max(0)>.3)[0]; LCX=(_x[0]+_x[-1])/2; LX=1050/(_x[-1]-_x[0])
def vagas():   # cada cena da igreja e uma vaga numerada; o banco e a historia nao entram
    return [x for x in p.T+p.CONTA if x['a'] and (x['a'].startswith(p.R('')[:-4].rsplit('/',1)[0]) or x['a'].startswith(p.FT))]
def troca():   # takes.json: {"7":{"a":"/caminho/take.mp4","i":3.2,"fy":0.4}} troca so a imagem da vaga
    import json
    f=P+'takes.json'
    if os.path.exists(f):
        v=vagas()
        for k,n in json.load(open(f)).items(): v[int(k)-1].update({**dict(fx=.5,fy=.45,z=1.),**n})
def caixas():
    from concurrent.futures import ThreadPoolExecutor as X
    j=[(s,1360,766) if s.get('tv') else (s,OW,OH) for s in p.T+p.CONTA if s['a'] and not s['a'].endswith('.jpg')]+[(dict(a=a,i=i,t0=0,t1=c3(24)-c3(21),fy=fy),632,352) for a,i,fy in p.MOS]+[(dict(a=a,i=i,t0=0,t1=s['t1']-s['t0'],fy=fy),636,HT) for s in p.T if s.get('tri') for a,i,fy in s['tri']]
    with X(3) as e: list(e.map(lambda k:cache(*k),j))
troca()
if __name__=='__main__':
    if sys.argv[1]=='cache': caixas()
    elif sys.argv[1]=='vagas':
        for k,x in enumerate(vagas(),1): print(f"{k:2d}  {x['t0']:6.2f}s  {x['t1']-x['t0']:.2f}s  {x.get('look','clara'):7s} {os.path.basename(x['a'])}")
    elif sys.argv[1]=='foto':
        ts=list(map(float,sys.argv[3:])); q=[]
        for t in ts: g=cv2.resize(quadro(int(t*FPS)),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(g,f'{t:.1f}',(5,20),0,.6,(0,255,255),2); q.append(g)
        n=5; q+=[q[0]*0]*(-len(q)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(q[k:k+n]) for k in range(0,len(q),n)]))
    elif sys.argv[1]=='pessoa':   # recorte do pastor de costas: GrabCut por quadro, borda suave
        s=next(x for x in p.T if x.get('look')=='palco'); d=P+'rm/public/take/pessoa/'; os.makedirs(d,exist_ok=True); ant=None
        for i in range(int(math.ceil(s['t0']*FPS-1e-6)),int(s['t1']*FPS)+1):
            x=dict(s); x['look']='virada'; ler(s); AB[(id(x),OW)]=AB[(id(s),OW)]; n=take(x,i/FPS+1e-6); g=cv2.resize(n,(960,540),interpolation=cv2.INTER_AREA); y=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY); m=np.full(y.shape,cv2.GC_PR_BGD,np.uint8); m[y<95]=cv2.GC_PR_FGD; m[y<50]=cv2.GC_FGD; m[:120]=cv2.GC_BGD; m[:,:230]=cv2.GC_BGD
            hsv=cv2.cvtColor(g,cv2.COLOR_BGR2HSV); per=cv2.dilate((y<60).astype(np.uint8),np.ones((45,45))); m[(hsv[...,1]>85)&(per>0)&(y>50)&(m!=cv2.GC_BGD)]=cv2.GC_PR_FGD
            cv2.grabCut(g,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); k=((m==1)|(m==3)).astype(np.uint8); nl,lb,st,_=cv2.connectedComponentsWithStats(k); k=(lb==1+st[1:,4].argmax()).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5)))
            a=cv2.GaussianBlur(cv2.resize(k.astype(np.float32),(W,HT),interpolation=cv2.INTER_CUBIC),(0,0),3); a=np.clip((a-.45)/.4,0,1); ant=a if ant is None else ant*.3+a*.7; q=take(s,i/FPS+1e-6); cv2.imwrite(d+f'{i}.png',np.dstack([q,(ant*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,2])
    elif sys.argv[1]=='seq':
        for n,(a,b,x) in p.SEQ.items():
            d=P+f'rm/public/take/{n}/'; os.makedirs(d,exist_ok=True); x=dict(x,t0=a,t1=b)
            for i in range(int(math.ceil(a*FPS-1e-6)),int(b*FPS)+1): cv2.imwrite(d+f'{i}.jpg',np.clip(acaba(take(x,i/FPS+1e-6),i,.9),0,255).astype(np.uint8),[1,93])
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; r=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HT}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for i in range(a,b): r.stdin.write(quadro(i).tobytes())
        r.stdin.close(); r.wait()
