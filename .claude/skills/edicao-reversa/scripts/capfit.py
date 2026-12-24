import sys,json,os
sys.argv=["x"]
exec(open(""+__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"final.py")+"").read().split('if __name__=="__main__":')[0])
import txtlayer as TX
R=Reader(); data=[]
for i in [779,8700,9606,8964,4242,7404]:
    E=next(ed_frames(i,1)).astype(np.float32); ps=PLAN.get(i)
    Cp=plate(R.get(segs[ps[0][1]]["f"],ps[0][2]),np.array(ps[0][3]))
    M=(E.min(2)>200)&((E.max(2)-E.min(2))<40)&(Cp.min(2)<170); M[:1300]=0; M[1560:]=0
    data.append((i,TX.event_at(i)[2],M))
def score(p):
    TX.CAP.update(p); s=0
    for i,t,M in data:
        A=TX.cap_alpha(t)>0.5; s+=(A&M).sum()-0.8*(A&~M).sum()
    return s
best=(score({}),dict(TX.CAP))
for size in [49,51,53,55,57]:
  for wt in [380,420,460]:
    for tr in [0,1,2,3.2]:
      for cy in [1441,1445,1449,1453]:
        s=score(dict(size=size,wt=wt,track=tr,cy=cy))
        if s>best[0]: best=(s,dict(TX.CAP)); print(best,flush=True)
b=best[1]
for lh in [54,57,60,63]:
    for size in [b["size"]-1,b["size"],b["size"]+1]:
      for tr in [b["track"]-0.5,b["track"],b["track"]+0.5]:
        for cy in [b["cy"]-2,b["cy"],b["cy"]+2]:
          p=dict(b); p.update(lh=lh,size=size,track=tr,cy=cy); s=score(p)
          if s>best[0]: best=(s,dict(TX.CAP)); print(best,flush=True)
json.dump(best[1],open((os.environ.get("PROJ",os.path.expanduser("~/projetos/video2"))+"/txt/cap_fit.json"),"w"))
