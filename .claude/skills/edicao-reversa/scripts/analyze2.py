# per-segment transform estimation via ECC (sampled), with k search
import sys,json,time
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *; from color import *
from ecc import ecc_refine
orb=cv2.ORB_create(4000,fastThreshold=10); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
def orb_init(raw,E):
    rs=cv2.resize(raw,(540,960),interpolation=cv2.INTER_AREA); es=cv2.resize(E,(540,960),interpolation=cv2.INTER_AREA)
    k1,d1=orb.detectAndCompute(cv2.cvtColor(rs,cv2.COLOR_BGR2GRAY),None); k2,d2=orb.detectAndCompute(cv2.cvtColor(es,cv2.COLOR_BGR2GRAY),None)
    if d1 is None or d2 is None: return None
    m=bf.match(d1,d2)
    if len(m)<30: return None
    a=np.float32([k1[x.queryIdx].pt for x in m]); b=np.float32([k2[x.trainIdx].pt for x in m])
    M,inl=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=2)
    if M is None or inl.sum()<30: return None
    return warpM(M)
G=np.array([[1.0149,0,-190.71],[0,1.0149,-235.31]])
def sim(A): 
    s=np.hypot(A[0,0],A[1,0]); return [float(s),float(A[0,2]),float(A[1,2])]
def est(R,E,f,kc,prev):
    best=None
    inits=[x for x in (prev,G) if x is not None]
    fr0=R.get(f,kc)
    if fr0 is None: return None
    for A0 in inits:
        A,cc=ecc_refine(fr0,E,A0,0.25,80)
        if cc>0.9: break
    if cc<0.9:
        A0=orb_init(fr0,E)
        if A0 is not None: A,cc=ecc_refine(fr0,E,A0,0.25,80)
    if cc<0.8: return {"k":kc,"cc":float(cc)}
    for k in (kc,kc-1,kc+1):
        fr=R.get(f,k)
        if fr is None: continue
        A2,cc2=ecc_refine(fr,E,A,0.5,40)
        if best is None or cc2>best["cc"]: best={"k":k,"cc":float(cc2),"A":A2.tolist(),"sim":sim(A2)}
    return best
if __name__=="__main__":
    out=sys.argv[1]; which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(len(segs))
    res=json.load(open(out)) if os.path.exists(out) else {}
    R=Reader()
    for si in which:
        if str(si) in res: continue
        s=segs[si]
        kk=int((s["t0"]+0.5+s["d"])*24); tr=trim_for(s["f"],kk)
        if tr is None or not os.path.exists(tr[0]): print("skip",si); continue
        a=max(0,int((s["t0"]-0.5)*60)); b=min(11104,int((s["t1"]+0.5)*60))
        rec=[]; prev=None; t0=time.time()
        for j,E in enumerate(ed_frames(a,b-a)):
            if j%6: continue
            i=a+j; t=i/60; kc=int(np.floor((t+s["d"])*24+1e-6))
            r=est(R,E,s["f"],kc,prev)
            if r is None: continue
            r["i"]=i; rec.append(r)
            if r.get("cc",0)>0.97 and "A" in r: prev=np.array(r["A"])
        res[str(si)]=rec; json.dump(res,open(out,"w"))
        good=[r for r in rec if r["cc"]>0.97]
        print(si,s["f"],len(rec),"good",len(good),"%.0fs"%(time.time()-t0),flush=True)
