# motor: texto, takes, logo, luz atras do texto, encoder. Rode sempre de dentro da pasta do projeto.
import cv2,numpy as np,subprocess,functools,math,sys,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def io(x): x=min(max(x,0),1); return x*x*(3-2*x)
AQUI=os.path.dirname(os.path.abspath(__file__)); FT=os.path.join(AQUI,'..','fontes','')
# letra: (arquivo, peso, espacamento). p/h = formatos 6 e 7; n/x/l = Montserrat; b = Bebas; e = EB Garamond; g = Gloock
F={'n':(FT+'Montserrat.ttf',600,.0),'l':(FT+'Montserrat.ttf',400,-.005),'x':(FT+'Montserrat.ttf',800,-.01),'b':(FT+'BebasNeue-Regular.ttf',None,.005),'e':(FT+'EBG.ttf',600,.0),'g':(FT+'Gloock.ttf',None,-.01),'p':(FT+'RadioCanadaBig.ttf',600,-.01),'m':(FT+'RadioCanadaBig.ttf',500,.16),'h':(FT+'PlayfairDisplay-Italic.ttf',800,-.045)}
@functools.lru_cache(None)
def font(st,sz):
    p,w,_=F[st]; f=ImageFont.truetype(p,sz); 
    if w: f.set_variation_by_axes([w])
    return f
def larg(tx,st,sz):
    f=font(st,sz); tr=F[st][2]*sz
    return sum(f.getlength(c) for c in tx)+tr*(len(tx)-1)
PAD=90
@functools.lru_cache(None)
def sprite(tx,st,sz,cor=(255,255,255)):
    f=font(st,sz); tr=F[st][2]*sz; w=int(larg(tx,st,sz)+2*PAD+sz*.3); h=int(sz*1.5+2*PAD)
    im=Image.new('L',(w,h),0); x=PAD
    for i,c in enumerate(tx):
        lay=Image.new('L',(w,h),0); ImageDraw.Draw(lay).text((x,PAD+sz*1.05),c,font=f,fill=255,anchor='ls')
        im=Image.fromarray(np.maximum(np.asarray(im),np.asarray(lay)))
        kern=f.getlength(tx[i:i+2])-f.getlength(tx[i+1:i+2]) if i+1<len(tx) else f.getlength(c)
        x+=kern+tr
    a=np.asarray(im).astype(np.float32)/255
    sh=np.maximum(np.clip(cv2.GaussianBlur(a,(0,0),7)*.75,0,1),np.clip(cv2.GaussianBlur(a,(0,0),26)*.95,0,.62))
    return a,sh,np.array(cor[::-1],np.float32)/255
@functools.lru_cache(400)
def spr_blur(tx,st,sz,cor,b):
    a,sh,c=sprite(tx,st,sz,cor)
    return (cv2.GaussianBlur(a,(0,0),b),sh,c) if b>0 else (a,sh,c)
def cola(img,a,sh,c,x,y,s,op,brilho=0):
    # (x,y) = canto do sprite na escala 1; escala em torno do centro
    h,w=a.shape; cx,cy=x+w/2,y+h/2
    M=np.float32([[s,0,cx-s*w/2],[0,s,cy-s*h/2]]); x0,y0=int(max(M[0,2]-1,0)),int(max(M[1,2]-1,0)); x1,y1=int(min(M[0,2]+s*w+2,W)),int(min(M[1,2]+s*h+2,H))
    if x1<=x0 or y1<=y0: return
    M[0,2]-=x0; M[1,2]-=y0; sz=(x1-x0,y1-y0)
    A=cv2.warpAffine(a,M,sz,flags=cv2.INTER_LINEAR)[...,None]*op; S=cv2.warpAffine(sh,M,sz,flags=cv2.INTER_LINEAR)[...,None]*op
    r=img[y0:y1,x0:x1]; r*=1-S*.8; r*=1-A; r+=A*c
