import sys,os,json,glob
sys.path.insert(0,sys.argv[1])
from planner2 import *
import planner2
PLAN={}
for f in sorted(glob.glob(f"{P}/plan[0-9].json")): PLAN.update({int(k):v for k,v in json.load(open(f)).items()})
R=Reader()
def sharp(x): g=cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)[250:900,200:880]; return cv2.Laplacian(g,cv2.CV_64F).var()
ks=sorted(k for k,v in PLAN.items() if len(v)==1)
res=[]
for i in ks[::max(1,len(ks)//10)][:10]:
    e,si,k,A=PLAN[i][0]; fr=R.get(segs[si]["f"],k)
    if fr is None: continue
    E_=next(ed_frames(i,1)).astype(np.float32)
    row=[sharp(E_)]
    for s in (0,0.3,0.5):
        planner2.SHARP=s; row.append(sharp(plate(fr,np.array(A))))
    res.append(row)
r=np.array(res); print(os.environ["PROJ"],"ratio to ref (sharp 0,0.3,0.5):",np.median(r[:,1:]/r[:,:1],0).round(2))
