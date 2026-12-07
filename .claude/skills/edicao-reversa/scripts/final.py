import sys,json,glob
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from planner2 import *
from render2 import overlay_mask
import caption as capm
PLAN={}
import os; DBG=os.environ.get('DBG')
for f in glob.glob(f"{P}/plan*.json"):
    PLAN.update({int(k):v for k,v in json.load(open(f)).items()})
a2=json.load(open(f"{P}/a2.json"))
# ---------------- timeline ----------------
C_ED=9928; C2_ED=10152; P2_END=10440; P4_START=10806; NED=11104
CTA=[("IMG_3924",0.20,3.82),("IMG_3926",18.86,21.75)]
CTA_LEN=sum(b-a for _,a,b in CTA); CTA_N=int(round(CTA_LEN*60))
def timeline():
    T=[("ed",i) for i in range(0,C_ED)]+[("ed",i) for i in range(C2_ED,P2_END)]
    for j in range(CTA_N):
        t=j/60; acc=0
        for f,a,b in CTA:
            if t<acc+(b-a): T.append(("cta",f,a+(t-acc),t)); break
            acc+=b-a
    T+=[("ed",i) for i in range(P4_START,NED)]
    return T
# ---------------- CTA ----------------
A_CTA=np.median(np.array([r["A"] for r in a2["45"] if r["cc"]>0.97 and "A" in r]),0)
CAPS=[(0.0,0.48,"E segue"),(0.48,1.08,"o meu perfil"),(1.08,2.02,"porque eu vou mostrar"),(2.02,3.74,"como essa proposta"),(3.74,4.68,"sai do material"),(4.68,5.42,"e ganham vida"),(5.42,99,"nas minhas aulas")]
CAPP=dict(size=51,wt=420,track=3.2,y_top=1424,dx=2,dy=3,blur=6,op=0.9)
_capcache={}
def cta_frame(R,f,rt,lt):
    k=int(np.floor(rt*24+1e-6)); fr=R.get(f,k)
    B=plate(fr,A_CTA); out=B[:,::-1].astype(np.float32)
    for a,b,txt in CAPS:
        if a<=lt<b:
            if txt not in _capcache:
                al=capm.alpha(txt,**{x:CAPP[x] for x in("size","wt","track","y_top")}); _capcache[txt]=(al,capm.shadow(al,CAPP["dx"],CAPP["dy"],CAPP["blur"],CAPP["op"]))
            al,sh=_capcache[txt]
            out=out*(1-sh[...,None]); out=out*(1-al[...,None])+255*al[...,None]
    return np.clip(out,0,255).astype(np.uint8)
# ---------------- inserts ----------------
W=1080
INS={"lista":dict(rect=(680,328,372,548),fi=(6463,6479),fo=(6522,6535)),
     "bexiga":dict(rect=(110,165,350,572),fi=(6536,6552),fo=(6595,6608))}
BAF_RECT=(105,218,352,478); BAF_FI=(6609,6625); BAF_END=6661
def alpha_sched(i,fi,fo):
    if i<fi[0] or i>fo[1]: return 0.0
    if i<fi[1]: return (i-fi[0])/(fi[1]-fi[0])
    if i>fo[0]: return max(0.0,(fo[1]-i)/(fo[1]-fo[0]))
    return 1.0
BAFO=None
def load_bafo():
    global BAFO
    if BAFO is not None: return BAFO
    x,y,w,h=BAF_RECT
    def fit(img):
        ih,iw=img.shape[:2]; s=max(w/iw,h/ih); r=cv2.resize(img,(int(iw*s+0.5),int(ih*s+0.5)),interpolation=cv2.INTER_AREA)
        oy=(r.shape[0]-h)//2; ox=(r.shape[1]-w)//2; return r[oy:oy+h,ox:ox+w].astype(np.float32)
    f3=cv2.imread(f"{P}/bafo/f3.jpg"); f1=cv2.imread(f"{P}/bafo/f1.jpg"); f2=cv2.imread(f"{P}/bafo/f2.jpg")
    f3c=f3[0:1300]  # crop off bottom captions of the story
    f1c=f1[0:1380]
    f2c=f2[0:740]
    cap=cv2.VideoCapture(f"{P}/bafo/video.mp4"); vid=[]
    cap.set(cv2.CAP_PROP_POS_MSEC,1500)
    while len(vid)<120:
        ok,fr=cap.read()
        if not ok: break
        vid.append(fit(fr))
    BAFO=dict(f3=fit(f3c),f1=fit(f1c),f2=fit(f2c),vid=vid); return BAFO
