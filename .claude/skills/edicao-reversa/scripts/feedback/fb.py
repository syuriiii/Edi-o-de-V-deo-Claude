import numpy as np,cv2,json,subprocess,os
P=os.path.expanduser("~/projetos/feedback"); RF=24000/1001
SH=json.load(open(f"{P}/shots.json"))+json.load(open(f"{P}/shots_b.json"))
SH=sorted([s for s in SH if not (s[0]==0 and s[1]==93) and s[0] not in (488,711) and not (s[0]==455 and s[2]<40)],key=lambda s:s[0])
def shot_of(i):
    for a,b,off,A in SH:
        if a<=i<b: return a,b,off,np.array(A)
    return None
class RawReader:
    def __init__(s): s.cap=cv2.VideoCapture(f"{P}/sdr/2768.mp4"); s.pos=0; s.cache={}
    def get(s,k):
        if k in s.cache: return s.cache[k]
        if k<s.pos or k>s.pos+60:
            s.cap.set(cv2.CAP_PROP_POS_FRAMES,k); s.pos=k
        while s.pos<=k:
            ok,fr=s.cap.read(); s.cache[s.pos]=fr; s.pos+=1
            if len(s.cache)>16: s.cache.pop(next(iter(s.cache)))
        return s.cache[k]
RR=RawReader()
def full_A(A):
    M=A.copy().astype(np.float64); M[:,2]*=4; return M   # low: raw/4 -> ed/4  => same linear, translation*4
def feats(x):
    r,g,b=x[...,2],x[...,1],x[...,0]
    return np.stack([np.ones_like(r),r,g,b,r*r,g*g,b*b,r*g,r*b,g*b],-1)
COL=np.load(f"{P}/colorpoly.npy") if os.path.exists(f"{P}/colorpoly.npy") else None
def color(x):
    if COL is None: return x
    f=feats(x.astype(np.float32)/255.0); y=f@COL
    return np.clip(y*255,0,255)
def raw_k(i,off): return int(round((i/60+off)*RF))
def clean(i):
    s=shot_of(i)
    if s is None: return None
    a,b,off,A=s; fr=RR.get(raw_k(i,off))
    w=cv2.warpAffine(fr,full_A(A),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return color(w)
def edf(i):
    p=subprocess.run(["ffmpeg","-v","error","-ss",f"{i/60:.5f}","-i",f"{P}/editado/editado.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(1920,1080,3)
