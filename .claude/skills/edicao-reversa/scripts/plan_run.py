import sys,json,os
os.environ.setdefault("RAWFPS","60"); os.environ.setdefault("NED","10121")
sys.path.insert(0,"/home/user/Edi-o-de-V-deo-Claude/.claude/skills/edicao-reversa/scripts")
from planner2 import *
P=os.environ["PROJ"]
a2=json.load(open(f"{P}/a2.json")); pl=Planner(a2)
cards=json.load(open(f"{P}/cards.json"))
skip=lambda i: any(a+3<=i<b-3 for a,b in cards[:-1]) or i>=cards[-1][0]+3
i0,i1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
res={}
for j,E in enumerate(ed_frames(i0,i1-i0)):
    i=i0+j
    if skip(i): continue
    ps=pl.plates(i,E)
    res[i]=[[round(e,2),si,k,np.asarray(A).tolist()] for e,si,k,A in ps]
    if j%300==0: print(i,flush=True); json.dump(res,open(out,"w"))
json.dump(res,open(out,"w"))
