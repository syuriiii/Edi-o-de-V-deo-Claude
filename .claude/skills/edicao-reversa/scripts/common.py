import json,os,cv2,numpy as np,glob,subprocess
P=os.environ.get("PROJ",os.path.expanduser("~/projetos/video2"))
RF=float(os.environ.get("RAWFPS","24"))  # fps dos trims (60 = trims normalizados com fps=60)
NED=int(os.environ.get("NED","11104"))
segs=json.load(open(f"{P}/segs.json"))
jobs=json.load(open(f"{P}/trim_jobs.json"))
def trim_for(f,k):
    for ff,k0,k1 in jobs:
        if ff==f and k0<=k<k1: return f"{P}/trim/{ff}_{k0}.mp4",k0,k1
    return None
class Reader:
    """sequential-friendly frame reader with cache"""
    def __init__(s): s.caps={}; s.cache={}
    def get(s,f,k):
        tr=trim_for(f,k)
        if tr is None or not os.path.exists(tr[0]): return None
        path,k0,k1=tr; key=(path,k-k0)
        if key in s.cache: return s.cache[key]
        c=s.caps.get(path)
        if c is None or c[1]>k-k0 or k-k0-c[1]>40:
            if c is not None: c[0].release()
            if len(s.caps)>4:
                for pp in list(s.caps)[:len(s.caps)-4]: s.caps[pp][0].release(); del s.caps[pp]
            cap=cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES,k-k0); c=[cap,k-k0]; s.caps[path]=c
        cap=c[0]
        while c[1]<=k-k0:
            ok,fr=cap.read()
            if not ok: return None
            s.cache[(path,c[1])]=fr; c[1]+=1
        if len(s.cache)>24:
            for kk in list(s.cache)[:len(s.cache)-24]: del s.cache[kk]
        return s.cache.get(key)
def ed_frames(start=0,n=None,path=f"{P}/editado/editado.mp4"):
    cmd=["ffmpeg","-v","error","-ss",f"{start/60:.6f}","-i",path]+(["-frames:v",str(n)] if n else [])+["-f","rawvideo","-pix_fmt","bgr24","-"]
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=10**7)
    sz=1080*1920*3
    while True:
        b=p.stdout.read(sz)
        if len(b)<sz: break
        yield np.frombuffer(b,np.uint8).reshape(1920,1080,3)
