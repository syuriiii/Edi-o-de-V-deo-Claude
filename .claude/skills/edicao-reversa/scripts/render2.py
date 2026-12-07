import sys,json
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *; from color import *
C=np.load(f"{P}/colorC.npy")
def seg_transforms(a2):
    T={}
    for si,rec in a2.items():
        g=[r for r in rec if r["cc"]>0.975 and "A" in r]
        if len(g)<2: g=[r for r in rec if r["cc"]>0.95 and "A" in r]
        if not g: continue
        I=np.array([r["i"] for r in g]); A=np.array([r["A"] for r in g]); S=np.array([r["sim"] for r in g])
        const= S[:,0].std()<0.002 and S[:,1].std()<1.5 and S[:,2].std()<1.5
        if const: T[int(si)]=("c",np.median(A,0))
        else:
            # median filter 5
            Am=np.array([np.median(A[max(0,j-2):j+3],0) for j in range(len(A))])
            T[int(si)]=("v",I,Am)
    return T
def getA(T,si,i):
    t=T.get(si)
    if t is None: return None
    if t[0]=="c": return t[1]
    I,Am=t[1],t[2]
    return np.array([[np.interp(i,I,Am[:,r,c]) for c in range(3)] for r in range(2)])
def plate(fr,A):
    w=cv2.warpAffine(fr,A,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return apply(w,C)
def lowerr(P_,E):
    a=cv2.resize(P_,(270,480),interpolation=cv2.INTER_AREA); b=cv2.resize(E,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)
    return float(np.median(np.abs(a-b).max(2)))
K3=np.ones((3,3),np.uint8)
def overlay_mask(Ef,B,E_for_chroma=None):
    hi=cv2.dilate(B,K3); lo=cv2.erode(B,K3)
    D=np.maximum(np.maximum(Ef-hi,lo-Ef),0).max(2)
    D=cv2.GaussianBlur(D,(3,3),0)
    core=(D>22).astype(np.uint8)
    core=cv2.morphologyEx(core,cv2.MORPH_OPEN,K3)
    grp=cv2.dilate(core,np.ones((11,11),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(grp,8)
    area=np.bincount(lab.ravel(),weights=core.ravel().astype(np.float64),minlength=n)
    keep=np.zeros(n,bool); keep[1:]=area[1:]>=500
    if E_for_chroma is not None:
        ch=(E_for_chroma.max(2)-E_for_chroma.min(2))
        csum=np.bincount(lab.ravel(),weights=(ch*(core>0)).ravel(),minlength=n)
        mch=csum/np.maximum(area,1)
        keep&=~((mch>55)&(area<8000))
    core=(keep[lab]&(core>0)).astype(np.uint8)
    reg=cv2.dilate(core,np.ones((9,9),np.uint8))>0
    Dfull=np.abs(Ef-B).max(2)
    m=np.clip((Dfull-8)/(26-8),0,1)*reg
    m=np.maximum(m,core)
    return cv2.GaussianBlur(m.astype(np.float32),(3,3),0)
def compose(E,plates):
    Ef=E.astype(np.float32)
    if not plates: return E,None,"none"
    if len(plates)==1: B=plates[0]; kind="one"
    else:
        A_,B_=plates[0],plates[1]; d=A_-B_; num=((Ef-B_)*d).sum(2); den=(d*d).sum(2); sel=den>400
        a=float(np.median(np.clip(num[sel]/den[sel],-0.5,1.5))) if sel.sum()>2000 else 0.5
        if a>0.95: B=A_; kind="one"
        elif a<0.05: B=B_; kind="one"
        else: B=a*A_+(1-a)*B_; kind=f"mix{a:.2f}"
    m=overlay_mask(Ef,B)
    cover=m.mean()
    if cover>0.6: return E,m,"gfx"
    m3=m[...,None]
    out=Ef+(1-m3)*(B[:,::-1]-B)
    return np.clip(out,0,255).astype(np.uint8),m,kind
class Planner:
    def __init__(s,a2): s.T=seg_transforms(a2); s.R=Reader()
    def plates(s,i,E):
        t=i/60; res=[]
        for si,sg in enumerate(segs):
            if si not in s.T or not (sg["t0"]-0.55<=t<=sg["t1"]+0.55): continue
            A=getA(s.T,si,i); x=(t+sg["d"])*24
            best=None
            for k in sorted({int(np.floor(x)),int(np.ceil(x)),int(np.floor(x))-1,int(np.ceil(x))+1}):
                fr=s.R.get(sg["f"],k)
                if fr is None: continue
                Pl=plate(fr,A); e=lowerr(Pl,E)
                if best is None or e<best[0]: best=(e,Pl,si,k)
            if best and best[0]<35: res.append(best)
        res.sort(key=lambda b:b[0])
        if res and res[0][0]<6: return res[:1]
        return res[:2]
if __name__=="__main__":
    a2=json.load(open(sys.argv[1])); i0=int(sys.argv[2]); n=int(sys.argv[3]); outdir=sys.argv[4]; step=int(sys.argv[5])
    os.makedirs(outdir,exist_ok=True); pl=Planner(a2)
    for j,E in enumerate(ed_frames(i0,n)):
        if j%step: continue
        i=i0+j; ps=pl.plates(i,E)
        out,m,kind=compose(E,[p[1] for p in ps])
        sm=lambda x:cv2.resize(x,(360,640))
        mm=cv2.cvtColor((m*255).astype(np.uint8),cv2.COLOR_GRAY2BGR) if m is not None else np.zeros_like(E)
        cv2.imwrite(f"{outdir}/{i:05d}.jpg",np.hstack([sm(E),sm(out),sm(mm)])); print(i,kind,[(p[2],p[3],round(p[0],1)) for p in ps])
