import sys,json
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from planner2 import *
a2=json.load(open(f"{P}/a2.json")); pl=Planner(a2)
i0,i1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
res={}
for j,E in enumerate(ed_frames(i0,i1-i0)):
    i=i0+j; ps=pl.plates(i,E)
    res[i]=[[round(e,2),si,k,np.asarray(A).tolist()] for e,si,k,A in ps]
    if j%300==0: print(i,flush=True); json.dump(res,open(out,"w"))
json.dump(res,open(out,"w"))
