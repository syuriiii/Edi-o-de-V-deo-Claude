import numpy as np,subprocess,glob,json,sys
from concurrent.futures import ProcessPoolExecutor
SR=22050;H=220
def an(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    n=(len(x)-1024)//H; w=np.hanning(1024)
    S=np.stack([np.abs(np.fft.rfft(x[i*H:i*H+1024]*w)) for i in range(n)])
    L=np.log1p(20*S); fl=np.maximum(0,np.diff(L,axis=0)).sum(1); lo=np.maximum(0,np.diff(L[:,1:7],axis=0)).sum(1)
    fl=fl-np.convolve(fl,np.ones(80)/80,'same'); fps=SR/H; t=np.arange(len(fl))
    best=(-1,)
    for bpm in np.arange(70,176,.1):
        p=fps*60/bpm; c=np.abs((fl*np.exp(-2j*np.pi*t/p)).sum())+.6*np.abs((fl*np.exp(-4j*np.pi*t/p)).sum())
        c*=np.exp(-.5*(np.log2(bpm/115)/.7)**2)
        if c>best[0]: best=(c,bpm)
    bpm=best[1];p=fps*60/bpm
    ph=max(np.arange(0,p,.25),key=lambda o:np.interp(np.arange(o,len(fl)-1,p),t,fl).sum())
    b=np.arange(ph,len(fl)-1,p); lb=np.array([lo[max(0,int(k)-2):int(k)+4].max() for k in b])
    bar=int(np.argmax([lb[i::4].mean() for i in range(4)]))
    d=b[bar::4]/fps
    rms=[float(20*np.log10(np.sqrt((x[int(a*SR):int((a+240/bpm)*SR)]**2).mean())+1e-6)) for a in d]
    low=[float(S[int(a*fps):int((a+240/bpm)*fps),1:6].mean()) for a in d]
    return f,round(float(bpm),1),[round(float(v),3) for v in d],[round(v,1) for v in rms],[round(v) for v in low]
if __name__=='__main__':
    R=list(ProcessPoolExecutor(3).map(an,sorted(glob.glob('mus/*.mp3'))))
    json.dump(R,open('bat.json','w'))
    for f,b,d,r,l in R: print(f[4:-4],b,'BPM bar',round(240/b,2),'d0',d[0],'\n rms',r[:40],'\n low',l[:40])
