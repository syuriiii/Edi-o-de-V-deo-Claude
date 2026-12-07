import numpy as np, glob, os, json, subprocess
SR=4000
def load(p):
    a=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(a,np.float32).copy()
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
files=sorted(glob.glob("rawwav/*.wav"))
segs=[];cat=[];pos=0
for f in files:
    x=load(f); segs.append((os.path.basename(f)[:-4],pos,len(x))); cat.append(x); cat.append(np.zeros(SR*2,np.float32)); pos+=len(x)+SR*2
R=np.concatenate(cat); N=1<<int(np.ceil(np.log2(len(R)+SR*2)))
FR=np.fft.rfft(R,N); c2=np.concatenate([[0],np.cumsum(R.astype(np.float64)**2)])
E=load("editado.wav")
W=int(1.0*SR); step=int(0.25*SR); out=[]
for s in range(0,len(E)-W,step):
    w=E[s:s+W]-E[s:s+W].mean(); nw=np.linalg.norm(w)
    if nw<1e-3: out.append([s/SR,None,None,0]);continue
    cc=np.fft.irfft(FR*np.conj(np.fft.rfft(w,N)),N)[:len(R)-W]
    en=np.sqrt(np.maximum(c2[W:W+len(cc)]-c2[:len(cc)],1e-9))
    ncc=cc/(en*nw); i=int(np.argmax(ncc))
    name=None;off=None
    for n,p,l in segs:
        if p<=i<p+l: name=n;off=(i-p)/SR
    out.append([s/SR,name,off,float(ncc[i])])
json.dump(out,open("match.json","w"))
for t,n,o,c in out: print(f"{t:7.2f} {n} {o if o is None else round(o,3)} {c:.2f}")
