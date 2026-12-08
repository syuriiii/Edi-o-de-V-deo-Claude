# Full reconstruction from raws. The edited video is used ONLY as reference (timing, which raw/frame, zoom).
# Nothing of the old edit is copied into the frame except clean assets (card artwork, b-roll clip content, end logo).
import sys,json,os,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from planner2 import *            # plate(), Reader, segs, P, ed_frames ...
import txtlayer as TX
from PIL import Image,ImageDraw,ImageFont
A=P+"/assets/"; FD=P+"/fonts/"
PLAN={}
for f in ["plan0.json","plan1.json","plan2.json"]:
    PLAN.update({int(k):v for k,v in json.load(open(f"{P}/{f}")).items()})
a2=json.load(open(f"{P}/a2.json"))
W,H=1080,1920
# ---------------- timeline (same as approved cut) ----------------
C_ED=9928; C2_ED=10152; P2_END=10440; P4_START=10806; NED=11104
CTA=[("IMG_3924",0.20,3.82),("IMG_3926",18.86,21.75)]; CTA_N=int(round(sum(b-a for _,a,b in CTA)*60))
def timeline():
    T=[("ed",i) for i in range(0,C_ED)]+[("ed",i) for i in range(C2_ED,P2_END)]
    for j in range(CTA_N):
        t=j/60; acc=0
        for f,a,b in CTA:
            if t<acc+(b-a): T.append(("cta",f,a+(t-acc),t)); break
            acc+=b-a
    T+=[("ed",i) for i in range(P4_START,NED)]
    return T
T=timeline()
A_CTA=np.median(np.array([r["A"] for r in a2["45"] if r["cc"]>0.97 and "A" in r]),0)
CAPS_CTA=[(0.0,0.48,"E segue"),(0.48,1.08,"o meu perfil"),(1.08,2.02,"porque eu vou mostrar"),(2.02,3.74,"como essa proposta"),(3.74,4.68,"sai do material"),(4.68,5.42,"e ganha vida"),(5.42,99,"nas minhas aulas")]
# ---------------- windows ----------------
CARDS={"sond":(1038,1165,"Sondagem","pedagógica",(170,70,25)),"fon":(2006,2182,"Método","fônico",(170,70,25)),
       "peach":(8131,8263,"Do lúdico","para o papel",(110,55,90)),"av":(9114,9222,"Os avanços","de cada aluno",(80,95,20))}
TEARS_ED=[(729,766),(1689,1728),(2869,2912),(4509,4548),(6028,6054),(6661,6698),(6827,6851),(7708,7748),(9037,9074),(9912,9928)]
TEARS=[(s,e if e!=9928 else 9950) for s,e in TEARS_ED]   # timeline indices (last one spans the cut)
END_ED=10799
# ---------------- base scene from raws ----------------
def mix_plates(i,E):
    ps=PLAN.get(i) or []
    if not ps: return None
    Bs=[plate(R.get(segs[si]["f"],k),np.array(Am)) for e,si,k,Am in ps]
    if len(Bs)==1: return Bs[0][:,::-1]
    Ef=E.astype(np.float32); A_,B_=Bs; d=A_-B_; num=((Ef-B_)*d).sum(2); den=(d*d).sum(2); sel=den>400
    a=float(np.median(np.clip(num[sel]/den[sel],-0.5,1.5))) if sel.sum()>2000 else 0.5
    if C2_ED<=i<C2_ED+40:
        for (e,si,k,Am),Bx in zip(ps,Bs):
            if segs[si]["f"]=="IMG_3921": return Bx[:,::-1]
    a=min(1,max(0,a)); return (a*A_+(1-a)*B_)[:,::-1]
def nearest_plate(i,direction=0):
    for d in range(1,120):
        for j in ([i+d] if direction>0 else [i-d] if direction<0 else [i-d,i+d]):
            ps=PLAN.get(j)
            if ps:
                e,si,k,Am=ps[0] if j>i else ps[-1]
                kk=int(round(k+(i-j)*24/60))
                for kt in (kk,k):
                    try: return plate(R.get(segs[si]["f"],kt),np.array(Am))[:,::-1]
                    except Exception: pass
    return None