class Texto:
    """linhas: [[(palavra,estilo,t)],...]; tam por estilo; y = centro do bloco"""
    def __init__(s,t0,t1,y,linhas,tam=None,maxw=880,saida=.18,atras=False,entra=None,cor=None,passo=None):
        s.t0,s.t1,s.saida,s.atras,s.entra=t0,t1,saida,atras,entra; tam={**{'p':66,'h':190,'k':104,'m':40,'s':80},**(tam or {})}; s.it=[]; ys=[];yy=0
        prev=None
        for L in linhas:
            st=L[0][1]; sz=tam[st]
            while True:
                esp=sz*(.24 if st!='h' else .2)+max(F[st][2],0)*sz; tw=sum(larg(w,st,sz) for w,_,_ in L)+esp*(len(L)-1)
                if tw<=maxw or sz<30: break
                sz=int(sz*.96)
            alt=sz*(1.12 if st!='h' else .98)
            if prev is None: yy=sz*.75
            else: yy+= sz*.86+prev*.26 if st=='h' else sz*.80+prev*.36
            ys.append((L,st,sz,esp,tw,yy)); prev=sz
        tot=yy+prev*.15; 
        for L,st,sz,esp,tw,b in ys:
            x=W/2-tw/2
            for w,_,t in L:
                s.it.append((w,st,sz,x-PAD,y-tot/2+b-(PAD+sz*1.05),t,(cor or {}).get(st,(255,255,255)))); x+=larg(w,st,sz)+esp
    def desenha(s,img,t):
        if t<s.t0 or t>=s.t1: return
        o=min(1,(s.t1-t)/s.saida) if s.saida else 1
        for w,st,sz,x,y,tt,cor in s.it:
            d=(.42 if st in'hs' else .26) if s.entra is None else s.entra; e=ease((t-tt)/d)
            if t<tt: continue
            bl=round((1-e)*(16 if st in 'hs' else 9)); bl=max(bl,round((1-o)*10))
            sc=(1+.10*(1-e)+.022*(t-tt)/2.5) if st in'hs' else 1; dy=0 if st in'hs' else (1-e)*22
            a,sh,c=spr_blur(w,st,sz,cor,bl); cola(img,a,sh,c,x,y+dy,sc,min(e*1.3,1)*o)
class Fonte:
    def __init__(s,p): s.p=p; s.c=cv2.VideoCapture(p); s.i=-1; s.n=int(s.c.get(7)); s.f=None
    def get(s,i):
        i=max(0,min(int(i),s.n-1))
        if i<s.i or i>s.i+12: s.c.set(cv2.CAP_PROP_POS_FRAMES,i); s.i=i-1
        while s.i<i:
            ok,f=s.c.read(); s.i+=1
            if ok: s.f=f
        return s.f
class Cena:
    """take preparado (takes/<nome>.mp4) de t0 a t1 no video; ini = segundo no take. Sem zoom por padrao."""
    def __init__(s,arq,t0,t1,ini=0,z=None,ent='corte',dur=.4,vel=1,sai=0):
        s.__dict__.update(t0=t0,t1=t1,ini=ini,z=z,ent=ent,dur=dur,vel=vel,sai=sai); s.src=Fonte(arq)
        if s.src.n<1: sys.exit(f'nao abri o take: {arq}')
        fim=ini+(t1-t0)*vel
        if fim>s.src.n/30+.05: print(f'AVISO take curto (vai congelar): {arq} precisa ate {fim:.2f}s e tem {s.src.n/30:.2f}s')
    def quadro(s,t):
        f=s.src.get(round((s.ini+(t-s.t0)*s.vel)*30))
        if not s.z: return (cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA) if f.shape[0]!=H else f).astype(np.float32)/255
        u=(t-s.t0)/max(s.t1-s.t0,.01); sc=W/f.shape[1]*(s.z[0]+(s.z[1]-s.z[0])*u)
        M=np.float32([[sc,0,W/2-sc*f.shape[1]/2],[0,sc,H/2-sc*f.shape[0]/2]])
        return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
