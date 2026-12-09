"""Detect non-speech impact noises (knocks, metal clinks, mic hits): abrupt high-band onset
well above the clip's typical sibilant level, with decaying tail."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import subprocess, numpy as np, sys
def bands(path):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    h=960; n=len(a)//h; f=np.fft.rfftfreq(h,1/48000); w=np.hanning(h); out=[]
    for i in range(n):
        X=np.abs(np.fft.rfft(a[i*h:(i+1)*h]*w))
        out.append((20*np.log10(X[f<300].sum()+1e-9),20*np.log10(X[(f>300)&(f<3000)].sum()+1e-9),20*np.log10(X[f>5000].sum()+1e-9)))
    return np.array(out)
def events(path):
    B=bands(path); hi=B[:,2]; p95=np.percentile(hi,95); ev=[]
    for i in range(1,len(hi)-3):
        jump=hi[i]-hi[i-1]
        if hi[i]>p95+4 and jump>18 and hi[i+3]<hi[i]-3 and B[i,2]-B[i,1]>8:
            ev.append((round(i*0.02,2), round(float(hi[i]),1), round(float(jump),1), round(float(hi[i]-p95),1)))
    return ev
if __name__=='__main__':
    for p in sys.argv[1:]: print(p.split('/')[-1], events(p))