# ---------------- inserts (b-roll windows) with my own pop animation ----------------
def ease_out_back(p,s=1.6): p=min(max(p,0),1); return 1+(s+1)*(p-1)**3+s*(p-1)**2
def ease_out(p): p=min(max(p,0),1); return 1-(1-p)**3
def ease_in(p): p=min(max(p,0),1); return p**3
LISTA=np.load(A+"lista.npy"); BEX=np.load(A+"bexiga.npy")
def bafo_imgs():
    out={}
    for n,c in [("f1",1380),("f2",740),("f3",1300)]:
        im=cv2.imread(P+f"/bafo/{n}.jpg"); out[n]=im[:c]
    return out
BAF=bafo_imgs(); _vid=None
def bafo_vid(t):
    global _vid
    if _vid is None:
        pr=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",P+"/bafo/video.mp4"],capture_output=True,text=True).stdout.strip().split(",")
        w,h=int(pr[0]),int(pr[1])
        p=subprocess.Popen(["ffmpeg","-v","error","-ss","1.5","-i",P+"/bafo/video.mp4","-t","2","-vf","fps=60","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
        fr=[]
        while True:
            b=p.stdout.read(w*h*3)
            if len(b)<w*h*3: break
            fr.append(np.frombuffer(b,np.uint8).reshape(h,w,3))
        _vid=fr
    return _vid[min(int(t),len(_vid)-1)]
def fit_cover(img,w,h):
    ih,iw=img.shape[:2]; s=max(w/iw,h/ih); r=cv2.resize(img,(int(iw*s+0.5),int(ih*s+0.5)),interpolation=cv2.INTER_AREA)
    y=(r.shape[0]-h)//2; x=(r.shape[1]-w)//2; return r[y:y+h,x:x+w]
# windows: (start,end,rect(x,y,w,h) ORIGINAL side -> drawn mirrored, getter)
def ins_list():
    L=[]
    L.append((6463,6535,(680,328,372,548),lambda i: LISTA[min(max(i-6480,0),len(LISTA)-1)]))
    L.append((6536,6608,(110,165,350,572),lambda i: BEX[min(max(i-6553,0),len(BEX)-1)]))
    L.append((6609,6661,(105,218,352,478),lambda i: BAF["f3"]))
    L.append((6700,6838,(105,218,352,478),"bafseq"))
    return L
INS=ins_list()
def bafseq(i):
    seq=[(6700,6752,"vid"),(6752,6796,"f1"),(6796,6838,"f2")]
    def get(n,i): return bafo_vid(i-6700) if n=="vid" else BAF[n]
    for k,(s,e,n) in enumerate(seq):
        if s<=i<e:
            img=fit_cover(get(n,i),352,478)
            if k>0 and i<s+8:
                pn=seq[k-1][2]; prev=fit_cover(get(pn,i),352,478); a=(i-s)/8; img=(img*a+prev*(1-a)).astype(np.uint8)
            return img
    return None
def draw_inserts(i,out):
    for s,e,(x,y,w,h),g in INS:
        if not (s<=i<e): continue
        img=bafseq(i) if g=="bafseq" else fit_cover(g(i),w,h)
        if img is None: continue
        pin=(i-s)/12; pout=(e-i)/10
        sc=ease_out_back(pin)*1.0 if pin<1 else 1.0
        al=min(1,pin*1.8)*min(1,pout)
        if pout<1: sc=0.9+0.1*pout
        if al<=0: continue
        nx=W-x-w; cx,cy=nx+w/2,y+h/2
        bw=10; card=np.full((h+2*bw,w+2*bw,3),255,np.uint8); card[bw:-bw,bw:-bw]=img
        # rounded corners
        msk=np.zeros(card.shape[:2],np.uint8); r=18
        cv2.rectangle(msk,(r,0),(card.shape[1]-r,card.shape[0]),255,-1); cv2.rectangle(msk,(0,r),(card.shape[1],card.shape[0]-r),255,-1)
        for px,py in [(r,r),(card.shape[1]-r-1,r),(r,card.shape[0]-r-1),(card.shape[1]-r-1,card.shape[0]-r-1)]: cv2.circle(msk,(px,py),r,255,-1)
        M=cv2.getRotationMatrix2D((card.shape[1]/2,card.shape[0]/2),0,sc); M[0,2]+=cx-card.shape[1]/2; M[1,2]+=cy-card.shape[0]/2
        cw=cv2.warpAffine(card,M,(W,H),flags=cv2.INTER_LINEAR); mw=cv2.warpAffine(msk,M,(W,H)).astype(np.float32)/255
        sh=cv2.GaussianBlur(cv2.warpAffine(mw,np.float32([[1,0,6],[0,1,10]]),(W,H)),(0,0),14)*0.45*al
        out*= (1-sh[...,None])
        a3=(mw*al)[...,None]; out[:]=out*(1-a3)+cw*a3
    return out
# ---------------- cards (clean artwork + my own animation and typed text) ----------------
_cards={}
def card_assets(n):
    if n not in _cards:
        if n=="peach": _cards[n]={"bg":cv2.imread(A+"card_peach_bg.png").astype(np.float32)}
        else:
            z=np.load(A+f"card_{n}.npz"); _cards[n]={k:z[k] for k in z.files}
    return _cards[n]
def text_img(txt,font,size,color,cx,top,wt=None):
    f=ImageFont.truetype(FD+font,size)
    if wt: f.set_variation_by_axes([wt])
    im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im); w=f.getlength(txt); bb=f.getbbox(txt)
    d.text((cx-w/2,top-bb[1]),txt,font=f,fill=255)
    return np.array(im).astype(np.float32)/255
def typed(txt,n): return txt[:max(0,min(len(txt),n))]
def card_frame(n,i,prev):
    s,e,t1,t2,col=CARDS[n]; c=card_assets(n); r=i-s
    if n=="peach":
        base=c["bg"].copy()
    else:
        bg=c["bg"].astype(np.float32); fg=c["fg"].astype(np.float32)
        base=bg.copy()
        # underline: wipe left->right frames 3..11
        u=c["und"]; xs=np.where(u.max(0)>0.1)[0]
        if len(xs):
            p=ease_out((r-3)/8); xc=xs[0]+(xs[-1]-xs[0])*p
            um=u*(np.arange(W)[None,:]<=xc); base=base*(1-um[...,None])+fg*um[...,None]
        # illustration pop frames 6..20
        p=(r-6)/14
        if p>0:
            il=c["ill"]; ys,xs=np.where(il>0.1); cx,cy=xs.mean(),ys.mean()
            sc=ease_out_back(p,1.4); al=min(1,p*2.5)
            M=cv2.getRotationMatrix2D((cx,cy),(1-ease_out(p))*-8,max(sc,0.01))
            fw=cv2.warpAffine(fg,M,(W,H)); aw=cv2.warpAffine(il,M,(W,H))*al
            base=base*(1-aw[...,None])+fw*aw[...,None]
    # entrance of whole card: scale 1.06->1 + crossfade from previous scene (8 frames)
    pe=ease_out(r/8)
    if pe<1:
        M=cv2.getRotationMatrix2D((W/2,H/2),0,1.06-0.06*pe); base=cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        if prev is not None: base=base*pe+prev*(1-pe)
    # typed text (Futura-like top, Montserrat Black bottom)
    n1=int((r-22)/2.6)+1 if r>=22 else 0
    n2=int((r-22-len(t1)*2.6-4)/2.6)+1 if r>=22+len(t1)*2.6+4 else 0
    top=1172 if n!="av" else 1180; bot=1290 if n!="peach" else 1318
    if n1>0:
        a=text_img(typed(t1,n1),"Jost.ttf",78,None,540-(TX_W(t1,"Jost.ttf",78,400)-TX_W(typed(t1,n1),"Jost.ttf",78,400))/2,top,400)
        base=base*(1-a[...,None])+np.array((50,45,45),np.float32)*a[...,None]
    if n2>0:
        fs=112 if n!="av" else 100
        full=TX_W(t2,"Montserrat900.ttf",fs); part=typed(t2,n2)
        a=text_img(part,"Montserrat900.ttf",fs,None,540-(full-TX_W(part,"Montserrat900.ttf",fs))/2,bot)
        base=base*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
    return base
def TX_W(txt,font,size,wt=None):
    f=ImageFont.truetype(FD+font,size)
    if wt: f.set_variation_by_axes([wt])
    return f.getlength(txt)
# ---------------- paper tear transition (procedural) ----------------
def fbm1(n,seed,oct=5):
    rng=np.random.RandomState(seed); out=np.zeros(n)
    for o in range(oct):
        k=2**o*4; pts=rng.randn(k+2); xs=np.linspace(0,k,n); out+=np.interp(xs,np.arange(k+2),pts)/(1.7**o)
    return out
def fbm2(h,w,seed,oct=6,base=8):
    rng=np.random.RandomState(seed); out=np.zeros((h,w),np.float32)
    for o in range(oct):
        g=base*2**o; small=rng.randn(g*h//w+2,g+2).astype(np.float32)
        out+=cv2.resize(small,(w,h),interpolation=cv2.INTER_CUBIC)/(1.8**o)
    return out
def paper_tex(seed):
    rng=np.random.RandomState(seed)
    grain=rng.randn(H,W).astype(np.float32); grain=cv2.GaussianBlur(grain,(0,0),0.8)*2.2
    low=fbm2(H,W,seed,oct=3,base=4)*1.2
    fib=cv2.GaussianBlur(rng.randn(H,W).astype(np.float32),(0,0),3.0)*1.5
    Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    light=4*(1-(X/W*0.4+Y/H*0.6))
    tex=np.full((H,W,3),(243,244,245),np.float32)+(grain+low+fib+light)[...,None]
    for _ in range(2):   # gentle folds
        x0,y0=rng.uniform(200,880),rng.uniform(500,1400); ang=rng.uniform(0,np.pi)
        d=(X-x0)*np.sin(ang)-(Y-y0)*np.cos(ang)
        tex+=(-5*np.exp(-(d/4)**2)+2.5*np.exp(-((d-5)/7)**2))[...,None]
    return np.clip(tex,0,255)
_tex={}
def tear_frame(k,A_img,B_img,t,L,seed):
    """t: frame index inside window [0,L). A visible before, paper covers, then rips open revealing B."""
    if seed not in _tex: _tex[seed]=(paper_tex(seed),fbm1(W,seed+3),fbm1(W,seed+5),fbm2(H,W,seed+9,oct=4,base=30))
    tex,ln,ln2,edgeN=_tex[seed]
    slide=6; ripL=20; rip0=L-ripL
    out=None
    X=np.arange(W)
    if t<slide:   # paper slides up from the bottom over A
        p=ease_out((t+1)/slide); top=H*(1-p)
        y_edge=top+18*ln2
        Y=np.arange(H)[:,None]; m=(Y>=y_edge[None,:]).astype(np.float32)
        m=cv2.GaussianBlur(m,(0,0),1.2)
        sh=np.clip(1-(y_edge[None,:]-Y)/40,0,1)*(Y<y_edge[None,:])*0.35
        out=A_img*(1-sh[...,None]); out=out*(1-m[...,None])+tex*m[...,None]
        return out
    if t<rip0:
        z=1+0.03*(t-slide)/max(1,rip0-slide); M=cv2.getRotationMatrix2D((W/2,H/2),0,z)
        return cv2.warpAffine(tex,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    p=(t-rip0)/ripL; e=ease_in(min(p*1.25,1))*0.85+0.15*p
    yline=960+60*ln-20+np.linspace(-30,30,W)
    dy=e*1150
    Y=np.arange(H)[:,None].astype(np.float32)
    # top piece moves up (and rotates slightly), bottom moves down
    ang=3.0*e
    Mt=cv2.getRotationMatrix2D((W/2,0),-ang,1); Mt[1,2]-=dy
    Mb=cv2.getRotationMatrix2D((W/2,H),ang,1); Mb[1,2]+=dy
    jag=yline[None,:]+6*edgeN[:1,:]
    topm=(Y<yline[None,:]).astype(np.float32); botm=1-topm
    # torn-edge fibre band (lighter, fibrous) along the cut on each piece
    dist=np.abs(Y-yline[None,:])
    band=np.clip(1-dist/(10+8*np.abs(edgeN)),0,1)
    piece=tex*(1-0.0*band[...,None])+ (np.array((252,252,252),np.float32)-tex)*band[...,None]*0.8
    pt=cv2.warpAffine(piece,Mt,(W,H),borderMode=cv2.BORDER_REPLICATE); mt=cv2.warpAffine(topm,Mt,(W,H))
    pb=cv2.warpAffine(piece,Mb,(W,H),borderMode=cv2.BORDER_REPLICATE); mb=cv2.warpAffine(botm,Mb,(W,H))
    mt=cv2.GaussianBlur(mt,(0,0),0.8); mb=cv2.GaussianBlur(mb,(0,0),0.8)
    cover=np.clip(mt+mb,0,1)
    sh=cv2.GaussianBlur(cover,(0,0),18)*0.45
    out=B_img*(1-sh[...,None])
    out=out*(1-mt[...,None])+pt*mt[...,None]; out=out*(1-mb[...,None])+pb*mb[...,None]
    return out
# ---------------- paper pack ----------------
PK=P+"/papel_dl/npy/"
PACK_INFO={"01":(23,29),"02":(24,34),"03":(31,37),"04":(26,31),"05":(24,29),"06":(24,32),"07":(21,28),"08":(23,31),"09":(23,37),"10":(26,29),"14":(23,31)}
PACK=[(n,)+PACK_INFO[n] for n in ["01","08","03","02","05","04","06","07","09","14"]]
_pk={}
def pack_frame(n,f):
    if n not in _pk: _pk[n]=np.load(PK+f"p{n}.npy",mmap_mode="r")
    A_=_pk[n]; f=min(max(f,0),len(A_)-1); i0=int(f); i1=min(i0+1,len(A_)-1); w=f-i0
    return A_[i0].astype(np.float32)*(1-w)+A_[i1].astype(np.float32)*w
# ---------------- smooth "mix" between scenes (replaces hard cuts and the old short/jittery dissolves) ----------------
MIX_D=18
def _desc(t):
    x=T[t]
    if x[0]=="cta": return ("cta",x[1],x[2]*24.0,None)
    ps=PLAN.get(x[1])
    if not ps: return None
    if len(ps)==2: return "D"
    e,si,k,Am=ps[0]; return ("ed",segs[si]["f"],float(k),Am)
def _special(t):
    for s0,e0 in json.load(open(P+"/tear_windows.json")):
        if s0-MIX_D<=t<e0+MIX_D: return True
    x=T[t]
    if x[0]=="ed":
        for n,(a,b,*_) in CARDS.items():
            if a-MIX_D<=x[1]<b+MIX_D: return True
        if x[1]>=END_ED-2: return True
    return False
def _build_mix():
    D=[_desc(t) for t in range(len(T))]; regs=[]
    t=1
    while t<len(T):
        if D[t]=="D":
            r=t
            while t<len(T) and D[t]=="D": t+=1
            regs.append([r,t-r]); continue
        if D[t] and D[t-1] and D[t-1]!="D" and (D[t][1]!=D[t-1][1] or abs(D[t][2]-D[t-1][2])>3): regs.append([t,0])
        t+=1
    # merge regions closer than one mix length
    mg=[]
    for r,n in regs:
        if mg and r-(mg[-1][0]+mg[-1][1])<MIX_D: mg[-1][1]=r+n-mg[-1][0]
        else: mg.append([r,n])
    M={}
    for r,n in mg:
        L=D[r-1] if r-1>=0 else None; Rr=D[r+n] if r+n<len(T) else None
        if not(L and Rr and L!="D" and Rr!="D") or _special(r): continue
        c=r+n/2.0; half=max(MIX_D,n+6)/2.0
        for tt in range(int(round(c-half)),int(round(c+half))):
            p=(tt-(c-half)+0.5)/(2*half); w=p*p*(3-2*p)
            M[tt]=(L,r-1,Rr,r+n,min(1,max(0,w)))
    return M
def _plate_at(d,tref,t):
    kind,f,k0,Am=d
    kf=k0+(t-tref)*0.4
    if kind=="cta":
        fr=None
        for kk in range(int(np.floor(kf)),int(np.floor(k0))-1 if t>tref else int(np.floor(k0))+1,-1 if t>tref else 1):
            fr=R.get(f,kk)
            if fr is not None: break
        if fr is None: fr=R.get(f,int(np.floor(k0)))
        return plate(fr,A_CTA)[:,::-1]
    step=-1 if t>tref else 1
    kk=int(round(kf))
    while True:
        fr=R.get(f,kk)
        if fr is not None or kk==int(k0): break
        kk+=step
    if fr is None: fr=R.get(f,int(k0))
    return plate(fr,np.array(Am))[:,::-1]
MIX=_build_mix()
# ---------------- frame assembly ----------------
def scene_ed(i,E):
    for n,(s,e,*_) in CARDS.items():
        if s<=i<e: return ("card",n)
    if i>=END_ED: return E.astype(np.float32)          # end logo card (brand asset) as is
    B=mix_plates(i,E)
    if B is None: B=nearest_plate(i)
    if B is None: B=E[:,::-1].astype(np.float32)
    out=B.astype(np.float32).copy()
    draw_inserts(i,out)
    return out
_prev={}
def render_t(t,E_of):
    src=T[t]
    # tear windows with the client's paper-rip pack (black = next scene shows through)
    for wi,(s0,e0) in enumerate(TEARS):
        pk,t_open,t_end=PACK[wi]
        r0=e0-12
        we=r0+int(np.ceil((t_end-t_open+3)*2.5))
        if s0<=t<we:
            f=t_open+(t-r0)*24/60
            fr=pack_frame(pk,f)
            a=np.clip((fr-55)/95.0,0,1)**0.8
            if a.min()>0.999:
                return np.repeat(fr[...,None],3,2).astype(np.float32),None
            srcx=T[t]
            if srcx[0]!="ed": B=cta_base(srcx)
            else:
                ii=srcx[1]; E=E_of(ii)
                B=mix_plates(ii,E) if PLAN.get(ii) else nearest_plate(ii,+1)
                if B is None: B=E[:,::-1]
                B=B.astype(np.float32).copy(); draw_inserts(ii,B)
            out=B*(1-a[...,None])+fr[...,None].astype(np.float32)*a[...,None]
            showtxt=f>=t_open+0.6*(t_end-t_open)
            return out,(srcx[1] if (srcx[0]=="ed" and showtxt) else None)
    if t in MIX:
        L,tl,Rr,tr,w=MIX[t]
        out=(_plate_at(L,tl,t)*(1-w)+_plate_at(Rr,tr,t)*w).astype(np.float32)
        if src[0]=="ed": draw_inserts(src[1],out); return out,src[1]
        return out,None
    if src[0]=="cta": return cta_base(src),None
    i=src[1]; E=E_of(i); x=scene_ed(i,E)
    if isinstance(x,tuple):
        n=x[1]; s=CARDS[n][0]
        prev=_prev.get(n)
        if i<s+8 and prev is None:
            pE=E_of(s-1); px=scene_ed(s-1,pE); prev=px if not isinstance(px,tuple) else None; _prev[n]=prev
        x=card_frame(n,i,prev if i<s+8 else None)
    return x,i
def sc_prev(t,sc):
    # A side for slide-in: last frame with a plate before t
    for tt in range(t,max(0,t-60),-1):
        s=T[tt]
        if s[0]!="ed" or PLAN.get(s[1]): return sc(tt)
    return sc(t)
def cta_base(src):
    _,f,rt,lt=src; k=int(np.floor(rt*24+1e-6)); fr=R.get(f,k)
    return plate(fr,A_CTA)[:,::-1].astype(np.float32)
def cta_caption(lt):
    for a,b,txt in CAPS_CTA:
        if a<=lt<b: return txt,int(round((lt-a)*60))
    return None
# ---------------- text on top (always new) ----------------
def add_text(t,img,ed_i):
    src=T[t]
    if src[0]=="cta":
        c=cta_caption(src[3])
        if c: img=TX.draw_caption(img,c[0],c[1])
        return img
    if ed_i is None: return img
    L=TX.layers_anim(ed_i)
    if L is not None: img=TX.draw(img,L[0],L[1])
    return img
_E={}
def main(a,b,out):
    global R
    R=Reader()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-preset","medium","-crf","15","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    # edited frames needed: decode lazily with a small cache around current position
    cache={}; state={"gen":None,"pos":None}
    def E_of(i):
        if i in cache: return cache[i]
        if state["pos"] is None or i<state["pos"] or i>state["pos"]+120:
            state["gen"]=ed_frames(max(0,i),NED-max(0,i)); state["pos"]=max(0,i)
        while state["pos"]<=i:
            fr=next(state["gen"]); cache[state["pos"]]=fr; state["pos"]+=1
            if len(cache)>90:
                for kk in sorted(cache)[:30]: del cache[kk]
        return cache[i]
    for t in range(a,b):
        img,ed_i=render_t(t,E_of)
        img=add_text(t,img,ed_i)
        p.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes())
        if (t-a)%300==0: print(t,flush=True)
    p.stdin.close(); p.wait()
if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if a==-1: print(len(T)); sys.exit()
    main(a,min(b,len(T)),out)
