import sys,json,glob
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from planner2 import *
d={}
[d.update({int(k):v for k,v in json.load(open(f)).items()}) for f in glob.glob(f"{P}/plan*.json")]
runs=[];run=[]
for j in range(11105):
    if j<11104 and not d.get(j): run.append(j)
    else:
        if 0<len(run)<=45: runs.append(run)
        run=[]
orb=cv2.ORB_create(5000,fastThreshold=7); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
R=Reader(); fix={}
def try_align(fr,E):
    rs=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA); es=cv2.resize(E,(540,960),interpolation=cv2.INTER_AREA)
    k1,d1=orb.detectAndCompute(cv2.cvtColor(rs,cv2.COLOR_BGR2GRAY),None); k2,d2=orb.detectAndCompute(cv2.cvtColor(es,cv2.COLOR_BGR2GRAY),None)
    if d1 is None or d2 is None: return None
    m=bf.match(d1,d2)
    if len(m)<25: return None
    a=np.float32([k1[x.queryIdx].pt for x in m]); b=np.float32([k2[x.trainIdx].pt for x in m])
    M,inl=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=2,maxIters=5000)
    if M is None or inl.sum()<25: return None
    A=np.array(M,np.float64); A[:,:2]*=0.375*2; A[:,2]*=2   # raw1440->ed1080 : raw540=raw1440*0.375, ed540=ed1080*0.5
    return A,int(inl.sum())
def score(fr,A,E):
    Pl=plate(fr,A).astype(np.float32); D=np.abs(Pl-E.astype(np.float32)).max(2)
    vis=D<14; frac=vis.mean()
    return frac,(float(np.median(D[vis])) if frac>0.01 else 99)
for run in runs:
    a,b=run[0],run[-1]
    for n,E in enumerate(ed_frames(a,b-a+1)):
        i=a+n; t=i/60; best=None
        for si,sg in enumerate(segs):
            if not (sg["t0"]-1.3<=t<=sg["t1"]+1.3): continue
            x=(t+sg["d"])*24
            for k in (int(np.floor(x)),int(np.floor(x))+1,int(np.floor(x))-1):
                fr=R.get(sg["f"],k)
                if fr is None: continue
                r=try_align(fr,E)
                if r is None: continue
                A,ninl=r; frac,med=score(fr,A,E)
                if frac>0.08 and (best is None or frac>best[0]): best=(frac,med,si,k,A)
        if best:
            frac,med,si,k,A=best; fix[i]=[[round(med,2),si,k,A.tolist()]]
        print(i,"frac %.2f"%best[0] if best else "none",flush=True)
json.dump(fix,open(f"{P}/planfix.json","w"))
print("fixed",len(fix))
