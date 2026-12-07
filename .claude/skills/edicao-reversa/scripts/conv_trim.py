import json,os,subprocess,concurrent.futures as cf
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
segs=json.load(open("segs.json"))
Z="zscale=t=linear:npl=100:tin=arib-std-b67,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
rng={}
for s in segs:
    a=max(0,s["t0"]+s["d"]-1.5); b=s["t1"]+s["d"]+1.5
    rng.setdefault(s["f"],[]).append([a,b])
jobs=[]
for f,rs in rng.items():
    rs.sort(); m=[]
    for a,b in rs:
        if m and a<=m[-1][1]+1: m[-1][1]=max(m[-1][1],b)
        else: m.append([a,b])
    for a,b in m:
        k=int(a*24); jobs.append((f,k,int(b*24)+1))
os.makedirs("trim",exist_ok=True)
def run(j):
    f,k0,k1=j; out=f"trim/{f}_{k0}.mp4"
    if os.path.exists(out): return out
    if False:
        cmd=["ffmpeg","-v","error","-y","-ss",f"{k0/24:.6f}","-i",f"sdr/{f}.mp4","-frames:v",str(k1-k0),"-an","-c:v","libx264","-crf","14","-preset","fast",out+".tmp.mp4"]
    else:
        cmd=["ffmpeg","-v","error","-y","-ss",f"{k0/24:.6f}","-i",f"brutos/{f}.MOV","-frames:v",str(k1-k0),"-an","-vf",Z+",scale=1440:2560:flags=lanczos","-c:v","libx264","-crf","14","-preset","fast","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out+".tmp.mp4"]
    subprocess.run(cmd,check=True); os.rename(out+".tmp.mp4",out); return out
jobs=json.load(open("trim_jobs.json"))
print(len(jobs),"jobs", sum(j[2]-j[1] for j in jobs)/24,"s")
with cf.ThreadPoolExecutor(2) as ex:
    for o in ex.map(run,jobs): print(o,flush=True)
