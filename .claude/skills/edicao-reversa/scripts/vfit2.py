import numpy as np,subprocess,os
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
SR=48000
def load(p,ss=None,t=None):
    c=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss is not None else [])+["-i",p]+(["-t",str(t)] if t else [])+["-ac","1","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).astype(np.float64)
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
d=-173.041; t0,t1=174.0,179.9
E=load("sep/htdemucs_ft/editado_audio/vocals.wav",t0,t1-t0); n=len(E)
D=np.load("aud/d3928.npy").astype(np.float64)
s0=int((t0+d)*SR)
best=None
for L in range(s0-2400,s0+2400,2):
    v=D[L:L+n]; g=(v@E)/(v@v); e=((E-g*v)**2).sum()
    if best is None or e<best[0]: best=(e,L,g)
_,L,g=best; v=D[L:L+n]; print("lag samples",L-s0,"gain",g,"resid simple",db(E-g*v),"E",db(E))
T=512
X=np.lib.stride_tricks.sliding_window_view(np.concatenate([np.zeros(T//2),v,np.zeros(T//2-1)]),T)[:n]
h=np.linalg.lstsq(X[::3],E[::3],rcond=None)[0]; y=X@h
print("resid fir",db(E-y))
# dynamics: block levels
B=960; ly=[];le=[]
for i in range(0,n-B,B):
    ly.append(db(y[i:i+B])); le.append(db(E[i:i+B]))
ly=np.array(ly); le=np.array(le); act=ly>-45
c=np.polyfit(ly[act],le[act]-ly[act],1); print("gain vs level fit",c)
np.save("fir_voice.npy",h); np.save("dyn_fit.npy",c)
