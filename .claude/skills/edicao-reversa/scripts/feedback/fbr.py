# Feedback Lídia: reconstrução dos trechos dela (espelhada); crianças/cartões/logo = editado sem mudança
import sys,os,json,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.expanduser("~/projetos/feedback"))
import fb
from PIL import Image,ImageDraw,ImageFont
P=fb.P; NED=6779
WIN=[(0,692),(5749,6295)]
CARD=[(487,625),(5933,6060)]
BAND=[(34,93),(229,286),(286,372),(372,431)]
# zoom tables
ZR=json.load(open(f"{P}/zoom_raw.json")); ZT={}
from scipy.ndimage import gaussian_filter1d
for a,(xs,ys) in ZR.items():
    ys=np.array(ys); xs=np.array(xs)
    if int(a) in (455,625): co=[np.polyfit(xs,ys[:,j],1) for j in range(3)]; ZT[int(a)]=("lin",co)
    else: ZT[int(a)]=("tab",xs,np.stack([gaussian_filter1d(ys[:,j],1.5,mode="nearest") for j in range(3)],1))
def A_at(shot,i):
    a,b,off,A=shot
    if a in ZT:
        z=ZT[a]
        if z[0]=="lin": s,tx,ty=[np.polyval(c,i) for c in z[1]]
        else: s,tx,ty=[np.interp(i,z[1],z[2][:,j]) for j in range(3)]
        th=np.arctan2(A[1,0],A[0,0])
        return np.array([[s*np.cos(th),-s*np.sin(th),tx],[s*np.sin(th),s*np.cos(th),ty]])
    return A
SHOTS=[(a,b,off,np.array(A)) for a,b,off,A in fb.SH]
def shot_by_start(a): return [s for s in SHOTS if s[0]==a][0]
# tears: (start, pack, flip, f0, to, te, next_shot_start)
TEARS=[(93,"08",0,15.0,23,31,117,104,125),(431,"08",1,16.0,23,31,455,438,456),(5749,"02",0,20.75,24,34,5766,5756,5770),(6060,"09",1,19.5,23,37,6080,6063,6082)]
PK="/root/projetos/video2/papel_dl/npy/"; _pk={}
def pack(n,f,fl):
    if n not in _pk: _pk[n]=np.load(PK+f"p{n}.npy",mmap_mode="r")
    A=_pk[n]; f=min(max(f,0),len(A)-1); i0=int(f); i1=min(i0+1,len(A)-1); w=f-i0
    x=A[i0].astype(np.float32)*(1-w)+A[i1].astype(np.float32)*w
    return x[:, ::-1] if fl else x
def tear_of(i):
    for t in TEARS:
        s,n,fl,f0,to,te,nx,io,ie=t
        if not (s<=i<=ie+1): continue
        f=min(f0+(i-s)*24/60,to) if i<io else to+(i-io)*(te-to)/(ie-io)
        return t,f
    return None
# ---------- scenes ----------
def scene_of(i):
    for a,b in CARD:
        if a<=i<b: return ("card",a,b)
    t=tear_of(i)
    if t: return ("talk",t[0][6])
    for s in SHOTS:
        if s[0]<=i<s[1]: return ("talk",s[0])
    return ("ed",)
_E={}
def E(i):
    i=max(0,min(NED-1,i))
    if i not in _E:
        if len(_E)>8: _E.pop(next(iter(_E)))
        _E[i]=fb.edf(i).astype(np.float32)
    return _E[i]
