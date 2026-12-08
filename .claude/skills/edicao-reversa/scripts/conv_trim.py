import json,os,subprocess,concurrent.futures as cf
RF=float(os.environ.get("RAWFPS","24")); EXT=os.environ.get("RAWEXT",".MOV")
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
        k=int(a*RF); jobs.append((f,k,int(b*RF)+1))
os.makedirs("trim",exist_ok=True)
def run(j):
    f,k0,k1=j; out=f"trim/{f}_{k0}.mp4"
    if os.path.exists(out): return out
    if False:
        cmd=["ffmpeg","-v","error","-y","-ss",f"{k0/24:.6f}","-i",f"sdr/{f}.mp4","-frames:v",str(k1-k0),"-an","-c:v","libx264","-crf","14","-preset","fast",out+".tmp.mp4"]
    else:
        cmd=["ffmpeg","-v","error","-y","-ss",f"{k0/RF:.6f}","-i",f"brutos/{f}{EXT}","-frames:v",str(k1-k0),"-an","-vf",Z+",scale=1440:2560:flags=lanczos"+(f",fps={RF:g}" if RF==60 else ""),"-c:v","libx264","-crf","14","-preset","fast","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out+".tmp.mp4"]
    subprocess.run(cmd,check=True); os.rename(out+".tmp.mp4",out); return out
if os.path.exists("trim_jobs.json"): jobs=json.load(open("trim_jobs.json"))
else: json.dump(jobs,open("trim_jobs.json","w"))
print(len(jobs),"jobs", sum(j[2]-j[1] for j in jobs)/RF,"s")
with cf.ThreadPoolExecutor(int(os.environ.get("JOBS","2"))) as ex:
    for o in ex.map(run,jobs): print(o,flush=True)
