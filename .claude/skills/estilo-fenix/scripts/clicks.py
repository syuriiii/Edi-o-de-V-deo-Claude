import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import subprocess, numpy as np, sys
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def detect(a, thr=25, min_pk=0.06):
    d=np.abs(np.diff(a)); h=48; n=len(d)//h; pk=d[:n*h].reshape(n,h).max(1)
    loc=np.array([np.median(pk[max(0,i-100):i+100]) for i in range(n)])+1e-5
    r=pk/loc
    # real clicks are big absolute jumps too (after denoising, quiet->consonant onsets give high ratios but small jumps)
    return [(i*h, float(r[i])) for i in range(1,n-1) if r[i]>thr and r[i]>=r[i-1] and r[i]>=r[i+1] and pk[i]>min_pk]
if __name__=='__main__':
    for p in sys.argv[1:]:
        a=load(p); c=detect(a)
        print(p.split('/')[-1], [(round(s/48000,3), round(r,1), round(float(np.abs(a[s-24:s+72]).max()),3)) for s,r in c])
