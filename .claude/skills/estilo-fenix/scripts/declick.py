"""Surgical click repair: interpolate ~3 ms over each detected click and smooth +-6 ms."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import subprocess, numpy as np, sys, os
sys.path.insert(0,SKILL)
from clicks import detect
def fix(path, thr=25):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
    mono=a.mean(1); cl=detect(mono, thr=thr, min_pk=0.02)
    for s,_ in cl:
        lo,hi=max(0,s-96),min(len(a)-1,s+240)          # ~2ms before .. 5ms after
        for ch in range(2):
            x=a[:,ch]; x[lo:hi]=np.linspace(x[lo],x[hi],hi-lo)
            w0,w1=max(0,lo-288),min(len(a),hi+288)          # soft gain dip around the repair
            env=np.ones(w1-w0); m=np.hanning(len(env)); env-=0.5*m; x[w0:w1]*=env
    out=path+'.tmp.mov'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-i',path,'-f','f32le','-ac','2','-ar','48000','-i','-','-map','0:v','-map','1:a',
                        '-c:v','copy','-c:a','pcm_s24le',out],stdin=subprocess.PIPE)
    p.communicate(np.clip(a,-1,1).astype(np.float32).tobytes()); os.replace(out,path)
    return len(cl)
if __name__=='__main__':
    for f in sys.argv[1:]: print(f.split('/')[-1], 'clicks fixed:', fix(f))