rng=np.random.default_rng(7)
GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)[...,None]*.022 for _ in range(6)]
PT=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1.2,4.2),rng.uniform(-14,14),rng.uniform(-34,-8),rng.uniform(.10,.38),rng.uniform(0,6.28)) for _ in range(46)]
def poeira(img,t,f=1):
    lay=np.zeros((H//2,W//2),np.float32)
    for x,y,r,vx,vy,o,ph in PT:
        X=(x+vx*t+10*math.sin(t*.7+ph))%W; Y=(y+vy*t)%H
        cv2.circle(lay,(int(X/2*8),int(Y/2*8)),int(r/2*8),o*(.6+.4*math.sin(t*1.3+ph)),-1,cv2.LINE_AA,3)
    lay=cv2.resize(cv2.GaussianBlur(lay,(0,0),1.1),(W,H)); img+=lay[...,None]*np.array([.62,.82,1.],np.float32)*f
@functools.lru_cache(1)
def _coracao(): return np.asarray(Image.open('modelos/coracao.png').convert('RGBA')).astype(np.float32)/255
def logo(img,t,t0=.4,y=1488,larg_=100,op=1):
    e=ease((t-t0)/.5)
    if e<=0: return
    _l=_coracao(); s=larg_/_l.shape[1]*(.7+.3*e); A=cv2.resize(_l,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=A.shape[:2]; x0=W//2-w//2;y0=y-h//2
    a=A[...,3:]*e*op; r=img[y0:y0+h,x0:x0+w]; r*=1-a; r+=a*A[...,2::-1]
def sombra(img,y,h=420,f=.42):
    yy=np.arange(H,dtype=np.float32); g=np.exp(-((yy-y)/h)**2)*f; img*=(1-g)[:,None,None]
def monta(nome,dur,cenas,textos,audio,extra=None,fim=None,quadros=None,com_logo=True,faixa=None,pp=.8,logo_t=.4,tom=None):
    """fim=(arquivo,ini,t0): vinheta; faixa=[(t0,t1,y,forca)] escurece atras do texto"""
    vin=Cena(fim[0],fim[2],dur,ini=fim[1]) if fim else None; tf=fim[2] if fim else 1e9
    cenas=sorted(cenas,key=lambda c:c.t0); N=round(dur*FPS)
    tempos=[int(q*FPS) for q in quadros] if quadros else range(N)
    enc=None; os.makedirs('saida',exist_ok=True); os.makedirs('trabalho',exist_ok=True)
    if not quadros:
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',audio,'-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','medium','-crf','19','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-t',str(dur),'-threads','2',f'saida/{nome}.mp4'],stdin=subprocess.PIPE)
    for n in tempos:
        t=n/FPS+1e-4
        if t>=tf: img=vin.quadro(t).copy()
        else:
            at=[c for c in cenas if c.t0<=t<c.t1]; c=at[-1] if at else None
            if c is None: img=np.zeros((H,W,3),np.float32)
            else:
                img=c.quadro(t).copy(); d=t-c.t0
                if d<c.dur:
                    if c.ent=='funde' and len(at)>1: k=io(d/c.dur); img=img*k+at[-2].quadro(t)*(1-k)
                    elif c.ent=='preto': img*=io(d/c.dur)
                    elif c.ent=='clarao': img+=(1-ease(d/c.dur))*np.array([.45,.62,.75],np.float32)
                if c.sai and c.t1-t<c.sai: img*=io((c.t1-t)/c.sai)
            if tom: img=tom(img,t)
            for a,b,y,f in faixa or []:
                if a<=t<b: sombra(img,y,f=f*min(1,(t-a)/.3+.01,(b-t)/.3))
            if pp: poeira(img,t,pp)
            img+=GR[n%6]
            if extra: extra(img,t)
            for x in textos: x.desenha(img,t)
            if com_logo: logo(img,t,logo_t)
        o=(np.clip(img,0,1)*255+.5).astype(np.uint8)
        if enc: enc.stdin.write(o.tobytes())
        else: cv2.imwrite(f'trabalho/q_{nome}_{n/FPS:05.2f}.jpg',o,[1,90])
    if enc: enc.stdin.close(); enc.wait(); print(nome,'ok',flush=True)