YY=np.arange(1920,dtype=np.float32)[:,None,None]
x=np.clip((YY-600)/120,0,1); BALPHA=1-x*x*(3-2*x)
def talk(sa,i):
    sh=shot_by_start(sa); a,b,off,A=sh
    fr=fb.RR.get(min(max(fb.raw_k(i,off),0),2286))
    w=cv2.warpAffine(fr,fb.full_A(A_at(sh,i)),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    img=fb.color(w)[:, ::-1]
    for ba,bb in BAND:
        if ba==sa or (sa==229 and ba==229):
            if ba<=i<bb or ba==sa:
                j=min(max(i,ba+1),bb-2); img=E(j)*BALPHA+img*(1-BALPHA)
    return img
def band_ep(i):
    for ba,bb in BAND:
        if ba<=i<bb: return (ba,bb)
    return None
def talk_band(sa,i,ep):
    img=talk(sa,i) if sa not in (229,286,372) else None
    return img
def scene_frame(sc,i,ep=None):
    if sc[0]=="card": return E(min(max(i,sc[1]),sc[2]-1))
    if sc[0]=="ed": return E(i)
    sh=shot_by_start(sc[1]); 
    sh_i=i
    base=talk_raw(sc[1],i)
    if ep is not None:
        ba,bb=ep; j=min(max(i,ba+1),bb-2); base=E(j)*BALPHA+base*(1-BALPHA)
    return base
def talk_raw(sa,i):
    sh=shot_by_start(sa); a,b,off,A=sh
    # shots 286/372 are the same take as 229 (only the photo changes)
    fr=fb.RR.get(min(max(fb.raw_k(i,off),0),2286))
    w=cv2.warpAffine(fr,fb.full_A(A_at(sh,i)),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return fb.color(w)[:, ::-1]
# state per frame: (scene, band episode)
def state(i):
    sc=scene_of(i)
    ep=band_ep(i) if sc[0]=="talk" else None
    return sc,ep
CUTS=[34,229,286,372,487,625,5933,6139]; MIXN=18
def base(i):
    for c in CUTS:
        a=c-MIXN//2; b=c+MIXN//2
        if a<=i<b:
            L=state(c-1); R=state(c); x=(i-a+0.5)/(b-a); w=x*x*(3-2*x)
            return scene_frame(L[0],i,L[1])*(1-w)+scene_frame(R[0],i,R[1])*w
    sc,ep=state(i); return scene_frame(sc,i,ep)
# ---------- captions ----------
FONT=f"{P}/fonts/Jost.ttf"; CS=dict(size=58,wt=380,track=0.3,base1=1488,lh=58,dx=2,dy=3,blur=6,op=0.9)
EV=[(6,36,"Eu posso"),(36,93,"te mostrar jogos,"),(105,229,"explicar a minha|metodologia."),(229,263,"Mas nada"),
    (263,336,"melhor do que você"),(336,402,"ouvir quem vive"),(402,431,"isso aqui."),(444,487,"Ouvir cada família,"),
    (627,692,"sentido no meu trabalho."),
    (5763,5849,"Se você quer conhecer"),(5849,5879,"um pouco"),(5879,5933,"sobre a nossa rotina"),
    (6075,6139,"clica na bio."),(6141,6191,"Eu vou adorar"),(6191,6257,"apresentar o espaço"),(6257,6295,"pra você.")]
_tc={}
def cap(t):
    if t not in _tc:
        f=ImageFont.truetype(FONT,CS["size"]); f.set_variation_by_axes([CS["wt"]])
        im=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(im); L=t.split("|")
        b0=CS["base1"]-CS["lh"]*(len(L)-1)/2
        for n,l in enumerate(L):
            ws=[f.getlength(c) for c in l]; W=sum(ws)+CS["track"]*(len(l)-1); x=540-W/2; y=b0+n*CS["lh"]
            for c,w in zip(l,ws): d.text((x,y),c,font=f,fill=255,anchor="ls"); x+=w+CS["track"]
        a=np.array(im).astype(np.float32)/255
        s=cv2.warpAffine(a,np.float32([[1,0,CS["dx"]],[0,1,CS["dy"]]]),(1080,1920)); s=np.clip(cv2.GaussianBlur(s,(0,0),CS["blur"])*CS["op"],0,1)
        _tc[t]=(a,s)
    return _tc[t]
def pop(al,sh,r,n=6):
    if r>=n: return al,sh
    p=(r+1)/n; s=1+2.2*(p-1)**3+1.2*(p-1)**2; s=0.86+0.14*s; f=min(1,p*1.7)
    M=cv2.getRotationMatrix2D((540,CS["base1"]-15),0,s); return cv2.warpAffine(al,M,(1080,1920))*f,cv2.warpAffine(sh,M,(1080,1920))*f
def text_ok(i):
    t=tear_of(i)
    if t:
        (s,n,fl,f0,to,te,nx,io,ie),f=t; return f>=to+0.6*(te-to)
    return True
def add_text(i,img):
    if not text_ok(i): return img
    for a,b,t in EV:
        if a<=i<b:
            st=a
            t0=tear_of(a)
            # if caption starts inside a tear, the pop starts when text becomes allowed
            while not text_ok(st) and st<b: st+=1
            al,sh=pop(*cap(t),i-st); img=img*(1-sh[...,None]); img=img*(1-al[...,None])+255*al[...,None]
    return img
def inwin(i): return any(a<=i<b for a,b in WIN)
def render(i):
    if not inwin(i): return E(i).astype(np.uint8)
    img=base(i)
    t=tear_of(i)
    if t:
        (s,n,fl,f0,to,te,nx,io,ie),f=t; fr=pack(n,f,fl); a=np.clip((fr-55)/95.0,0,1)**0.8
        img=img*(1-a[...,None])+fr[...,None]*a[...,None]
    img=add_text(i,img)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if out=="frames":
        os.makedirs(f"{P}/t",exist_ok=True)
        for i in range(a,b,int(os.environ.get("STEP","1"))): cv2.imwrite(f"{P}/t/f_{i}.jpg",render(i))
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    for i in range(a,b):
        p.stdin.write(render(i).tobytes())
        if i%120==0: print(i,flush=True)
    p.stdin.close(); p.wait()
