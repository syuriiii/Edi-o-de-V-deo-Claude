import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import subprocess,numpy as np,sys
def env(path):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','16000','-af','highpass=f=80','-f','f32le','-'],capture_output=True).stdout,np.float32)
    h=320; n=len(a)//h
    r=np.sqrt((a[:n*h].reshape(n,h)**2).mean(1)+1e-12); return 20*np.log10(r)
if __name__=='__main__':
    p=sys.argv[1]; e=env(p)
    for rng in sys.argv[2:]:
        a,b=map(float,rng.split('-'))
        seg=e[int(a*50):int(b*50)]
        print(f'{rng}: '+''.join(' ' if v<-45 else '.' if v<-38 else ':' if v<-30 else '|' for v in seg))