# schedule in edited frame index: (start,end,src)
BAF_SEQ=[(6609,6661,"f3"),(6700,6752,"vid"),(6752,6796,"f1"),(6796,6838,"f2")]
def bafo_content(i):
    b=load_bafo()
    for k,(s,e,src) in enumerate(BAF_SEQ):
        if s<=i<e:
            img=b["vid"][min(len(b["vid"])-1,(i-s)//2)] if src=="vid" else b[src]
            # crossfade from previous item within 8 frames for contiguous items
            if k>0 and BAF_SEQ[k-1][1]==s and i<s+8:
                p=BAF_SEQ[k-1][2]; pim=b["vid"][-1] if p=="vid" else b[p]; t=(i-s)/8; img=img*t+pim*(1-t)
            # alpha
            if s==6609: a=min(1.0,(i-6609)/16)
            elif s==6700: a=min(1.0,(i-6700)/12)
            else: a=1.0
            if i>=e-12 and (k==len(BAF_SEQ)-1): a=min(a,(e-i)/12)
            return img,a
    return None,0
# ---------------- compose ----------------
def compose_ed(R,i,E):
    Ef=E.astype(np.float32)
    ps=PLAN.get(i,[])
    plates=[(e,si,k,np.array(A)) for e,si,k,A in ps]
    if not plates: return mirror_fallback(i,E)
    Bs=[plate(R.get(segs[si]["f"],k),A) for e,si,k,A in plates]
    target=None
    if len(Bs)==1: Cp=Bs[0]; target=Bs[0]
    else:
        A_,B_=Bs; d=A_-B_; num=((Ef-B_)*d).sum(2); den=(d*d).sum(2); sel=den>400
        a=float(np.median(np.clip(num[sel]/den[sel],-0.5,1.5))) if sel.sum()>2000 else 0.5
        a=min(1,max(0,a)); Cp=a*A_+(1-a)*B_
        target=Cp
        if C2_ED<=i<C2_ED+40:  # force 3921 only
            for (e,si,k,A),Bx in zip(plates,Bs):
                if segs[si]["f"]=="IMG_3921": target=Bx
    m=overlay_mask(Ef,Cp,Ef)
    # inserts: remove source rects from mask, shift-copy
    shifts=[]
    for nm,d in INS.items():
        a=alpha_sched(i,d["fi"],d["fo"])
        if a>0 or (d["fi"][0]<=i<=d["fo"][1]):
            x,y,w,h=d["rect"]; m[y-3:y+h+3,x-3:x+w+3]=0; shifts.append((d["rect"],a))
    if 6600<=i<BAF_END+2:
        x,y,w,h=BAF_RECT; m[y-3:y+h+3,x-3:x+w+3]=0
    # fill holes inside large solid overlays (paper same tone as background)
    mb=(m>0.5).astype(np.uint8); n_,lab_,st_,_=cv2.connectedComponentsWithStats(mb,8)
    big=np.isin(lab_,[j for j in range(1,n_) if st_[j,4]>20000]).astype(np.uint8)
    if big.any():
        cl=cv2.morphologyEx(cv2.copyMakeBorder(big,40,40,40,40,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))[40:-40,40:-40]
        m=np.maximum(m,cv2.GaussianBlur(cl.astype(np.float32),(5,5),0))
    m3=m[...,None]; Bm=target[:,::-1]
    g=cv2.dilate((m>0.02).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
    g=cv2.GaussianBlur(g,(5,5),0)[...,None]
    # physical alpha: overlay = white-ish layer (text/paper) or dark layer (shadow) over the plate
    Le=Ef.mean(2); Lc=Cp.mean(2)
    tb=np.clip((255-Ef)/(255-Cp+1e-3),0,1)   # transparency if brighter (white layer)
    td=np.clip(Ef/(Cp+1e-3),0,1)             # transparency if darker (shadow layer)
    tc=np.where(Ef>=Cp,tb,td)
    tp=np.median(tc,2); spread=tc.max(2)-tc.min(2)
    small=np.abs(Ef-Cp).max(2)<8
    t=np.where(spread>0.25,1-m,tp); t=np.where(small,1.0,t)
    core=cv2.erode((m>0.5).astype(np.uint8),np.ones((9,9),np.uint8))
    core=cv2.GaussianBlur(cv2.dilate(core,np.ones((5,5),np.uint8)).astype(np.float32),(7,7),0)
    t=np.minimum(t,1-core)
    t=np.where(g[...,0]>0.01,t,1.0)[...,None]
    out=Bm+g*(Ef+t*(Bm-Cp)-Bm)
    # ---- recreate white text layers (captions/highlights): exact glyph shape, clean white + redrawn shadow
    mb2=(m>0.5).astype(np.uint8)
    grp=cv2.dilate(mb2,np.ones((15,15),np.uint8))
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(grp,8)
    if n2>1:
        LE=Ef.mean(2); LC=Cp.mean(2); chE=Ef.max(2)-Ef.min(2)
        cnt=np.bincount(lab2.ravel(),weights=mb2.ravel(),minlength=n2)
        chs=np.bincount(lab2.ravel(),weights=(chE*mb2).ravel(),minlength=n2)/np.maximum(cnt,1)
        brt=np.bincount(lab2.ravel(),weights=(LE*mb2).ravel(),minlength=n2)/np.maximum(cnt,1)
        wh=((LE>200)&(chE<45)&(mb2>0)).astype(np.float64)
        wfr=np.bincount(lab2.ravel(),weights=wh.ravel(),minlength=n2)/np.maximum(cnt,1)
        ok=[j for j in range(1,n2) if cnt[j]<60000 and wfr[j]>0.15]
        if DBG: print("comp",[(j,int(cnt[j]),round(float(wfr[j]),2),round(float(chs[j]),1)) for j in range(1,n2)])
        if ok:
            T=np.isin(lab2,ok)
            Tr=cv2.dilate(T.astype(np.uint8),np.ones((21,21),np.uint8)).astype(bool)
            # glyph alpha (luminance only -> no colour fringe)
            shr=np.clip(1-LE/np.maximum(LC,1),0,1)
            raw_a=np.clip((LE-LC)/np.maximum(250-LC,8),0,1)
            gly=(raw_a>0.35)&(chE<40)&Tr
            # shadow: smooth darkening measured outside glyphs, filled under glyphs
            wgt=(Tr&~cv2.dilate(gly.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).astype(np.float32)
            num=cv2.GaussianBlur(shr*wgt,(0,0),3); den=cv2.GaussianBlur(wgt,(0,0),3)
            sh=np.where(den>0.05,num/np.maximum(den,1e-3),0)
            sh=np.where(sh<0.04,0,sh)*cv2.GaussianBlur(Tr.astype(np.float32),(0,0),4)
            sh=np.clip(sh,0,0.85)
            bg=Cp*(1-sh[...,None]); Lb=bg.mean(2)
            a=np.clip((LE-Lb)/np.maximum(250-Lb,8),0,1)
            a=np.clip((a-0.08)/0.84,0,1)*Tr*cv2.dilate((m>0.3).astype(np.uint8),np.ones((3,3),np.uint8))
            a=cv2.GaussianBlur(a.astype(np.float32),(3,3),0.6)
            txt=Bm*(1-sh[...,None]); txt=txt*(1-a[...,None])+250*a[...,None]
            w=cv2.GaussianBlur(Tr.astype(np.float32),(0,0),2)[...,None]
            out=out*(1-w)+txt*w
    # if target!=Cp, the formula should use target for background: out = m*E_overlay... approximate:
    for (x,y,w,h),a in shifts:
        nx=W-x-w
        src=Ef[y:y+h,x:x+w]; bsrc=Cp[y:y+h,x:x+w]; dst=Bm[y:y+h,nx:nx+w]
        out[y:y+h,nx:nx+w]=src+(1-a)*(dst-bsrc)
    return finish(i,out)
def finish(i,out):
    img,a=bafo_content(i)
    if img is not None and a>0:
        x,y,w,h=BAF_RECT; nx=W-x-w
        out[y:y+h,nx:nx+w]=out[y:y+h,nx:nx+w]*(1-a)+img*a
    return np.clip(out,0,255).astype(np.uint8)
_SHORT=None
def short_noplate(i):
    global _SHORT
    if _SHORT is None:
        _SHORT=set(); run=[]
        for j in range(NED+1):
            if j<NED and not PLAN.get(j): run.append(j)
            else:
                if 0<len(run)<=45: _SHORT.update(run)
                run=[]
    return i in _SHORT
def mirror_fallback(i,E):
    if short_noplate(i):
        sm=E[::8,::8]; dark=(sm.max(2)<110).mean()
        if dark<0.02: return finish(i,E.astype(np.float32))  # paper-only frame: keep paper as in original
        return finish(i,E[:,::-1].astype(np.float32))
    return E
if __name__=="__main__":
    T=timeline(); a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]
    b=min(b,len(T))
    if a==-1: print(len(T)); sys.exit()
    R=Reader()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-preset","medium","-crf","15","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    # group consecutive ed frames for sequential decoding
    j=a
    while j<b:
        if T[j][0]=="ed":
            j2=j
            while j2<b and T[j2][0]=="ed" and T[j2][1]==T[j][1]+(j2-j): j2+=1
            for n,E in enumerate(ed_frames(T[j][1],j2-j)):
                i=T[j][1]+n; p.stdin.write(compose_ed(R,i,E).tobytes())
            j=j2
        else:
            _,f,rt,lt=T[j]; o=cta_frame(R,f,rt,lt); o=finish(-1,o.astype(np.float32)); p.stdin.write(o.tobytes()); j+=1
        if (j-a)%300<1: print(j,flush=True)
    p.stdin.close(); p.wait()
