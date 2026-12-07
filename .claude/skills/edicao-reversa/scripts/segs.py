import json,os
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
m=json.load(open("match.json"))
segs=[]
for t,n,o,c in m:
    if n is None or c<0.45: continue
    d=o-t
    if segs and segs[-1]["f"]==n and abs(segs[-1]["d"]-d)<0.03:
        s=segs[-1]; s["t1"]=t+1.0; s["n"]+=1; s["ds"].append(d)
    else: segs.append(dict(f=n,d=d,t0=t,t1=t+1.0,n=1,ds=[d]))
for s in segs:
    ds=sorted(s["ds"]); s["d"]=ds[len(ds)//2]
    print(f'{s["t0"]:7.2f}-{s["t1"]:7.2f} {s["f"]} d={s["d"]:.3f} n={s["n"]} spread={max(s["ds"])-min(s["ds"]):.3f}')
json.dump([{k:v for k,v in s.items() if k!="ds"} for s in segs],open("segs.json","w"))
