# tempo (bpm) e fase das batidas, sem numba: pente sobre o envelope de ataques
import sys,numpy as np,subprocess,os,json
def carrega(f,sr=22050): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4')
def env(y,sr=22050,h=256,n=1024):
    from scipy.signal import stft
    _,_,Z=stft(y,sr,nperseg=n,noverlap=n-h); M=np.log1p(200*np.abs(Z)); d=np.maximum(0,np.diff(M,axis=1)); lo=d[:8].sum(0)*3+d[8:].sum(0)*.5; k=np.ones(43)/43; lo=lo-np.convolve(lo,k,'same'); return np.maximum(lo,0),sr/h
def grade(o,fr,a=0,b=1e9,lo=70,hi=165):
    i0=int(a*fr); q=o[i0:int(min(b*fr,len(o)))]; t=np.arange(len(q)); R=[]
    for bpm in np.arange(lo,hi,.1):
        p=fr*60/bpm; ph=np.exp(-2j*np.pi*t/p); c=abs((q*ph).sum())/q.sum(); c2=abs((q*ph**2).sum())/q.sum(); R.append((c+.5*c2,bpm))
    R.sort(reverse=True); B=R[0][1]; best=max(((abs((q*np.exp(-2j*np.pi*t*x/60/fr)).sum()),x) for x in np.arange(B-.3,B+.3,.005))); B=best[1]; p=60/B
    fs=np.arange(0,p,.004); g=[np.interp((np.arange(0,len(q)/fr-.1,p)+f)*fr,t,q).sum() for f in fs]; return B,a+fs[int(np.argmax(g))],[round(x[1],1) for x in R[:400] if 1][:1]+[round(x[1],1) for x in R[1:60] if abs(x[1]-R[0][1])>4][:3]
if __name__=='__main__':
    for f in sys.argv[1:]:
        y=carrega(f); o,fr=env(y); B,ph,alt=grade(o,fr,10,len(y)/22050-10); e=[20*np.log10(np.sqrt((y[i*22050:(i+4)*22050]**2).mean())+1e-6) for i in range(0,len(y)//22050-3,4)]
        print(os.path.basename(f),round(len(y)/22050),'s bpm',round(B,2),'fase',round(ph%(60/B),3),'alt',alt,'\n  ',' '.join(f'{i*4}:{v:.0f}' for i,v in enumerate(e)),flush=True)
